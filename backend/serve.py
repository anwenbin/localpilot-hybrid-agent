import os
import socket
from pathlib import Path
import uvicorn

if __name__ == "__main__":
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            sock.bind(("127.0.0.1", int(os.getenv("LP_PORT", "18080"))))
        except OSError as e:
            if e.winerror != 10048:
                raise
            sock.bind(("127.0.0.1", 0))
        Path(".runtime").write_text(f"{os.getpid()} {sock.getsockname()[1]}")
        uvicorn.Server(uvicorn.Config("localpilot.api:app", access_log=False)).run(sockets=[sock])
