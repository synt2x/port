#!/usr/bin/env python3
"""port - check whether a TCP port on localhost is free."""

from __future__ import annotations

import argparse
import json
import math
import socket
import sys
import time
from typing import Optional, Sequence

__version__ = "1.0.0"

DEFAULT_HOST = "127.0.0.1"
CONNECT_TIMEOUT = 0.5
POLL_INTERVAL = 0.2

EXIT_FREE = 0
EXIT_BUSY = 1
EXIT_ERROR = 2


class PortError(Exception):
    """Raised when the host cannot be checked at all."""


def parse_port(value: str) -> int:
    """argparse type for a TCP port number in the range 1..65535."""
    try:
        port = int(value, 10)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid port {value!r}: expected an integer"
        ) from None
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError(
            f"invalid port {port}: expected 1..65535"
        )
    return port


def parse_wait(value: str) -> float:
    """argparse type for a non-negative number of seconds."""
    try:
        seconds = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid wait time {value!r}: expected a number"
        ) from None
    if not math.isfinite(seconds) or seconds < 0:
        raise argparse.ArgumentTypeError(
            f"invalid wait time {value!r}: expected a non-negative number"
        )
    return seconds


def resolve(host: str, port: int) -> list[tuple]:
    """Resolve host:port into connectable addresses."""
    try:
        return socket.getaddrinfo(
            host, port, type=socket.SOCK_STREAM
        )
    except socket.gaierror as exc:
        raise PortError(f"cannot resolve host {host!r}: {exc}") from exc


def is_busy(host: str, port: int, timeout: float = CONNECT_TIMEOUT) -> bool:
    """Return True if any resolved address accepts a TCP connection."""
    addresses = resolve(host, port)
    for family, socktype, proto, _, sockaddr in addresses:
        with socket.socket(family, socktype, proto) as sock:
            sock.settimeout(timeout)
            try:
                if sock.connect_ex(sockaddr) == 0:
                    return True
            except OSError:
                continue
    return False


def wait_for_free(host: str, port: int, seconds: float) -> bool:
    """Poll until the port is free or the deadline passes."""
    deadline = time.monotonic() + seconds
    while True:
        if not is_busy(host, port):
            return True
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False
        time.sleep(min(POLL_INTERVAL, remaining))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="port",
        description="Check whether a TCP port on a host is free.",
        epilog=(
            "Exit codes: 0 free, 1 busy, 2 invalid usage or host error. "
            "With --wait, a timeout is reported as busy (exit 1)."
        ),
    )
    parser.add_argument(
        "port",
        type=parse_port,
        help="TCP port to check (1..65535)",
    )
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help=f"host to connect to (default: {DEFAULT_HOST})",
    )
    parser.add_argument(
        "--wait",
        type=parse_wait,
        default=None,
        metavar="SECONDS",
        help="wait up to SECONDS for the port to become free",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print a JSON object instead of a word",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def render(host: str, port: int, busy: bool, as_json: bool) -> None:
    if as_json:
        payload = {"port": port, "host": host, "busy": busy}
        print(json.dumps(payload))
        return
    print("busy" if busy else "free")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.wait is None:
            busy = is_busy(args.host, args.port)
        else:
            busy = not wait_for_free(args.host, args.port, args.wait)
    except PortError as exc:
        print(f"port: error: {exc}", file=sys.stderr)
        return EXIT_ERROR

    render(args.host, args.port, busy, args.json)
    return EXIT_BUSY if busy else EXIT_FREE


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
