import { mkdir, writeFile } from 'node:fs/promises';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { MatchCard, historySlots } from './match-card.js';

const directory = new URL('../lemon/templates/build/', import.meta.url);
await mkdir(directory, { recursive: true });
async function build(filename, Component, slots = {}) {
    const markup = renderToStaticMarkup(createElement(Component)).replace(/__([A-Z]+)__/g, (_, key) => {
        if (!Object.hasOwn(slots, key)) throw new Error(`Unknown template slot: ${key}`);
        return slots[key];
    });
    await writeFile(new URL(filename, directory), markup + '\n');
}
await build('match_card.html', MatchCard, historySlots);
