# PixelsBot Modern Observer v0.1

Linux-first, CPU-only, **observe-only** foundation for HG680P Armbian.

## Safety boundary

This version captures the selected X11 monitor, performs OpenCV template matching, and stores detections in SQLite. It has no mouse/keyboard input adapter and does not import PyAutoGUI, xdotool, or keyboard automation. The dashboard binds to `127.0.0.1` only; do not expose it to a public network.

## Requirements

- Python 3.11+
- Active X11 desktop session, using the same Linux user as the game session
- Project-specific virtual environment; do not reuse `/home/Applications/.venv`

## Setup (instructions only; not executed on HG680P)

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

If capture reports missing X11 libraries, stop and inspect the missing dependency before installing system packages. This branch does not modify system packages or device configuration.

## Run

From the repository root, in an X11 terminal:

```bash
PYTHONPATH=app python -m pixelsbot.cli observe --config config/observer.toml
```

In a second terminal, start the dashboard:

```bash
PYTHONPATH=app python -m pixelsbot.cli --config config/observer.toml dashboard
```

Open `http://127.0.0.1:8765` on HG680P itself. Stop observation with Ctrl+C. Default capture interval is two seconds. The template directory `assets/templates` is intentionally not populated yet; legacy images must be validated against fresh target screenshots first.

## Tests

```bash
PYTHONPATH=app pytest -q
```

Tests use synthetic frames and temporary SQLite databases. They do not need an X11 display and do not send game input.

## Legacy scripts

The original Windows-oriented scripts remain for reference only and are not part of this observer execution path.
