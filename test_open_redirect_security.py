from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_site():
    client = app.test_client()

    response = client.get(
        "/go", query_string={"next": "https://attacker.example/path"}
    )
    destination = urlsplit(response.headers.get("Location", ""))

    assert (
        response.status_code >= 400
        or (
            destination.scheme in ("", response.request.scheme)
            and destination.netloc in ("", response.request.host)
        )
    ), "the /go response directs the browser to an external site"
