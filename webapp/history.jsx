import React, {useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {championReplacement} from './champion-image.js';
import {HistorySummary} from './history-summary.jsx';

const data = JSON.parse(document.getElementById('initial-data').textContent);
const params = new URLSearchParams(location.search);
const playerUrl = (path, extras = {}) => `${path}?${new URLSearchParams({player_name: data.player_name, ...extras})}`;
const messages = {invalid_player: 'Enter a Riot ID in the format Game Name#TAG.', invalid_key: 'Riot rejected the API credentials. Cached matches are still available.', player_not_found: 'Player not found. Check the game name and tag.', rate_limited: 'Riot is receiving too many requests. Please try again in a minute.'};

function ImageSlot({src, ...props}) {
    return <Asset key={src} source={src} {...props}/>;
}
function Asset({source, label, className, champion}) {
    const [url, setUrl] = useState(source);
    async function recover() {
        const replacement = url === source && champion ? await championReplacement(source, champion) : null;
        setUrl(replacement);
    }
    return <span className={'asset ' + className} title={label}>{url
        ? <img loading="lazy" alt={label} src={url} onError={recover}/>
        : <span aria-label={`${label} unavailable`}>—</span>}</span>;
}
function Items({player}) {
    return <div className="item-build">{player.items.map((src, i) => <ImageSlot key={i} className="item-icon" src={src} label={i === 6 ? 'Trinket' : `Item ${i + 1}`}/>)}</div>;
}
function PlayerLink({player}) {
    return player.puuid ? <a href={'/players/' + encodeURIComponent(player.puuid)} title={player.riot_id}>{player.display_name}</a> : player.display_name;
}
function Loadout({p}) {
    return <div className="loadout"><ImageSlot champion={p.champ_name} src={p.champ_img} label={p.champ_name} className="champion-icon"/>
        <div className="spell-stack">{[p.summoner_1_img,p.summoner_2_img].map((src,i) => <ImageSlot key={i} src={src} label="Summoner spell" className="spell-icon"/>)}</div>
        <div className="rune-stack">{[p.keystone_img,p.tree_2_img].map((src,i) => <ImageSlot key={i} src={src} label="Rune" className="rune-icon"/>)}</div></div>;
}
function Scoreboard({team}) {
    return <><p className="team-comparison">{team.name} · {team.result_label} · Kills {team.kills ?? '—'} · Gold {team.gold ?? '—'}</p>
        <table className="scoreboard"><caption className="sr-only">{team.name}</caption><thead><tr>{['Player','KDA','Damage','Vision','CS','Items'].map(x => <th key={x}>{x}</th>)}</tr></thead>
        <tbody>{team.players.map((p,i) => <tr key={p.puuid || i}><th className="player-identity"><Loadout p={p}/><PlayerLink player={p}/> · {p.champ_name} · {p.role_label}</th>
            <td>{p.kills}/{p.deaths}/{p.assists} · {p.kda_label}</td><td>{p.damage} · {p.gold_label} gold</td><td>{p.vision} · {p.wards_placed}/{p.wards_killed} wards</td>
            <td>{p.total_minions_killed} · {p.cs_per_min}/min</td><td><Items player={p}/></td></tr>)}</tbody></table></>;
}
function Card({m, hidden}) {
    const [open, setOpen] = useState(false), p = m.main_player;
    const toggle = useRef(null);
    function onCardClick(event) {
        if (!event.target.closest('a,button') && !window.getSelection()?.toString()) setOpen(value => !value);
    }
    function collapse() {
        setOpen(false);
        toggle.current?.focus();
    }
    return <article hidden={hidden} className={'match-entry ' + m.result} data-view="react-match-card"><div className="match-card" onClick={onCardClick}>
        <div className="match-meta"><strong>{m.queue_name}</strong><strong className="match-result">{m.result_label}</strong><span>{m.duration_label}</span><time dateTime={m.played_at} title={m.played_at}>{m.played_label}</time></div>
        <div className="match-performance">{p ? <><Loadout p={p}/><strong>{p.champ_name} · {p.kills}/{p.deaths}/{p.assists}</strong><p>{p.kda_label} · CS {p.total_minions_killed} · P/Kill {p.kp == null ? '—' : `${p.kp}%`}</p><Items player={p}/></> : 'Player details unavailable'}</div>
        <div className="mini-rosters">{m.teams.map(t => <div key={t.id} className="mini-team">{t.players.map((r,i) => <div key={r.puuid || i}><PlayerLink player={r}/></div>)}</div>)}</div>
        <button ref={toggle} className="expand-match" aria-label={(open?'Collapse':'Expand')+' match details'} aria-controls={'details-'+m.match_id} aria-expanded={open} onClick={() => setOpen(!open)}>{open?'−':'+'}</button></div>
        <div id={'details-'+m.match_id} hidden={!open} className="match-details"><span className="match-id">· {m.match_id}</span>{open && <><div role="region" tabIndex={0} aria-label="Full match scoreboard" className="scoreboard-scroll">{m.teams.map(t => <Scoreboard key={t.id} team={t}/>)}</div><button className="collapse-match" onClick={collapse}>Collapse</button></>}</div></article>;
}
function Post({reset=false}) {
    return <form method="post" data-view={reset?'react-reset':'react-update'} action={reset?'/reset':playerUrl('/update')}><button className="button" type="submit">{reset?'Reset cached history':'Update'}</button></form>;
}
function History() {
    const queues = new Map([['420','Ranked Solo/Duo'],['440','Ranked Flex'],['450','ARAM'],...data.matches.map(m => [String(m.queue_id),m.queue_name])]);
    const [queue,Q] = useState(queues.has(params.get('queue'))?params.get('queue'):'all');
    const outcomes = ['all','victory','defeat', ...['remake','unknown'].filter(value => data.matches.some(m => m.result === value))];
    const [result,R] = useState(outcomes.includes(params.get('result')) ? params.get('result') : 'all');
    function filter(q,r) {
        Q(q); R(r); const url = new URL(location.href);
        for (const [key,v] of [['queue',q],['result',r]]) v === 'all' ? url.searchParams.delete(key) : url.searchParams.set(key,v);
        window.history.replaceState(null,'',url);
    }
    const visible = m => (queue==='all'||String(m.queue_id)===queue) && (result==='all'||result===m.result);
    const visibleMatches = data.matches.filter(visible);
    const error = data.error || params.get('refresh_error');
    return <main className="page-shell"><header className="page-heading"><div><a href="/">LEMON · Find a player</a><h1>{data.has_player?data.player_name:'Match history'}</h1></div>
        <form className="player-search" action="/matches"><label htmlFor="history-search">Search a summoner</label>
            <div className="search-field"><input id="history-search" required type="search" name="player_name" placeholder="Game Name#TAG" defaultValue={data.player_name}/><button>Search</button></div></form></header>
        {error ? <div role="alert" className="notice notice-error">{messages[error] || 'Could not reach Riot. Try again shortly.'}</div> : params.has('refreshed') && <div role="status" className="notice-success">Match history is up to date.</div>}
        {data.has_player && <nav className="profile-tabs" aria-label="Player profile"><a href={playerUrl('/dashboard')}>View dashboard</a><Post/></nav>}
        {data.matches.length ? <><HistorySummary matches={visibleMatches}/>
            <div className="filter-bar"><div className="queue-filters" role="group" aria-label="Filter by queue">{[['all','All games'],...queues].map(([id,name])=><button className={id===queue ? 'queue-filter active' : 'queue-filter'} aria-pressed={id===queue} key={id} onClick={()=>filter(id,result)}>{name}</button>)}</div>
            <label className="outcome-filter"><select aria-label="Filter by result" value={result} onChange={e=>filter(queue,e.target.value)}>{outcomes.map(v=><option key={v} value={v}>{{all:'All results',victory:'Victories',defeat:'Defeats',remake:'Remakes',unknown:'Unknown'}[v]}</option>)}</select></label></div>
            <div className="list-caption"><span aria-live="polite">{visibleMatches.length} of {data.matches.length} loaded matches shown</span><span>Most recent first ↓</span></div>
            <div className="match-list">{data.matches.map(m=><Card key={m.match_id} m={m} hidden={!visible(m)}/>)}</div>{!visibleMatches.length && <button onClick={()=>filter('all','all')}>No matching games · Clear filters</button>}</> : <section className="empty-state"><h2>{data.has_player?'No matches yet':'Your next insight starts here'}</h2><p>{data.has_player?'Update the history to check for recent games.':'Search for a Riot ID to explore their matches, builds, and team performance.'}</p></section>}
        {data.next_offset != null && <a id="load-more" className="button" href={playerUrl('/matches',{offset:data.next_offset,queue,result})}>{data.error?'Retry loading matches':'Load more matches'}</a>}
        {data.matches.length > 0 && data.next_offset == null && <p className="history-end">You've reached the end of this player's available match history.</p>}
        {data.has_player && <footer className="page-footer"><Post reset/></footer>}</main>;
}
createRoot(document.getElementById('client')).render(<History/>);
