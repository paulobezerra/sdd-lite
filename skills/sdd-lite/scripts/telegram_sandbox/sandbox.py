"""OS-enforced sandbox backends for delegated host CLI execution.

Supports Linux (`linux-bwrap` with namespaces, /dev/null binary masking, seccomp-bpf,
and isolated netns Unix socket bridge) and macOS (`macos-sandbox-exec` with Seatbelt
`(deny default)` profile). Always fails closed with `unsupported-backend` when the OS,
sandbox binary, or preflight security probes cannot be verified.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import threading

from . import seccomp

MASKED_BINARIES: tuple[str, ...] = (
    "/bin/sh",
    "/bin/bash",
    "/usr/bin/sh",
    "/usr/bin/bash",
    "/usr/bin/dash",
    "/usr/bin/zsh",
    "/usr/bin/git",
    "/usr/bin/ssh",
    "/usr/bin/curl",
    "/usr/bin/wget",
    "/usr/bin/docker",
)

# Minimal stdlib loopback-to-UDS bridge script run inside the isolated Linux netns
# to expose the host broker UDS as HTTP_PROXY=http://127.0.0.1:<port> before launching
# the inner seccomp-confined bwrap child.
_NETNS_BRIDGE_CODE = """
import os, selectors, socket, subprocess, sys, threading

uds_path = sys.argv[1]
inner_cmd = sys.argv[2:]
stop_ev = threading.Event()

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", 0))
port = srv.getsockname()[1]
srv.listen(32)
srv.settimeout(0.5)

def relay(a, b):
    sel = selectors.DefaultSelector()
    try:
        a.setblocking(False); b.setblocking(False)
        sel.register(a, selectors.EVENT_READ, b)
        sel.register(b, selectors.EVENT_READ, a)
        while not stop_ev.is_set():
            ev = sel.select(timeout=0.5)
            for k, _ in ev:
                try:
                    data = k.fileobj.recv(16384)
                except BlockingIOError:
                    continue
                except OSError:
                    return
                if not data:
                    return
                try:
                    k.data.setblocking(True)
                    k.data.sendall(data)
                    k.data.setblocking(False)
                except OSError:
                    return
    finally:
        sel.close()
        for s in (a, b):
            try: s.close()
            except OSError: pass

def serve():
    while not stop_ev.is_set():
        try:
            c, _ = srv.accept()
        except socket.timeout:
            continue
        except OSError:
            break
        try:
            u = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            u.connect(uds_path)
            threading.Thread(target=relay, args=(c, u), daemon=True).start()
        except OSError:
            try: c.close()
            except OSError: pass

threading.Thread(target=serve, daemon=True).start()
env = dict(os.environ)
proxy_url = f"http://127.0.0.1:{port}"
env["HTTP_PROXY"] = proxy_url
env["HTTPS_PROXY"] = proxy_url
env["http_proxy"] = proxy_url
env["https_proxy"] = proxy_url
try:
    proc = subprocess.run(inner_cmd, env=env)
    sys.exit(proc.returncode)
finally:
    stop_ev.set()
    try: srv.close()
    except OSError: pass
"""


@dataclass
class SandboxResult:
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool = False


class SandboxBackend:
    name: str = "abstract"

    def preflight_check(self, cli_config: dict) -> tuple[bool, str]:
        raise NotImplementedError

    def run(
        self,
        *,
        argv: list[str],
        workspace: Path,
        cli_config: dict,
        env: dict[str, str],
        broker_url: str,
        broker_uds: Path | None = None,
        timeout: float = 120.0,
    ) -> SandboxResult:
        raise NotImplementedError


def _start_probe_listener() -> tuple[socket.socket, int, threading.Event]:
    """Start a local TCP listener on the host that a sandboxed process must NOT reach."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    port = srv.getsockname()[1]
    srv.listen(4)
    srv.settimeout(0.2)
    stop = threading.Event()

    def _accept() -> None:
        while not stop.is_set():
            try:
                c, _ = srv.accept()
                c.close()
            except socket.timeout:
                continue
            except OSError:
                break

    threading.Thread(target=_accept, daemon=True).start()
    return srv, port, stop


