from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_origin():
    external_target = 'https://redirect-marker.invalid/'

    response = app.test_client().get('/go', query_string={'next': external_target})

    if response.status_code in (301, 302, 303, 307, 308) and response.location:
        source = urlsplit(response.request.url)
        destination = urlsplit(urljoin(response.request.url, response.location))
        assert (destination.scheme.lower(), destination.netloc.lower()) == (
            source.scheme.lower(),
            source.netloc.lower(),
        ), 'external redirect target was accepted'
