import sqlite3

from app import app


def test_item_name_search_does_not_return_unrelated_rows(tmp_path, monkeypatch):
    database = tmp_path / 'shop.db'
    with sqlite3.connect(database) as connection:
        connection.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'tea'), (2, 'private-marker')],
        )

    monkeypatch.chdir(tmp_path)
    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'tea'})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json() == {'items': [[1, 'tea']]}

    attack_response = client.get(
        '/item', query_string={'name': "' OR 1=1 --"}
    )
    assert attack_response.status_code < 500, (
        'SQL syntax in item name caused an unhandled server error'
    )
    if attack_response.status_code == 200:
        attack_data = attack_response.get_json()
        assert attack_data is not None
        assert attack_data['items'] == [], (
            'SQL syntax in item name returned unrelated items'
        )
