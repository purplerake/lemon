"""Differential, offline search-to-reset journeys. Uses only the two synthetic caches."""
import argparse
from contextlib import ExitStack, closing
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from .check_parity import mixed_history, snapshot
from .compare import paired_pages, legacy, players, database, web_db


def check(engine, tailwind):
    with paired_pages(mixed_history(), engine=engine, tailwind=tailwind) as pages, ExitStack() as stack:
        snapshots = {}
        for label, service, db in [('Python', legacy, database), ('React', players, web_db)]:
            page = pages[label]
            page.set_default_timeout(7000)
            stack.enter_context(patch.object(service, 'PAGE_SIZE', 1))
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto('/')
            field = page.get_by_role('searchbox')
            field.press('Enter')
            assert field.evaluate('e => e.validity.valueMissing')
            field.fill('Alpha#NA1')
            field.press('Enter')
            cards = page.locator('.match-entry')
            cards.first.wait_for()
            assert parse_qs(urlsplit(page.url).query)['player_name'] == ['Alpha#NA1']
            page.get_by_role('button', name='ARAM', exact=True).click()
            page.locator('#load-more').click()
            cards.nth(1).wait_for(state='attached')
            assert page.locator('.match-entry:visible').count() == 1 and 'queue=450' in page.url
            page.get_by_role('button', name='All games', exact=True).click()
            page.get_by_role('combobox').select_option('defeat')
            assert snapshot(page)['losses'] == '1'
            page.get_by_role('link', name='View dashboard').click()
            assert page.locator('h1').inner_text() == 'Alpha#NA1'
            assert 'Unranked' in page.locator('main').text_content()
            page.go_back()
            assert page.get_by_role('combobox').input_value() == 'defeat'
            # With both games cached, refresh errors persist through the redirect.
            # A full history page exercises the pagination retry (rather than Load more).
            stack.enter_context(patch.object(service, 'PAGE_SIZE', 20))
            update = page.locator('form[action^="/update"] button')
            with patch.object(service, 'fetch_recent_games', side_effect=RuntimeError('429')):
                update.click()
                assert 'too many requests' in page.get_by_role('alert').inner_text()
                assert cards.count() > 0
            page.get_by_role('link', name='Retry loading matches').click()
            cards.first.wait_for()
            assert page.get_by_role('alert').count() == 0
            page.goto('/players/player-two')
            assert page.locator('h1').inner_text() == 'Beta#NA1'
            assert page.goto('/players/nonexistent-player').status == 404
            page.goto('/dashboard?player_name=invalid')
            assert urlsplit(page.url).path == '/' and 'invalid_player' in page.url
            # Reset via the visible form only after checking both caches are distinct.
            page.goto('/matches?player_name=Alpha%23NA1')
            cards.first.wait_for()
            snapshots[label] = snapshot(page)
            page.locator('form[action="/reset"] button').click()
            page.get_by_role('searchbox').wait_for()
            assert urlsplit(page.url).path == '/'
            with closing(db.connect()) as conn:
                assert all(conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]==0 for t in ('matches','players','player_matches','rank_cache'))
            if label == 'Python':
                with closing(web_db.connect()) as conn:
                    assert conn.execute('SELECT COUNT(*) FROM matches').fetchone()[0] == 2
            assert not errors, errors
        assert snapshots['Python'] == snapshots['React']
    print(f'{engine}: both apps passed search, filtered pagination, dashboard/back, rate limit/retry, player navigation and isolated reset.')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine', choices=['chrome','firefox','webkit'], default='chrome')
    p.add_argument('--tailwind', type=Path, required=True)
    args=p.parse_args()
    check(args.engine, args.tailwind)
