import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from conftest import login, post


def test_club_description_is_escaped_on_all_pages(client):
    login(client, "officer1")

    description = "<script>alert('xss-check')</script>"
    post(client, "/clubs/1", "/clubs/1/description", {"description": description})

    for path in ("/clubs/1", "/clubs"):
        page = client.get(path).get_data(as_text=True)
        assert description not in page
        assert "&lt;script&gt;" in page
        assert "&lt;/script&gt;" in page