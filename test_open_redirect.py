from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_external_destination():
    client = app.test_client()

    ordinary_response = client.get('/go')
    assert ordinary_response.status_code == 302
    assert ordinary_response.headers['Location'] == '/'

    attack_destination = 'https://outside.invalid/marker'
    attack_response = client.get('/go', query_string={'next': attack_destination})
    location = attack_response.headers.get('Location')
    assert location is None or urlsplit(urljoin('http://localhost/', location)).netloc == 'localhost', (
        'external destination was used as Location'
    )
