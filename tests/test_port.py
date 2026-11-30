"""Tests for the port CLI."""

from __future__ import annotations

import contextlib
import json
import socket
import threading
from typing import Iterator

import pytest

import port


@contextlib.contextmanager
def listening_socket() -> Iterator[tuple[socket.socket, int]]:
    """Yield a socket that is listening on 127.0.0.1 and its port."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", 0))
    sock.listen(128)
    try:
        yield sock, sock.getsockname()[1]
    finally:
        sock.close()


def free_port() -> int:
    """Return a port that was just released by the OS."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    try:
        return sock.getsockname()[1]
    finally:
        sock.close()


def test_busy_port(capsys: pytest.CaptureFixture[str]) -> None:
    with listening_socket() as (_sock, port_number):
        code = port.main([str(port_number)])

    assert code == 1
    assert capsys.readouterr().out.strip() == "busy"


def test_free_port(capsys: pytest.CaptureFixture[str]) -> None:
    code = port.main([str(free_port())])

    assert code == 0
    assert capsys.readouterr().out.strip() == "free"


@pytest.mark.parametrize("value", ["0", "65536", "-1", "abc"])
def test_invalid_port_exits_with_2(
    value: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as excinfo:
        port.main([value])

    assert excinfo.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "invalid port" in captured.err


def test_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    with listening_socket() as (_sock, port_number):
        code = port.main([str(port_number), "--json"])

    assert code == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "port": port_number,
        "host": "127.0.0.1",
        "busy": True,
    }


def test_wait_returns_when_port_frees(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with listening_socket() as (sock, port_number):
        timer = threading.Timer(0.4, sock.close)
        timer.start()
        try:
            code = port.main([str(port_number), "--wait", "3"])
        finally:
            timer.cancel()

    assert code == 0
    assert capsys.readouterr().out.strip() == "free"


def test_wait_times_out_on_busy_port(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with listening_socket() as (_sock, port_number):
        code = port.main([str(port_number), "--wait", "0.3"])

    assert code == 1
    assert capsys.readouterr().out.strip() == "busy"


def test_negative_wait_is_rejected() -> None:
    with pytest.raises(SystemExit) as excinfo:
        port.main(["3000", "--wait", "-1"])

    assert excinfo.value.code == 2


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        port.main(["--version"])

    assert excinfo.value.code == 0
    assert port.__version__ in capsys.readouterr().out
