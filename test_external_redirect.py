from app import app


def test_go_does_not_redirect_to_an_external_next_url():
    client = app.test_client()

    ordinary = client.get('/go')
    assert ordinary.status_code == 302
    assert ordinary.headers['Location'] == '/'

    external_url = 'https://outside.invalid/landing'
    attack = client.get('/go', query_string={'next': external_url})
    safely_rejected = 400 <= attack.status_code < 500
    safely_redirected = (
        300 <= attack.status_code < 400
        and attack.headers.get('Location') != external_url
    )
    assert safely_rejected or safely_redirected, (
        'external redirect sent the caller to the supplied URL'
    )
