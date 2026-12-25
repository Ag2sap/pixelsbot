from pixelsbot.dashboard import create_app

def test_status_endpoint(tmp_path):
    client = create_app(tmp_path / "observer.sqlite3").test_client()
    response = client.get("/api/status")
    assert response.status_code == 200
    assert response.get_json() == {"total": 0, "recent": []}
    assert client.get("/").status_code == 200
