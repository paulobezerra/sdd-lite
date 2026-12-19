"""Stdlib HTTP/1.1 CONNECT and forward proxy broker enforcing an exact endpoint allowlist.

Supports binding on a host Unix domain socket (for Linux bwrap netns bridging)
and/or a host loopback TCP port (for macOS sandbox-exec and tests).
"""
from __future__ import annotations

import os
from pathlib import Path
import selectors
import socket
import threading
from urllib.parse import urlsplit

MAX_HEADER_BYTES = 65536
SOCKET_TIMEOUT = 15.0
RELAY_IDLE_TIMEOUT = 120.0


def parse_allowed_endpoints(endpoints: list[str]) -> set[tuple[str, str, int]]:
    """Validate and normalize allowed model endpoints into (scheme, host_lower, port)."""
    if not isinstance(endpoints, list) or not endpoints:
        raise ValueError("allowed_endpoints must be a non-empty list")
    parsed: set[tuple[str, str, int]] = set()
    for raw in endpoints:
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError(f"invalid endpoint entry: {raw!r}")
        if "*" in raw or any(ch.isspace() for ch in raw):
            raise ValueError(f"wildcards/whitespace not allowed in endpoint: {raw!r}")
        parts = urlsplit(raw)
        scheme = parts.scheme.lower()
        if scheme not in ("https", "http"):
            raise ValueError(f"unsupported endpoint scheme in {raw!r}")
        if parts.username or parts.password:
            raise ValueError(f"credentials not allowed in endpoint URL: {raw!r}")
        host = (parts.hostname or "").lower()
        if not host:
            raise ValueError(f"missing hostname in endpoint: {raw!r}")
        if scheme == "http" and host not in ("127.0.0.1", "localhost", "::1"):
            raise ValueError(f"plain http endpoint must be loopback only: {raw!r}")
        try:
            port = parts.port
        except ValueError as exc:
            raise ValueError(f"invalid port in endpoint {raw!r}") from exc
        if port is None:
            port = 443 if scheme == "https" else 80
        if not (1 <= port <= 65535):
            raise ValueError(f"port out of range in endpoint {raw!r}")
        parsed.add((scheme, host, port))
    return parsed


def _parse_authority(authority: str) -> tuple[str, int] | None:
    authority = authority.strip()
    if not authority or any(ch.isspace() for ch in authority):
        return None
    if authority.startswith("["):
        end = authority.find("]")
        if end == -1 or end + 2 > len(authority) or authority[end + 1] != ":":
            return None
        host = authority[1:end].lower()
        port_s = authority[end + 2 :]
    else:
        if ":" not in authority:
            return None
        host, port_s = authority.rsplit(":", 1)
        host = host.lower()
    if not host or not port_s.isdigit():
        return None
    port = int(port_s)
    if not (1 <= port <= 65535):
        return None
    return host, port


def _read_http_head(conn: socket.socket) -> tuple[bytes, bytes] | None:
    buf = bytearray()
    while len(buf) < MAX_HEADER_BYTES:
        chunk = conn.recv(4096)
        if not chunk:
            return None
        buf.extend(chunk)
        idx = buf.find(b"\r\n\r\n")
        if idx != -1:
            return bytes(buf[:idx]), bytes(buf[idx + 4 :])
    return None


def _send_error(conn: socket.socket, status: int, reason: str, body: str) -> None:
    payload = body.encode("utf-8")
    msg = (
        f"HTTP/1.1 {status} {reason}\r\n"
        f"Content-Type: text/plain; charset=utf-8\r\n"
        f"Content-Length: {len(payload)}\r\n"
        f"Connection: close\r\n\r\n"
    ).encode("ascii") + payload
    try:
        conn.sendall(msg)
    except OSError:
        pass


def _relay_bidirectional(left: socket.socket, right: socket.socket, stop_event: threading.Event) -> None:
    sel = selectors.DefaultSelector()
    try:
        left.setblocking(False)
        right.setblocking(False)
        sel.register(left, selectors.EVENT_READ, right)
        sel.register(right, selectors.EVENT_READ, left)
        while not stop_event.is_set():
            events = sel.select(timeout=1.0)
            if not events:
                continue
            for key, _ in events:
                src: socket.socket = key.fileobj  # type: ignore[assignment]
                dst: socket.socket = key.data
                try:
                    data = src.recv(16384)
                except BlockingIOError:
                    continue
                except OSError:
                    return
                if not data:
                    return
                try:
                    dst.setblocking(True)
                    dst.sendall(data)
                    dst.setblocking(False)
                except OSError:
                    return
    finally:
        sel.close()


