"""CONNECT-only proxy that lets a run container reach its model's service and nothing else."""
import socket, sys, threading

ALLOWED = [a for a in sys.argv[1].split(',') if a]

def allowed(host):
    return any(host == a or (a.startswith('.') and host.endswith(a)) for a in ALLOWED)

def pipe(source, target):
    try:
        while data := source.recv(65536):
            target.sendall(data)
    except OSError:
        pass
    finally:
        for s in (source, target):
            try: s.shutdown(socket.SHUT_RDWR)
            except OSError: pass

def handle(client):
    request = b''
    while b'\r\n\r\n' not in request:
        chunk = client.recv(4096)
        if not chunk: return client.close()
        request += chunk
    parts = request.split(b' ')
    host, _, port = parts[1].decode(errors='replace').partition(':')
    if parts[0] != b'CONNECT' or port != '443' or not allowed(host):
        print('DENY', host, port, flush=True)
        client.sendall(b'HTTP/1.1 403 Forbidden\r\n\r\n')
        return client.close()
    print('ALLOW', host, flush=True)
    try: upstream = socket.create_connection((host, 443), timeout=15)
    except OSError:
        client.sendall(b'HTTP/1.1 502 Bad Gateway\r\n\r\n'); return client.close()
    upstream.settimeout(None)
    client.sendall(b'HTTP/1.1 200 Connection established\r\n\r\n')
    threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
    pipe(upstream, client)

server = socket.create_server(('0.0.0.0', 3128))
while True:
    threading.Thread(target=handle, args=(server.accept()[0],), daemon=True).start()
