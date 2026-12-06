"""Run after building: uv run --with playwright python -m lemon_web.check_history"""
from unittest.mock import patch

from .domain import players as app, match_stats
from .fixtures import full_match
from .browser_fixture import fixture, game


def check():
    with fixture() as (page, _), patch.object(app, 'PAGE_SIZE', 1):
        page.goto('/matches')
        page.get_by_text('Your next insight starts here').wait_for()
        assert not page.locator('script[src$="match_history.js"]').count()
        page.goto('/matches?player_name=invalid')
        assert 'format Game Name#TAG' in page.get_by_role('alert').inner_text()
        for number, queue in [(1, 420), (2, 450)]:
            match_stats.save_to_db(game(number, queue), 'Alpha#NA1')
        url = '/matches?player_name=Alpha%23NA1'
        page.goto(url)
        cards = page.locator('[data-view="react-match-card"]')
        cards.first.wait_for()
        assert cards.count() == 1 and 'NA1_2' in cards.first.text_content()
        page.locator('#load-more').click()
        cards.nth(1).wait_for()
        assert cards.locator('.match-id').all_text_contents() == ['· NA1_2', '· NA1_1']
        assert page.locator('[data-stat="games"]').first.inner_text() == '2'
        page.get_by_role('button', name='Ranked Solo/Duo', exact=True).click()
        assert cards.nth(1).is_visible() and not cards.first.is_visible()
        assert page.locator('[data-stat="wins"]').first.inner_text() == '1'
        card = cards.nth(1)
        card.locator('.expand-match').click()
        assert card.get_by_role('region', name='Full match scoreboard').is_visible()
        assert all('—' in t for t in card.locator('.team-comparison').all_inner_texts())
        card.locator('.player-identity a', has_text='Beta').click()
        assert page.locator('h1').inner_text() == 'Beta#NA1'
        remake = full_match(remake=True)
        unknown = full_match(match_id='NA1_456', win=None)
        unknown['main_player']['win'] = None
        with patch.object(app, '_load_match_history', return_value=([remake, unknown], None)):
            page.goto(url + '&offset=1')
            cards.nth(1).wait_for()
            assert [x.lower() for x in cards.locator('.match-result').all_inner_texts()] == ['remake', 'unknown']
            assert page.locator('[data-stat="losses"]').first.inner_text() == '0'


if __name__ == '__main__':
    check()
    print('Built history passed (local Chrome, synthetic matches).')
