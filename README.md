# port

[![CI](https://github.com/synt2x/port/actions/workflows/ci.yml/badge.svg)](https://github.com/synt2x/port/actions/workflows/ci.yml)

**English** · [Русский](README.ru.md)

🔌 A tiny zero-dependency CLI that checks whether a TCP port is free. It performs a real TCP connection, so "free" means nothing is accepting connections on that address.

## 🚀 Install

Python 3.10+, zero dependencies.

```bash
git clone https://github.com/synt2x/port.git
cd port
chmod +x port.py
./port.py --help
```

Or install it as a command with pipx:

```bash
pipx install --editable .
port --help
```

## 🧪 Usage

```bash
port PORT [--host 127.0.0.1] [--wait SECONDS] [--json]
```

- 🔎 A connection attempt with a 0.5 s timeout decides the result.
- ⚠️ `argparse` shows usage and exits with code 2 on bad input.
- 🔁 `--wait` polls every 0.2 s until the port is free or the deadline passes.

## ⚡ Examples

```bash
$ port 3000
free

$ port 3000
busy

$ port 3000 --wait 10
free

$ port 5432 --host 127.0.0.1 --json
{"port": 5432, "host": "127.0.0.1", "busy": true}
```

## ⚙️ Options

| Option | Description |
| --- | --- |
| `--host HOST` | 🌐 Host to connect to. Default: `127.0.0.1`. |
| `--wait SECONDS` | ⏳ Poll every 0.2 s until the port is free or the deadline passes. |
| `--json` | 📦 Print `{"port": ..., "host": ..., "busy": ...}`. |
| `--version` | 🏷️ Print the version. |

`--wait 0` performs a single check. A wait timeout reports the final state, usually `busy`.

## 🚦 Exit codes

| Code | Meaning |
| --- | --- |
| `0` | ✅ port is free |
| `1` | 🔴 port is busy, or `--wait` timed out while busy |
| `2` | ❌ invalid port or wait time, unresolvable host, connection error |

```bash
# Wait for a dev server to stop before starting a new one
while ! port 3000 --wait 5; do
  echo "port 3000 is still busy"
done
```

## 🔍 How it works

`port` resolves the host and calls `connect_ex` on every address it gets. A successful TCP handshake means the port is busy; a refused or timed-out connection means it is free. There is no network access beyond the host you ask for, no temporary files, and no elevated privileges.

## 🛠 Development

```bash
python -m pip install pytest
python -m pytest -q
```

Or with the Makefile:

```bash
make test
```

## 📄 License

MIT
