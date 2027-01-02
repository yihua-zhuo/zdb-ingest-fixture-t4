import sqlite3

from app import app


def test_item_search_does_not_return_rows_outside_exact_name(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.execute('INSERT INTO items (name) VALUES (?)', ('ordinary-item',))
        conn.execute('INSERT INTO items (name) VALUES (?)', ('marker-item',))

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'ordinary-item'})
    assert ordinary_response.get_json() == {'items': [[1, 'ordinary-item']]}

    attack_response = client.get(
        '/item', query_string={'name': "' OR name = 'marker-item' -- "}
    )
    assert attack_response.get_json() == {'items': []}, (
        'SQL syntax in name search returned a non-exact match'
    )
