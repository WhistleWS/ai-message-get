from __future__ import annotations

import os
import signal
import socket
import subprocess
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEV_UP = ROOT / "scripts" / "dev-up.sh"
DEV_DOWN = ROOT / "scripts" / "dev-down.sh"


def _reserve_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen(1)
        return int(sock.getsockname()[1])


def _wait_for_port(port: int, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.1)
    raise AssertionError(f"port {port} did not become ready")


def test_dev_up_detaches_processes_and_status_cleans_stale_pid(tmp_path: Path) -> None:
    backend_port = _reserve_port()
    web_port = _reserve_port()
    run_dir = tmp_path / "run"
    env = os.environ | {
        "DEV_UP_RUN_DIR": str(run_dir),
        "DEV_UP_SKIP_INSTALL": "1",
        "DEV_UP_BACKEND_PORT": str(backend_port),
        "DEV_UP_WEB_PORT": str(web_port),
        "DEV_UP_BACKEND_HEALTH_URL": f"http://127.0.0.1:{backend_port}",
        "DEV_UP_WEB_HEALTH_URL": f"http://127.0.0.1:{web_port}",
        "DEV_UP_BACKEND_CMD": f"python3 -m http.server {backend_port} --bind 127.0.0.1",
        "DEV_UP_WEB_CMD": f"python3 -m http.server {web_port} --bind 127.0.0.1",
    }

    up = subprocess.run(
        [str(DEV_UP)],
        cwd=ROOT,
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )
    assert up.returncode == 0, up.stderr or up.stdout

    backend_pid = int((run_dir / "api.pid").read_text().strip())
    web_pid = int((run_dir / "web.pid").read_text().strip())

    _wait_for_port(backend_port)
    _wait_for_port(web_port)

    os.kill(backend_pid, 0)
    os.kill(web_pid, 0)

    os.kill(backend_pid, signal.SIGTERM)
    time.sleep(0.3)

    status = subprocess.run(
        [str(ROOT / "scripts" / "dev-status.sh")],
        cwd=ROOT,
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )
    assert status.returncode == 0
    assert "backend: stopped" in status.stdout
    assert not (run_dir / "api.pid").exists()

    subprocess.run(
        [str(DEV_DOWN)],
        cwd=ROOT,
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )
