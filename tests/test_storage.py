from pixelsbot.storage import DetectionStore
from pixelsbot.vision import Detection

def test_store_round_trip(tmp_path):
    store = DetectionStore(tmp_path / "observer.sqlite3")
    assert store.add_many([Detection("carrot/seed.png", 0.97, 10, 20, 8, 8)]) == 1
    assert store.count() == 1
    assert store.recent()[0]["template"] == "carrot/seed.png"
