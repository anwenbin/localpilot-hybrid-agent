import os
import socket
from pathlib import Path
import uvicorn

def bind(sock,port):
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    try:
        sock.bind(("127.0.0.1",port))
    except OSError as e:
        if e.winerror not in (10048,10013):
            raise
        sock.bind(("127.0.0.1",0))


if __name__ == "__main__":
    with socket.socket() as sock:
        bind(sock,int(os.getenv("LP_PORT","18080")))
        Path(".runtime").write_text(f"{os.getpid()} {sock.getsockname()[1]}")
        uvicorn.Server(uvicorn.Config("localpilot.api:app", access_log=False)).run(sockets=[sock])
