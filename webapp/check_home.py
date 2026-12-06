"""Run after building: uv run --with playwright python -m webapp.check_home"""
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from pathlib import Path
from . import server
from .browser_fixture import fixture


def check():
    with TemporaryDirectory() as no_assets, patch.object(server, 'BUNDLES', Path(no_assets)):
        html = server.app.test_client().get('/').get_data(as_text=True)
        assert 'home-player-search' in html and 'id="lemon-home"' not in html

    with fixture() as (page, fetch):
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        root = page.locator('#lemon-home')
        for code, expected in [('invalid_player', 'Enter both'), ('player_not_found', 'not find'),
                               ('invalid_key', 'rejected'), ('rate_limited', 'rate-limiting'),
                               ('unknown', 'could not be loaded')]:
            page.goto('/?search_error=' + code)
            assert expected in root.get_by_role('alert').inner_text()
        page.set_viewport_size({'width': 375, 'height': 812})
        page.goto('/')
        assert 'Know the game' in root.get_by_role('heading', level=1).inner_text()
        assert root.get_by_role('listitem').count() == 3
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        field = root.get_by_role('searchbox', name='Riot ID', exact=True)
        submit = root.get_by_role('button', name='Search player')
        submit.click()
        assert field.evaluate('el => el.validity.valueMissing') and urlsplit(page.url).path == '/'
        field.fill('Game Name#TAG')
        with page.expect_navigation() as nav:
            submit.click()
        assert nav.value.status == 200
        url = urlsplit(page.url)
        assert url.path == '/matches' and not url.fragment
        assert parse_qs(url.query) == {'player_name': ['Game Name#TAG']}
        assert fetch.call_args.args == ('Game Name#TAG',)
        assert not errors, errors


if __name__ == '__main__':
    check()
    print('React home mount, errors, mobile search and no-build fallback passed.')
