import sqlite3

import pytest

from app import app


@pytest.fixture
def item_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "catalog-item"), (2, "restricted-item")],
        )


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_routes_treat_name_as_data(route, item_database):
    with app.test_client() as client:
        benign_response = client.get(route, query_string={"name": "catalog-item"})
        assert benign_response.json["items"] == [[1, "catalog-item"]]

        injected_response = client.get(route, query_string={"name": "' OR '1'='1"})
        assert injected_response.json["items"] == [], "SQL injection exposed rows"
