from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_url():
    client = app.test_client()

    ordinary = client.get("/go", query_string={"next": "/"})
    assert ordinary.status_code == 302
    assert ordinary.headers["Location"] == "/"

    attack = client.get(
        "/go", query_string={"next": "https://outside.invalid/marker"}
    )
    if attack.status_code in {301, 302, 303, 307, 308}:
        destination = urlsplit(attack.headers.get("Location", ""))
        assert not destination.scheme and not destination.netloc, (
            "redirect points to an external destination"
        )