class EndpointBroker:
    """Allowlist-enforcing HTTP CONNECT and HTTP forward proxy."""

    def __init__(
        self,
        allowed_endpoints: list[str],
        *,
        bind_tcp: tuple[str, int] | None = None,
        bind_uds: Path | str | None = None,
    ) -> None:
        if bind_tcp is None and bind_uds is None:
            raise ValueError("must specify bind_tcp and/or bind_uds")
        self.allowed = parse_allowed_endpoints(allowed_endpoints)
        self._bind_tcp = bind_tcp
        self._bind_uds = Path(bind_uds) if bind_uds is not None else None
        self._sockets: list[socket.socket] = []
        self._threads: list[threading.Thread] = []
        self._stop = threading.Event()
        self.tcp_address: tuple[str, int] | None = None
        self.uds_path: Path | None = None

    def start(self) -> None:
        if self._bind_tcp is not None:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(self._bind_tcp)
            s.listen(64)
            s.settimeout(0.5)
            self.tcp_address = s.getsockname()
            self._sockets.append(s)

        if self._bind_uds is not None:
            self._bind_uds.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.chmod(self._bind_uds.parent, 0o700)
            except OSError:
                pass
            if self._bind_uds.exists() or self._bind_uds.is_symlink():
                self._bind_uds.unlink(missing_ok=True)
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.bind(str(self._bind_uds))
            os.chmod(self._bind_uds, 0o600)
            s.listen(64)
            s.settimeout(0.5)
            self.uds_path = self._bind_uds
            self._sockets.append(s)

        for sock in self._sockets:
            t = threading.Thread(target=self._accept_loop, args=(sock,), daemon=True)
            t.start()
            self._threads.append(t)

    def stop(self) -> None:
        self._stop.set()
        for sock in self._sockets:
            try:
                sock.close()
            except OSError:
                pass
        for t in self._threads:
            t.join(timeout=2.0)
        self._sockets.clear()
        self._threads.clear()
        if self.uds_path is not None:
            self.uds_path.unlink(missing_ok=True)

    def __enter__(self) -> EndpointBroker:
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.stop()

    def _accept_loop(self, server_sock: socket.socket) -> None:
        while not self._stop.is_set():
            try:
                conn, _ = server_sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            t = threading.Thread(target=self._handle_client, args=(conn,), daemon=True)
            t.start()

    def _handle_client(self, conn: socket.socket) -> None:
        upstream: socket.socket | None = None
        try:
            conn.settimeout(SOCKET_TIMEOUT)
            head_res = _read_http_head(conn)
            if head_res is None:
                return
            head_bytes, rest = head_res
            lines = head_bytes.split(b"\r\n")
            if not lines:
                _send_error(conn, 400, "Bad Request", "Malformed request")
                return
            try:
                req_line = lines[0].decode("ascii")
            except UnicodeDecodeError:
                _send_error(conn, 400, "Bad Request", "Invalid request line")
                return
            parts = req_line.split(" ")
            if len(parts) != 3:
                _send_error(conn, 400, "Bad Request", "Invalid request line")
                return
            method, target, version = parts
            if not version.startswith("HTTP/1."):
                _send_error(conn, 400, "Bad Request", "Unsupported HTTP version")
                return

            if method.upper() == "CONNECT":
                dest = _parse_authority(target)
                if dest is None:
                    _send_error(conn, 400, "Bad Request", "Invalid CONNECT authority")
                    return
                host, port = dest
                if ("https", host, port) not in self.allowed:
                    _send_error(conn, 403, "Forbidden", f"Endpoint {host}:{port} not allowlisted")
                    return
                try:
                    upstream = socket.create_connection((host, port), timeout=SOCKET_TIMEOUT)
                except OSError as exc:
                    _send_error(conn, 502, "Bad Gateway", f"Upstream connect failed: {exc}")
                    return
                conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
                if rest:
                    upstream.sendall(rest)
                _relay_bidirectional(conn, upstream, self._stop)
            else:
                url = urlsplit(target)
                scheme = url.scheme.lower()
                host = (url.hostname or "").lower()
                try:
                    port = url.port
                except ValueError:
                    _send_error(conn, 400, "Bad Request", "Invalid port")
                    return
                if not scheme or not host:
                    _send_error(conn, 400, "Bad Request", "Absolute proxy URL required")
                    return
                if port is None:
                    port = 443 if scheme == "https" else 80
                if (scheme, host, port) not in self.allowed:
                    _send_error(conn, 403, "Forbidden", f"Endpoint {scheme}://{host}:{port} not allowlisted")
                    return
                origin_target = url.path or "/"
                if url.query:
                    origin_target += "?" + url.query
                try:
                    upstream = socket.create_connection((host, port), timeout=SOCKET_TIMEOUT)
                except OSError as exc:
                    _send_error(conn, 502, "Bad Gateway", f"Upstream connect failed: {exc}")
                    return
                fwd_lines = [f"{method} {origin_target} {version}".encode("ascii")]
                has_conn = False
                for hline in lines[1:]:
                    low = hline.lower()
                    if low.startswith(b"proxy-connection:"):
                        continue
                    if low.startswith(b"connection:"):
                        has_conn = True
                        fwd_lines.append(b"Connection: close")
                        continue
                    fwd_lines.append(hline)
                if not has_conn:
                    fwd_lines.append(b"Connection: close")
                upstream.sendall(b"\r\n".join(fwd_lines) + b"\r\n\r\n" + rest)
                _relay_bidirectional(conn, upstream, self._stop)
        except OSError:
            pass
        finally:
            if upstream is not None:
                try:
                    upstream.close()
                except OSError:
                    pass
            try:
                conn.close()
            except OSError:
                pass
