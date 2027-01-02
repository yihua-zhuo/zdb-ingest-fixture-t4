import sqlite3

from app import app


def test_item_search_does_not_return_rows_from_injected_sql(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Green Tea",), ("Black Coffee",)],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "Green Tea"})
    assert ordinary_response.get_json()["items"] == [[1, "Green Tea"]]

    attack_response = client.get("/item", query_string={"name": "missing' OR '1'='1"})
    assert attack_response.get_json()["items"] == [], (
        "injected search must not return unrelated item rows"
    )
