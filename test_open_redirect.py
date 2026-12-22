from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_origin():
    response = app.test_client().get(
        "/go", query_string={"next": "https://phishing.test/marker"}
    )

    location = response.headers.get("Location", "")
    is_redirect = 300 <= response.status_code < 400
    assert not is_redirect or urlsplit(location).netloc == "", (
        "redirect must stay on the application origin"
    )
