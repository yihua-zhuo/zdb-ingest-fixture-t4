from urllib.parse import urlsplit

from app import app


def test_go_redirect_stays_within_application():
    client = app.test_client()

    ordinary = client.get('/go', query_string={'next': '/'})
    assert ordinary.status_code in (301, 302, 303, 307, 308)
    ordinary_destination = urlsplit(ordinary.headers.get('Location', ''))
    assert ordinary_destination.path == '/'
    assert ordinary_destination.hostname in (None, 'localhost')

    attack = client.get('/go', query_string={'next': 'https://outside.invalid/marker'})
    attack_destination = urlsplit(attack.headers.get('Location', ''))
    assert attack_destination.hostname in (None, 'localhost')
