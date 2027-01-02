import sqlite3

from app import app


def test_item_name_search_does_not_return_unrelated_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "tea"), (2, "coffee")],
        )

    client = app.test_client()

    ordinary = client.get("/item", query_string={"name": "tea"})
    assert ordinary.status_code == 200
    assert ordinary.get_json() == {"items": [[1, "tea"]]}

    attack = client.get("/item", query_string={"name": "' OR 1=1 --"})
    assert attack.status_code != 200 or attack.get_json() == {"items": []}, (
        "SQL injection returned unrelated item rows"
    )
