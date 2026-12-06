"""Run from the repo root: uv run --with playwright python -m webapp.check_home"""

from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from lemon import app, database


def check():
    # Fail instead of accidentally verifying the pre-build fallback form.
    template = app.app.jinja_env.get_template("build/home_search.html")
    fragment = template.render(matches_url="/matches")
    assert fragment.strip() in app.app.test_client().get("/").get_data(as_text=True)
    with (
        TemporaryDirectory() as tmp,
        patch.object(database, "DATABASE_PATH", Path(tmp) / "test.db"),
        patch.object(app, "get_api_key", return_value=""),
        patch.object(app, "fetch_recent_games", return_value={"matches": []}) as fetch,
        make_server("127.0.0.1", 0, app.app) as server,
        sync_playwright() as playwright,
    ):
        origin = f"http://127.0.0.1:{server.server_port}"
        browser = playwright.chromium.launch(channel="chrome")
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            page = browser.new_page()
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin + "/") else r.abort())
            page.goto(origin)
            field = page.get_by_role("searchbox", name="Riot ID", exact=True)
            submit = page.get_by_role("button", name="Search player")
            submit.click()
            assert field.evaluate("el => el.validity.valueMissing")
            assert page.url == origin + "/"
            field.fill("Game Name#TAG")
            with page.expect_navigation() as navigation:
                submit.click()
            assert navigation.value.status == 200
            url = urlsplit(page.url)
            assert url.path == "/matches" and not url.fragment
            assert parse_qs(url.query) == {"player_name": ["Game Name#TAG"]}
            assert fetch.call_args.args == ("Game Name#TAG",)
        finally:
            server.shutdown()
            thread.join()
            browser.close()


if __name__ == "__main__":
    check()
    print("Home search passed (local Chrome, mocked match data).")