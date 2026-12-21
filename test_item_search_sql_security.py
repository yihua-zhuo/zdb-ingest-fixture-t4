import os
import sqlite3

import pytest

from app import app


@pytest.fixture
def shop_database(tmp_path):
    database_path = tmp_path / "shop.db"
    connection = sqlite3.connect(database_path)
    connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
    connection.executemany(
        "INSERT INTO items (id, name) VALUES (?, ?)",
        [(1, "ordinary-item"), (2, "another-item")],
    )
    connection.commit()
    connection.close()

    previous_directory = os.getcwd()
    os.chdir(tmp_path)
    try:
        yield
    finally:
        os.chdir(previous_directory)


def test_item_name_search_does_not_interpret_sql_syntax(shop_database):
    client = app.test_client()

    benign_response = client.get("/item", query_string={"name": "ordinary-item"})
    assert benign_response.get_json()["items"] == [[1, "ordinary-item"]]

    attack_response = client.get("/item", query_string={"name": "' OR 1=1 --"})
    assert attack_response.get_json()["items"] == [], (
        "SQL syntax changed the exact-name search result"
    )