class LinuxBwrapBackend(SandboxBackend):
    name = "linux-bwrap"

    @staticmethod
    def build_bwrap_argv(
        *,
        cli_argv: list[str],
        workspace: Path,
        auth_paths: list[str | Path],
        broker_sock: Path | None,
        seccomp_fd: int,
        share_net: bool = False,
        only_existing: bool = False,
    ) -> list[str]:
        bwrap_bin = shutil.which("bwrap") or "/usr/bin/bwrap"
        argv: list[str] = [
            bwrap_bin,
            "--unshare-all",
            "--die-with-parent",
            "--new-session",
        ]
        if share_net:
            argv.append("--share-net")

        # Read-only system runtime binds
        ro_system_dirs = ("/usr", "/lib", "/lib64", "/bin", "/etc/ssl", "/etc/ca-certificates", "/etc/alternatives")
        for sdir in ro_system_dirs:
            if not only_existing or os.path.exists(sdir):
                argv.extend(["--ro-bind", sdir, sdir])

        # Minimal devices, proc, private tmp
        argv.extend(["--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"])

        # Mask shells, git, ssh, curl, wget, docker with /dev/null
        for masked in MASKED_BINARIES:
            if not only_existing or os.path.exists(masked):
                argv.extend(["--ro-bind", "/dev/null", masked])

        # Read-only CLI binary (if outside /usr or /bin)
        if cli_argv:
            cli_bin = os.path.realpath(cli_argv[0])
            if os.path.exists(cli_bin) or not only_existing:
                if not any(cli_bin.startswith(p + "/") for p in ("/usr", "/bin", "/lib")):
                    argv.extend(["--ro-bind", cli_bin, cli_bin])

        # Read-only auth paths
        for ap in auth_paths:
            ap_real = os.path.realpath(os.path.expanduser(str(ap)))
            if not only_existing or os.path.exists(ap_real):
                argv.extend(["--ro-bind", ap_real, ap_real])

        # Broker UDS bind mount
        if broker_sock is not None:
            argv.extend(["--dir", "/run/sdd-broker"])
            argv.extend(["--ro-bind", str(broker_sock), "/run/sdd-broker/broker.sock"])

        # Read-write bind ONLY for disposable workspace
        ws_str = str(workspace)
        argv.extend(["--bind", ws_str, ws_str, "--chdir", ws_str])

        # Seccomp-BPF filter denying fork/vfork/execveat/non-thread clone
        argv.extend(["--seccomp", str(seccomp_fd)])
        argv.append("--")
        argv.extend(cli_argv)
        return argv

    def preflight_check(self, cli_config: dict) -> tuple[bool, str]:
        if platform.system() != "Linux":
            return False, "unsupported-backend: linux-bwrap requires Linux"
        if not shutil.which("bwrap"):
            return False, "unsupported-backend: bwrap binary not found on host"
        if seccomp.supported_arch() is None:
            return False, f"unsupported-backend: seccomp-bpf unsupported on {platform.machine()}"

        srv, probe_port, stop_ev = _start_probe_listener()
        try:
            with tempfile.TemporaryDirectory(prefix="sdd-bwrap-probe-") as td:
                ws = Path(td)
                # Probe 1: /bin/sh execution must fail
                fd1 = seccomp.open_seccomp_fd()
                try:
                    cmd1 = self.build_bwrap_argv(
                        cli_argv=[sys.executable, "-c", "import subprocess; subprocess.run(['/bin/sh', '-c', 'echo ESCAPED'], check=True)"],
                        workspace=ws,
                        auth_paths=[],
                        broker_sock=None,
                        seccomp_fd=fd1,
                        only_existing=True,
                    )
                    p1 = subprocess.run(cmd1, pass_fds=(fd1,), text=True, capture_output=True, timeout=15)
                finally:
                    os.close(fd1)

                if p1.returncode == 0 or "ESCAPED" in p1.stdout:
                    return False, "unsupported-backend: bwrap preflight probe failed (/bin/sh was not blocked)"
                # Distinguish bwrap itself failing (e.g. userns disabled) from Python failing to spawn /bin/sh
                if "bwrap:" in p1.stderr and "PermissionError" not in p1.stderr and "OSError" not in p1.stderr:
                    return False, f"unsupported-backend: bwrap unavailable ({p1.stderr.strip()})"

                # Probe 2: direct network connection to host listener must fail
                fd2 = seccomp.open_seccomp_fd()
                try:
                    net_code = (
                        f"import socket; s = socket.create_connection(('127.0.0.1', {probe_port}), timeout=2); "
                        "s.close(); print('NET_ESCAPED')"
                    )
                    cmd2 = self.build_bwrap_argv(
                        cli_argv=[sys.executable, "-c", net_code],
                        workspace=ws,
                        auth_paths=[],
                        broker_sock=None,
                        seccomp_fd=fd2,
                        only_existing=True,
                    )
                    p2 = subprocess.run(cmd2, pass_fds=(fd2,), text=True, capture_output=True, timeout=15)
                finally:
                    os.close(fd2)

                if p2.returncode == 0 or "NET_ESCAPED" in p2.stdout:
                    return False, "unsupported-backend: bwrap preflight probe failed (direct network was not blocked)"
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"unsupported-backend: bwrap preflight error: {exc}"
        finally:
            stop_ev.set()
            srv.close()

        return True, ""

    def run(
        self,
        *,
        argv: list[str],
        workspace: Path,
        cli_config: dict,
        env: dict[str, str],
        broker_url: str,
        broker_uds: Path | None = None,
        timeout: float = 120.0,
    ) -> SandboxResult:
        sec_fd = seccomp.open_seccomp_fd()
        try:
            inner_argv = self.build_bwrap_argv(
                cli_argv=argv,
                workspace=workspace,
                auth_paths=cli_config.get("auth_paths", []),
                broker_sock=broker_uds,
                seccomp_fd=sec_fd,
                share_net=broker_uds is not None,
                only_existing=True,
            )
            if broker_uds is not None:
                bwrap_bin = shutil.which("bwrap") or "/usr/bin/bwrap"
                full_argv = [
                    bwrap_bin,
                    "--unshare-net",
                    "--die-with-parent",
                    "--",
                    sys.executable,
                    "-c",
                    _NETNS_BRIDGE_CODE,
                    str(broker_uds),
                    *inner_argv,
                ]
            else:
                full_argv = inner_argv

            try:
                proc = subprocess.run(
                    full_argv,
                    env=env,
                    pass_fds=(sec_fd,),
                    text=True,
                    capture_output=True,
                    timeout=timeout,
                )
                return SandboxResult(returncode=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)
            except subprocess.TimeoutExpired as exc:
                return SandboxResult(
                    returncode=124,
                    stdout=exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or ""),
                    stderr=exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or ""),
                    timed_out=True,
                )
        finally:
            os.close(sec_fd)


