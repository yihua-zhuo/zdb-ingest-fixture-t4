import sqlite3

from app import app


def test_item_name_search_does_not_return_rows_from_sql_syntax(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("ordinary-item",), ("second-item",)],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "ordinary-item"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["items"] == [[1, "ordinary-item"]]

    attack_response = client.get("/item", query_string={"name": "' OR '1'='1"})
    returned_items = (
        attack_response.get_json().get("items", [])
        if attack_response.status_code == 200 and attack_response.is_json
        else []
    )
    assert not returned_items, (
        "SQL injection returned records for a nonmatching name: "
        f"{returned_items!r}"
    )
