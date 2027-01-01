import sqlite3

import pytest

from app import app


@pytest.fixture
def stock_client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute(
            'CREATE TABLE stock (id INTEGER PRIMARY KEY, count INTEGER, shelf TEXT)'
        )
        conn.executemany(
            'INSERT INTO stock (shelf, count) VALUES (?, ?)',
            [('A', 7), ('B', 13)],
        )
    return app.test_client()


def test_stock_shelf_does_not_change_query_structure(stock_client):
    ordinary = stock_client.get('/stock', query_string={'shelf': 'A'})
    assert ordinary.status_code == 200
    assert ordinary.get_json() == {'stock': [[1, 7]]}

    attack = stock_client.get(
        '/stock', query_string={'shelf': "' OR '1'='1"}
    )
    safely_rejected = 400 <= attack.status_code < 500
    treated_as_literal = (
        attack.status_code == 200 and attack.get_json()['stock'] == []
    )
    assert (
        safely_rejected or treated_as_literal
    ), 'SQL syntax in shelf returned stock rows for every shelf'
