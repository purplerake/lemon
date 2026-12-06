"""Optional differential browser check: run from the repo root, not from the standalone app."""
from .compare import paired_pages
from .lemon_web.fixtures import sample_data


def mixed_history():
    first, second = sample_data(), sample_data()
    second['matches'][0].update(match_id='NA1_2', queue_id=450, game_creation=2000,
                                 game_duration=0, game_end_timestamp=2000)
    for row in second['player_matches']:
        row.update(match_id='NA1_2', win=1 - row['win'], kills=0, deaths=0, assists=2,
                   total_minions_killed=120)
    return [first, second]


def snapshot(page):
    return page.locator('.history-overview [data-stat]').evaluate_all('''nodes =>
        Object.fromEntries(nodes.map(n => [n.dataset.stat, n.textContent.trim()]))''')


def check():
    with paired_pages(mixed_history()) as pages:
        for suffix in ['', '&queue=450', '&result=victory', '&queue=440', '&result=bogus']:
            values = {}
            for name, page in pages.items():
                page.goto('/matches?player_name=Alpha%23NA1' + suffix)
                page.locator('.history-overview').wait_for()
                values[name] = (page.locator('.match-entry:visible').count(), snapshot(page))
            assert values['Python'] == values['React'], (suffix, values)
        for page in pages.values():
            page.goto('/matches?player_name=Alpha%23NA1')
            card = page.locator('.match-entry').first
            toggle = card.locator('.expand-match')
            card.locator('.match-result').click()
            assert toggle.get_attribute('aria-expanded') == 'true'
            card.locator('.collapse-match').click()
            assert toggle.get_attribute('aria-expanded') == 'false'
            assert toggle.evaluate('el => el === document.activeElement')
            card.locator('.mini-rosters a', has_text='Beta').first.click()
            assert page.locator('h1').inner_text() == 'Beta#NA1'
        print('Both apps agree on nine statistics, visible counts, card toggling, focus and player navigation.')


if __name__ == '__main__':
    check()
