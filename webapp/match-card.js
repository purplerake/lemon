import { createElement as h } from 'react';

const text = expression => `{{ ${expression} }}`;
const group = (className, ...children) => h('div', { className }, ...children);
const label = (className, value) => h('strong', { className }, value);

// Fixed build-time placeholders, not browser HTML or interpolated player data.
export const historySlots = {
    PERFORMANCE: "{% include 'history/performance.html' %}",
    ROSTERS: "{% include 'history/rosters.html' %}",
    SCOREBOARD: "{% include 'history/scoreboard.html' %}",
};

export function MatchCard() {
    const details = 'match-details-{{ card_index }}';
    const playerStat = key => text(`player.${key} if player else 0`);
    return h('article', {
        className: 'match-entry {{ match.result }}', 'data-view': 'react-match-card',
        'data-queue': text('match.queue_id'), 'data-result': text('match.result'),
        'data-has-player': text('(player is not none)|lower'),
        'data-kills': playerStat('kills'), 'data-deaths': playerStat('deaths'),
        'data-assists': playerStat('assists'), 'data-cs': playerStat('total_minions_killed'),
        'data-duration': text('match.game_duration'),
    }, group('match-card',
        group('match-meta', label('queue-name', text('match.queue_name')),
            h('time', { dateTime: text('match.played_at'), title: text('match.played_at') }, text('match.game_end_timestamp|timeago')),
            h('span', { className: 'meta-rule' }), label('match-result', text('match.result_label')),
            h('span', { className: 'match-duration' }, text('match.duration_label'))),
        '__PERFORMANCE__', '__ROSTERS__',
        h('button', { type: 'button', className: 'expand-match', 'aria-expanded': false,
            'aria-controls': details, 'aria-label': 'Expand {{ match.queue_name }} {{ match.result_label|lower }} match details' },
        h('svg', { viewBox: '0 0 24 24', 'aria-hidden': true }, h('path', { d: 'm7 10 5 5 5-5' })))),
    h('div', { className: 'match-details', id: details, hidden: true },
        group('details-heading', h('strong', null, 'Overview'), h('span', null,
            '{{ match.queue_name }} · {{ match.duration_label }} ', h('span', { className: 'match-id' }, '· {{ match.match_id }}'))),
        '__SCOREBOARD__', group('details-footer', h('button', { type: 'button', className: 'collapse-match' }, 'Collapse ⌃'))));
}
