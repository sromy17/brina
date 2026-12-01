"""Roku ECP module tests -- a stub HTTP server stands in for
the real Roku so the wire format is proven without hardware:
POST paths, the device-info parse, the power-mode read, and
the rule that apply() NEVER raises (a dead Roku must not kill
a room mode)."""
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from app import roku
from app.config import settings

DEVICE_INFO = b"""<?xml version="1.0" encoding="UTF-8" ?>
<device-info>
  <model-name>Roku Ultra</model-name>
  <model-number>4670RW</model-number>
  <power-mode>PowerOn</power-mode>
</device-info>"""

seen: list[tuple[str, str]] = []


class Stub(BaseHTTPRequestHandler):
    def _go(self):
        seen.append((self.command, self.path))
        body = DEVICE_INFO if self.path == "/query/device-info" else b""
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = _go
    do_POST = _go

    def log_message(self, *a):  # keep pytest output clean
        pass


@pytest.fixture()
def stub_roku(monkeypatch):
    seen.clear()
    server = HTTPServer(("127.0.0.1", 0), Stub)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(settings, "roku_ip", "127.0.0.1")
    monkeypatch.setattr(roku, "PORT", port)
    yield server
    server.shutdown()


def test_power_off_posts_the_key(stub_roku):
    roku.power_off()
    assert ("POST", "/keypress/PowerOff") in seen


def test_power_on_and_home(stub_roku):
    roku.power_on()
    roku.home()
    assert ("POST", "/keypress/PowerOn") in seen
    assert ("POST", "/keypress/Home") in seen


def test_unknown_key_rejected_before_the_wire(stub_roku):
    with pytest.raises(roku.RokuError):
        roku.keypress("LaunchTheMissiles")
    assert seen == []


def test_device_info_parse_and_is_on(stub_roku):
    info = roku.device_info()
    assert info["model_number"] == "4670RW"
    assert info["power_mode"] == "PowerOn"
    assert roku.is_on() is True


def test_apply_swallows_a_dead_roku(monkeypatch):
    monkeypatch.setattr(settings, "roku_ip", "127.0.0.1")
    monkeypatch.setattr(roku, "PORT", 1)  # nothing listens there
    ok, msg = roku.apply("off")
    assert ok is False
    assert "skipped" in msg


def test_apply_unconfigured(monkeypatch):
    monkeypatch.setattr(settings, "roku_ip", "")
    ok, msg = roku.apply("off")
    assert ok is False
    assert "ROKU_IP" in msg


def test_modes_carry_the_roku_step():
    from app.room_modes import build_plan
    assert build_plan("work")["roku"] == "off"
    assert build_plan("relax")["roku"] == "on"
    assert build_plan("off")["roku"] == "off"
    assert build_plan("sleep")["roku"] is None
    assert any("Roku" in s for s in build_plan("work")["automated_steps"])