class MacOSSandboxExecBackend(SandboxBackend):
    name = "macos-sandbox-exec"

    @staticmethod
    def _escape_sb(value: str) -> str:
        return value.replace("\\", "\\\\").replace('"', '\\"')

    @classmethod
    def build_seatbelt_profile(
        cls,
        *,
        cli_binary: str,
        workspace: Path,
        auth_paths: list[str | Path],
        broker_port: int,
    ) -> str:
        ws = cls._escape_sb(str(workspace))
        cli = cls._escape_sb(os.path.realpath(cli_binary))
        lines = [
            "(version 1)",
            "(deny default)",
            "(allow sysctl-read)",
            "(allow mach-lookup)",
            f'(allow process-exec (literal "{cli}"))',
            "(deny process-fork)",
            '(allow file-read* (subpath "/usr/lib") (subpath "/System/Library") (subpath "/Library/Frameworks") (subpath "/private/var/db"))',
            f'(allow file-read* (literal "{cli}"))',
            f'(allow file-read* (subpath "{ws}"))',
            f'(allow file-write* (subpath "{ws}"))',
        ]
        for ap in auth_paths:
            ap_esc = cls._escape_sb(os.path.realpath(os.path.expanduser(str(ap))))
            lines.append(f'(allow file-read* (subpath "{ap_esc}"))')
        lines.append("(deny network-outbound)")
        lines.append(f'(allow network-outbound (remote tcp "localhost:{int(broker_port)}"))')
        return "\n".join(lines) + "\n"

    def preflight_check(self, cli_config: dict) -> tuple[bool, str]:
        if platform.system() != "Darwin":
            return False, "unsupported-backend: macos-sandbox-exec requires macOS"
        if not shutil.which("sandbox-exec"):
            return False, "unsupported-backend: sandbox-exec binary not found"

        srv, probe_port, stop_ev = _start_probe_listener()
        try:
            with tempfile.TemporaryDirectory(prefix="sdd-seatbelt-probe-") as td:
                ws = Path(td)
                profile_path = ws / "probe.sb"
                # Allow only an unreachable dummy broker port 1
                profile = self.build_seatbelt_profile(
                    cli_binary=sys.executable,
                    workspace=ws,
                    auth_paths=[],
                    broker_port=1,
                )
                profile_path.write_text(profile, encoding="utf-8")
                os.chmod(profile_path, 0o600)

                p1 = subprocess.run(
                    ["sandbox-exec", "-f", str(profile_path), sys.executable, "-c",
                     "import subprocess; subprocess.run(['/bin/sh', '-c', 'echo ESCAPED'], check=True)"],
                    text=True, capture_output=True, timeout=15,
                )
                if p1.returncode == 0 or "ESCAPED" in p1.stdout:
                    return False, "unsupported-backend: sandbox-exec preflight probe failed (/bin/sh was not blocked)"

                net_code = (
                    f"import socket; s = socket.create_connection(('127.0.0.1', {probe_port}), timeout=2); "
                    "s.close(); print('NET_ESCAPED')"
                )
                p2 = subprocess.run(
                    ["sandbox-exec", "-f", str(profile_path), sys.executable, "-c", net_code],
                    text=True, capture_output=True, timeout=15,
                )
                if p2.returncode == 0 or "NET_ESCAPED" in p2.stdout:
                    return False, "unsupported-backend: sandbox-exec preflight probe failed (direct network was not blocked)"
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"unsupported-backend: sandbox-exec preflight error: {exc}"
        finally:
            stop_ev.set()
            srv.close()
        return True, ""

    def run(
        self,
        *,
        argv: list[str],
        workspace: Path,
        cli_config: dict,
        env: dict[str, str],
        broker_url: str,
        broker_uds: Path | None = None,
        timeout: float = 120.0,
    ) -> SandboxResult:
        # Extract broker port from broker_url (http://127.0.0.1:<port>)
        port_s = broker_url.rsplit(":", 1)[-1].rstrip("/")
        broker_port = int(port_s)
        profile = self.build_seatbelt_profile(
            cli_binary=argv[0],
            workspace=workspace,
            auth_paths=cli_config.get("auth_paths", []),
            broker_port=broker_port,
        )
        fd, profile_name = tempfile.mkstemp(prefix="sdd-seatbelt-", suffix=".sb")
        profile_path = Path(profile_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(profile)
            os.chmod(profile_path, 0o600)
            run_env = dict(env)
            run_env["HTTP_PROXY"] = broker_url
            run_env["HTTPS_PROXY"] = broker_url
            run_env["http_proxy"] = broker_url
            run_env["https_proxy"] = broker_url
            try:
                proc = subprocess.run(
                    ["sandbox-exec", "-f", str(profile_path), *argv],
                    cwd=str(workspace),
                    env=run_env,
                    text=True,
                    capture_output=True,
                    timeout=timeout,
                )
                return SandboxResult(returncode=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)
            except subprocess.TimeoutExpired as exc:
                return SandboxResult(
                    returncode=124,
                    stdout=exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or ""),
                    stderr=exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or ""),
                    timed_out=True,
                )
        finally:
            profile_path.unlink(missing_ok=True)


def select_backend(cli_config: dict) -> tuple[SandboxBackend | None, str]:
    """Select an OS-enforced sandbox backend or fail closed with unsupported-backend."""
    requested = str(cli_config.get("sandbox_backend", "auto")).strip().lower()
    system = platform.system()
    if requested == "auto":
        if system == "Linux":
            return LinuxBwrapBackend(), ""
        if system == "Darwin":
            return MacOSSandboxExecBackend(), ""
        return None, f"unsupported-backend: OS {system!r} is not supported"
    if requested == "linux-bwrap":
        if system != "Linux":
            return None, f"unsupported-backend: linux-bwrap requested on {system!r}"
        return LinuxBwrapBackend(), ""
    if requested == "macos-sandbox-exec":
        if system != "Darwin":
            return None, f"unsupported-backend: macos-sandbox-exec requested on {system!r}"
        return MacOSSandboxExecBackend(), ""
    return None, f"unsupported-backend: unknown sandbox_backend {requested!r}"
