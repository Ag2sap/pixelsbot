"""CLI for PixelsBot Modern Observer."""
from __future__ import annotations
import argparse
import time
import tomllib
from pathlib import Path
from pixelsbot.capture import ScreenCapture
from pixelsbot.dashboard import create_app
from pixelsbot.storage import DetectionStore
from pixelsbot.vision import find_templates

def load_config(path: str) -> dict:
    with Path(path).open("rb") as handle:
        return tomllib.load(handle)

def run_observer(config: dict, once: bool = False) -> None:
    opts, paths = config.get("observer", {}), config.get("paths", {})
    capture = ScreenCapture(int(opts.get("monitor", 0)))
    store = DetectionStore(paths.get("database", "data/observer.sqlite3"))
    interval = max(0.25, float(opts.get("capture_interval_seconds", 2.0)))
    threshold = float(opts.get("match_threshold", 0.90))
    templates = paths.get("templates", "assets/templates")
    print("Observer active: read-only; no game input will be sent.")
    while True:
        frame = capture.capture()
        matches = find_templates(frame, templates, threshold)
        store.add_many(matches)
        print(f"Captured {frame.shape[1]}x{frame.shape[0]} | {len(matches)} match(es)")
        if once:
            return
        time.sleep(interval)

def main() -> None:
    parser = argparse.ArgumentParser(prog="pixelsbot-observer")
    parser.add_argument("--config", default="config/observer.toml")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("observe", help="capture and detect without game input")
    dash = sub.add_parser("dashboard", help="start local read-only dashboard")
    dash.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    config = load_config(args.config)
    database = config.get("paths", {}).get("database", "data/observer.sqlite3")
    if args.command == "observe":
        run_observer(config)
    else:
        create_app(database).run(host="127.0.0.1", port=args.port, debug=False, use_reloader=False)

if __name__ == "__main__":
    main()
