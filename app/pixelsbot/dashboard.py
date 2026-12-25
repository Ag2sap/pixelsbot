"""Read-only dashboard bound to localhost."""
from pathlib import Path
from flask import Flask, jsonify
from pixelsbot.storage import DetectionStore

def create_app(database: str | Path) -> Flask:
    app = Flask(__name__)
    store = DetectionStore(database)

    @app.get("/")
    def index():
        return """<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>PixelsBot Observer</title><h1>PixelsBot Modern Observer</h1><p>Read-only mode: no game input is available.</p><p id='summary'>Loading…</p><pre id='items'></pre><script>async function refresh(){const r=await fetch('/api/status');const d=await r.json();document.getElementById('summary').textContent='Saved detections: '+d.total;document.getElementById('items').textContent=JSON.stringify(d.recent,null,2);}refresh();setInterval(refresh,3000);</script></html>"""

    @app.get("/api/status")
    def status():
        return jsonify(total=store.count(), recent=store.recent(50))
    return app
