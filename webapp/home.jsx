import React from 'react';
import { createRoot } from 'react-dom/client';
import './home.css';

const messages = new Map([
    ['invalid_player', 'Enter both a game name and tag, for example Game Name#TAG.'],
    ['player_not_found', 'Riot could not find that player. Check the game name and tag.'],
    ['invalid_key', 'Riot rejected the configured API key.'],
    ['rate_limited', 'Riot is rate-limiting requests. Try again in a minute.'],
]);

function Search({ action }) {
    return <form method="get" action={action}>
        <label htmlFor="riot-id">Riot ID</label>
        <div className="search-row">
            <input id="riot-id" name="player_name" type="search" required autoComplete="off"
                placeholder="Game Name#TAG" aria-describedby="riot-id-example" />
            <button type="submit">Search player</button>
        </div>
        <small id="riot-id-example">Example format: Game Name#TAG</small>
    </form>;
}

function Home({ homeUrl, matchesUrl, error }) {
    return <>
        <header><a href={homeUrl}>LEMON</a><small>League match analysis</small></header>
        <main>
            <p className="eyebrow">Player search</p>
            <h1>Know the game<br /><span>behind the player.</span></h1>
            <p className="intro">Search a Riot ID to load match history, builds, team context, and a player-specific dashboard.</p>
            <Search action={matchesUrl} />
            {error && <p role="alert">{messages.get(error) ?? 'Player data could not be loaded. Try again shortly.'}</p>}
            <ol>{['Match history', 'Game-by-game detail', 'Player dashboard'].map((feature, i) =>
                <li key={feature}><small>0{i + 1}</small>{feature}</li>)}</ol>
        </main>
    </>;
}

const root = document.getElementById('lemon-home');
createRoot(root).render(<Home homeUrl={root.dataset.homeUrl} matchesUrl={root.dataset.matchesUrl}
    error={new URLSearchParams(window.location.search).get('search_error')} />);
