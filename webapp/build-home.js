import { mkdir, writeFile } from 'node:fs/promises';
import { createElement as h } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

function HomeSearch({ action }) {
    return h('form', { action, method: 'get', className: 'mt-10 max-w-2xl' },
        h('label', { htmlFor: 'home-player-search', className: 'mb-3 block font-mono text-[11px] uppercase tracking-[.16em] text-white/55' }, 'Riot ID'),
        h('div', { className: 'flex flex-col gap-3 sm:flex-row' },
            h('input', { id: 'home-player-search', name: 'player_name', type: 'search', required: true, autoComplete: 'off', placeholder: 'Game Name#TAG', className: 'min-w-0 flex-1 rounded-2xl border border-white/15 bg-black/35 px-5 py-4 font-mono text-sm text-white placeholder:text-white/30 focus:border-blue-300 focus:ring-blue-300' }),
            h('button', { type: 'submit', className: 'rounded-2xl bg-white px-7 py-4 font-mono text-xs font-bold uppercase tracking-[.14em] text-black transition hover:bg-blue-100' }, 'Search player')),
        h('p', { className: 'mt-3 font-mono text-[11px] text-white/35' }, 'Example format: Game Name#TAG'));
}

const directory = new URL('../lemon/templates/build/', import.meta.url);
await mkdir(directory, { recursive: true });
// Only this fixed template expression crosses the build/Flask boundary; no player input.
const markup = renderToStaticMarkup(h(HomeSearch, { action: '{{ matches_url }}' }));
await writeFile(new URL('home_search.html', directory), markup + '\n');