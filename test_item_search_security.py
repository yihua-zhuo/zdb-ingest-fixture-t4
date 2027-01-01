import sqlite3

from app import app


def test_item_search_returns_only_exact_name_matches(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    conn = sqlite3.connect('shop.db')
    conn.execute('CREATE TABLE items (id INTEGER, name TEXT)')
    conn.executemany(
        'INSERT INTO items (id, name) VALUES (?, ?)',
        [(1, 'Tea'), (2, 'Coffee')],
    )
    conn.commit()
    conn.close()

    with app.test_client() as client:
        ordinary_response = client.get('/item', query_string={'name': 'Tea'})
        assert ordinary_response.status_code == 200
        assert ordinary_response.get_json()['items'] == [[1, 'Tea']]

        attack_response = client.get(
            '/item', query_string={'name': "Tea' OR '1'='1"}
        )
        assert attack_response.status_code == 200
        assert attack_response.get_json()['items'] == [], (
            'SQL injection exposed rows outside exact-name search'
        )
