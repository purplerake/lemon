import { createElement as h } from 'react';

const box = (className, ...children) => h('div', { className }, ...children);
const span = (className, text) => h('span', { className }, text);
const pill = 'rounded-full border border-white/15 px-3 py-1.5';
export function Identity() {
    return h('div', { className: 'min-w-0', 'data-view': 'react-identity' },
        h('p', { className: 'font-mono text-[10px] uppercase tracking-[.18em] text-blue-300' }, 'Player dashboard'),
        h('h1', { className: 'mt-1 truncate font-headline text-3xl font-bold tracking-tight text-white sm:text-4xl' }, '{{ player_display_name }}'),
        box('mt-3 flex flex-wrap gap-2 font-mono text-[10px] uppercase tracking-wide',
            span('rounded-full bg-white px-3 py-1.5 text-black', 'Level {% if player_level is not none %}{{ player_level }}{% else %}unavailable{% endif %}'),
            h('span', { className: `inline-flex items-center gap-1 ${pill} text-zinc-300` }, '{% if rank_tier %}',
                h('img', { src: '__RANKICON__', alt: '', loading: 'lazy', className: 'h-6 w-6 object-contain' }), '{% endif %}{{ player_rank }}'),
            '{% if ranked_record %}', span(`${pill} text-zinc-400`, '{{ ranked_record }}'), '{% endif %}'));
}

function ChampionGroup({ title, description, group }) {
    const withKda = group === 'champions';
    return h('article', { className: 'overflow-hidden rounded-2xl border border-white/10 bg-[#191b1f]' },
        box('border-b border-white/10 p-5', h('h2', { className: 'font-headline text-lg font-bold text-white' }, title),
            h('p', { className: 'mt-1 text-xs text-zinc-500' }, description)),
        box('divide-y divide-white/5', `{% for row in dashboard_stats.${group} %}`,
            box(`grid ${withKda ? 'grid-cols-[minmax(0,1fr)_auto_auto_auto]' : 'grid-cols-[minmax(0,1fr)_auto_auto]'} items-center gap-3 p-4 text-sm`,
                box('flex min-w-0 items-center gap-2', '{% if row.champ_img %}',
                    h('img', { src: '{{ row.champ_img }}', alt: '', loading: 'lazy', className: 'h-8 w-8 rounded-lg' }), '{% endif %}',
                    span('truncate font-medium text-white', '{{ row.champ_name }}')),
                span('text-zinc-400', '{{ row.games }}G'), span('text-emerald-300', '__WINRATE__%'),
                withKda && span('text-zinc-300', '__KDA__')), '{% endfor %}'));
}

export function ChampionGroups() {
    return h('section', { className: 'mt-8 grid gap-6 xl:grid-cols-3', 'data-view': 'react-champions' },
        h(ChampionGroup, { group: 'champions', title: 'Champion performance', description: 'Your results by champion' }),
        h(ChampionGroup, { group: 'allies', title: 'Ally synergy', description: 'Your win rate with allied champions' }),
        h(ChampionGroup, { group: 'enemies', title: 'Opponent record', description: 'Your win rate against enemy champions' }));
}
