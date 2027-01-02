import sqlite3

import pytest

from app import app


@pytest.mark.parametrize('route', ['/item', '/item2'])
def test_item_lookup_name_cannot_change_the_query(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('tea',), ('marker',)],
        )

    client = app.test_client()

    ordinary = client.get(route, query_string={'name': 'tea'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'tea']]

    attack = client.get(
        route,
        query_string={'name': "missing' OR '1'='1"},
    )
    assert attack.status_code == 200 or 400 <= attack.status_code < 500
    if attack.status_code == 200:
        assert attack.get_json()['items'] == [], (
            'SQL injection returned rows outside the requested name'
        )
