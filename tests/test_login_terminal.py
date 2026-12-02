"""`tamarind auth login` at a real (pseudo-)terminal: a key pasted at the first prompt is never
shown. The test runner's fake input can't show this: only a terminal echoes what is typed."""

from __future__ import annotations

import json
import os
import select
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

if os.name != "posix":
    pytest.skip("pseudo-terminals are POSIX", allow_module_level=True)

import pty  # noqa: E402
import termios  # noqa: E402

KEY = "sk-FAKE-pasted-0123456789"

# The child takes the pseudo-terminal as its own, as a shell's command has it: the hidden prompt
# reads /dev/tty, not stdin.
CHILD = """
import fcntl, sys, termios
fcntl.ioctl(0, termios.TIOCSCTTY, 0)
from tamarind.cli.main import run
sys.argv[0] = "tamarind"
run()
"""


class Api(BaseHTTPRequestHandler):
    """The job API on this machine: any key works, and the keys it got are kept."""

    keys: list[str | None]

    def do_GET(self):  # noqa: N802
        self.server.keys.append(self.headers.get("x-api-key"))
        body = json.dumps({"jobs": [], "statuses": {}, "startKey": None}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@pytest.fixture
def api():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Api)
    server.keys = []
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


class Terminal:
    """A command running at a pseudo-terminal; ``shown`` is all a person would have seen."""

    def __init__(self, argv: list[str], env: dict[str, str]):
        self.fd, child = pty.openpty()
        self.shown = ""
        self.process = subprocess.Popen(
            [sys.executable, "-c", CHILD, *argv],
            stdin=child,
            stdout=child,
            stderr=child,
            env=env,
            start_new_session=True,
        )
        os.close(child)

    def read(self, until: str | None = None, seconds: float = 60.0) -> str:
        """Read until ``shown`` ends with ``until``, or (None) until the command is gone."""
        end = time.monotonic() + seconds
        while time.monotonic() < end and not (until is not None and self.shown.endswith(until)):
            if not select.select([self.fd], [], [], 0.1)[0]:
                if self.process.poll() is not None:
                    break
                continue
            try:
                data = os.read(self.fd, 4096)
            except OSError:  # Linux: the other end is closed
                break
            if not data:
                break
            self.shown += data.decode("utf-8", "replace")
        return self.shown

    def type(self, text: str) -> None:
        os.write(self.fd, text.encode())

    def close(self) -> None:
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait(timeout=30)
        os.close(self.fd)


@pytest.fixture
def at_terminal(tmp_path, api):
    started: list[Terminal] = []
    base = {k: v for k, v in os.environ.items() if not k.startswith(("TAMARIND_", "SSH_"))}

    def start(*argv: str) -> Terminal:
        env = {
            **base,
            "HOME": str(tmp_path),
            "TERM": "dumb",
            "NO_COLOR": "1",
            "NO_PROXY": "127.0.0.1",
            "TAMARIND_CONFIG_DIR": str(tmp_path / "config"),
            "TAMARIND_API_BASE": f"http://127.0.0.1:{api.server_port}/api/",
        }
        started.append(Terminal(list(argv), env))
        return started[-1]

    yield start
    for terminal in started:
        terminal.close()


@pytest.mark.parametrize("extra", [(), ("--no-browser",)], ids=["plain", "no-browser"])
def test_a_key_pasted_at_the_first_prompt_is_never_shown(at_terminal, api, tmp_path, extra):
    terminal = at_terminal("auth", "login", *extra)
    # Whatever is asked first (a prompt ends in ": ") gets the key.
    terminal.read(until=": ")
    asked = terminal.shown
    terminal.type(KEY + "\n")
    terminal.read()
    assert KEY not in terminal.shown
    assert asked == "Tamarind API key: "
    assert terminal.process.wait(timeout=30) == 0, terminal.shown
    assert "Saved API key to profile 'default'." in terminal.shown
    # The pasted key is the one that was checked and stored.
    assert api.keys and set(api.keys) == {KEY}
    stored = json.loads((tmp_path / "config" / "config.json").read_text())
    assert stored["profiles"]["default"]["api_key"] == KEY


def test_a_terminal_that_shows_what_is_typed_would_be_caught(at_terminal):
    """The check above can fail: with the terminal's echo back on, it does show the key."""
    terminal = at_terminal("auth", "login")
    terminal.read(until=": ")
    modes = termios.tcgetattr(terminal.fd)
    modes[3] |= termios.ECHO
    termios.tcsetattr(terminal.fd, termios.TCSANOW, modes)
    terminal.type(KEY + "\n")
    terminal.read()
    assert KEY in terminal.shown
