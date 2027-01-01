import sqlite3

from app import app


def test_stock_shelf_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE stock (id INTEGER, shelf TEXT, count INTEGER)")
        conn.executemany(
            "INSERT INTO stock (id, shelf, count) VALUES (?, ?, ?)",
            [(1, "front", 9), (2, "back", 3)],
        )

    client = app.test_client()

    ordinary = client.get("/stock", query_string={"shelf": "front"})
    assert ordinary.status_code == 200
    assert ordinary.get_json() == {"stock": [[1, 9]]}

    attack = client.get("/stock", query_string={"shelf": "' OR 1=1 -- "})
    assert attack.status_code == 200
    assert attack.get_json() == {"stock": []}, (
        "a shelf value must select only an exact shelf match"
    )
