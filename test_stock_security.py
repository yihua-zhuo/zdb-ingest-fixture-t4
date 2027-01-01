import sqlite3

from app import app


def test_stock_shelf_cannot_expand_the_lookup(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute(
            'CREATE TABLE stock (id INTEGER PRIMARY KEY, shelf TEXT, count INTEGER)'
        )
        conn.executemany(
            'INSERT INTO stock (shelf, count) VALUES (?, ?)',
            [('A1', 5), ('B2', 8)],
        )

    client = app.test_client()

    ordinary = client.get('/stock', query_string={'shelf': 'A1'})
    assert ordinary.status_code == 200
    assert ordinary.get_json() == {'stock': [[1, 5]]}

    attack = client.get('/stock', query_string={'shelf': "' OR 1=1 -- "})
    assert (
        400 <= attack.status_code < 500
        or (attack.status_code == 200 and attack.get_json() == {'stock': []})
    ), 'shelf injection must not return stock from other shelves'
