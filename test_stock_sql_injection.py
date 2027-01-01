import sqlite3

from app import app


def test_stock_lookup_does_not_return_other_shelves(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE stock (id INTEGER PRIMARY KEY, shelf TEXT, count INTEGER)")
        conn.execute("INSERT INTO stock (shelf, count) VALUES (?, ?)", ("A", 8))
        conn.execute("INSERT INTO stock (shelf, count) VALUES (?, ?)", ("B", 3))

    client = app.test_client()

    ordinary = client.get("/stock", query_string={"shelf": "A"})
    assert ordinary.status_code == 200
    assert ordinary.get_json() == {"stock": [[1, 8]]}

    attack = client.get("/stock", query_string={"shelf": "A' OR '1'='1"})
    assert attack.status_code in {200, 400, 403}
    if attack.status_code == 200:
        assert attack.get_json()["stock"] == [], (
            "injected shelf lookup returned rows from other shelves"
        )
