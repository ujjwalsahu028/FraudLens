import socket
import subprocess
import sys
import time
import urllib.request

from streamlit.testing.v1 import AppTest


def smoke():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.headless=true",
            "--server.address=127.0.0.1",
            f"--server.port={port}",
        ]
    )
    try:
        for _ in range(60):
            try:
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/_stcore/health", timeout=2
                ) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.5)
        else:
            raise RuntimeError("Startup timeout")
        app = AppTest.from_file("../app.py", default_timeout=120).run()
        assert not app.exception
        pages = app.radio[0].options
        assert len(pages) == 12
        for page in pages:
            app.radio[0].set_value(page).run()
            assert not app.exception, page
        print("Healthy server and 12 pages")
    finally:
        server.terminate()
        server.wait(timeout=20)


if __name__ == "__main__":
    smoke()
