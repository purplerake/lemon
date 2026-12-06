import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';

const data = JSON.parse(document.getElementById('initial-data').textContent);
const params = new URLSearchParams(location.search);
const playerUrl = (path, extras = {}) => `${path}?${new URLSearchParams({player_name: data.player_name, ...extras})}`;
const messages = {invalid_player: 'Enter a Riot ID in the format Game Name#TAG.', invalid_key: 'Riot rejected the API credentials. Cached matches are still available.', player_not_found: 'Player not found. Check the game name and tag.', rate_limited: 'Riot is receiving too many requests. Please try again in a minute.'};

function ImageSlot({src, label, className}) {
    const [failed, fail] = useState(false);
    return <span className={'asset ' + className} title={label}>{src && !failed ? <img loading="lazy" alt={label} src={src} onError={() => fail(true)}/> : '—'}</span>;
}
function Items({player}) {
    return <div className="item-build">{player.items.map((src, i) => <ImageSlot key={i} className="item-icon" src={src} label={i === 6 ? 'Trinket' : `Item ${i + 1}`}/>)}</div>;
}
function PlayerLink({player}) {
    return player.puuid ? <a href={'/players/' + encodeURIComponent(player.puuid)} title={player.riot_id}>{player.display_name}</a> : player.display_name;
}
function Loadout({p}) {
    return <div className="loadout"><ImageSlot src={p.champ_img} label={p.champ_name} className="champion-icon"/>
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
    return <article hidden={hidden} className={'match-entry ' + m.result} data-view="react-match-card"><div className="match-card">
        <div className="match-meta"><strong>{m.queue_name}</strong><strong className="match-result">{m.result_label}</strong><span>{m.duration_label}</span><time>{m.played_at}</time></div>
        <div className="match-performance">{p ? <><Loadout p={p}/><strong>{p.champ_name} · {p.kills}/{p.deaths}/{p.assists}</strong><p>{p.kda_label} · CS {p.total_minions_killed} · P/Kill {p.kp == null ? '—' : `${p.kp}%`}</p><Items player={p}/></> : 'Player details unavailable'}</div>
        <div className="mini-rosters">{m.teams.map(t => <div key={t.id} className="mini-team">{t.players.map((r,i) => <div key={r.puuid || i}><PlayerLink player={r}/></div>)}</div>)}</div>
        <button className="expand-match" aria-label={(open?'Collapse':'Expand')+' match details'} aria-controls={'details-'+m.match_id} aria-expanded={open} onClick={() => setOpen(!open)}>{open?'−':'+'}</button></div>
        <div id={'details-'+m.match_id} hidden={!open} className="match-details"><span className="match-id">· {m.match_id}</span>{open && <div role="region" aria-label="Full match scoreboard" className="scoreboard-scroll">{m.teams.map(t => <Scoreboard key={t.id} team={t}/>)}</div>}</div></article>;
}
function Post({reset=false}) {
    return <form method="post" data-view={reset?'react-reset':'react-update'} action={reset?'/reset':playerUrl('/update')}><button className="button" type="submit">{reset?'Reset cached history':'Update'}</button></form>;
}
function History() {
    const queues = new Map([['420','Ranked Solo/Duo'],['440','Ranked Flex'],['450','ARAM'],...data.matches.map(m => [String(m.queue_id),m.queue_name])]);
    const [queue,Q] = useState(queues.has(params.get('queue'))?params.get('queue'):'all');
    const [result,R] = useState(params.get('result') || 'all');
    function filter(q,r) {
        Q(q); R(r); const url = new URL(location.href);
        for (const [key,v] of [['queue',q],['result',r]]) v === 'all' ? url.searchParams.delete(key) : url.searchParams.set(key,v);
        window.history.replaceState(null,'',url);
    }
    const visible = m => (queue==='all'||String(m.queue_id)===queue) && (result==='all'||result===m.result);
    const rows = data.matches.filter(m => visible(m) && m.main_player), wins=rows.filter(m=>m.result==='victory').length, losses=rows.filter(m=>m.result==='defeat').length;
    const total = key => rows.reduce((sum,m)=>sum+m.main_player[key],0), duration=rows.reduce((s,m)=>s+m.game_duration,0);
    const error = data.error || params.get('refresh_error');
    return <main className="page-shell"><header className="page-heading"><div><a href="/">LEMON · Find a player</a><h1>{data.has_player?data.player_name:'Match history'}</h1></div>
        <form className="player-search" action="/matches"><label>Search a summoner <input required type="search" name="player_name" defaultValue={data.player_name}/></label><button>Search</button></form></header>
        {error ? <div role="alert" className="notice notice-error">{messages[error] || 'Could not reach Riot. Try again shortly.'}</div> : params.has('refreshed') && <div role="status" className="notice-success">Match history is up to date.</div>}
        {data.has_player && <nav className="profile-tabs" aria-label="Player profile"><a href={playerUrl('/dashboard')}>View dashboard</a><Post/></nav>}
        {data.matches.length ? <><section className="history-overview"><strong><span data-stat="games">{rows.length}</span> games · <span data-stat="wins">{wins}</span>W / <span data-stat="losses">{losses}</span>L</strong>
            <span>{wins+losses?Math.round(100*wins/(wins+losses)):0}% wins · KDA {rows.length ? (total('deaths') ? ((total('kills')+total('assists'))/total('deaths')).toFixed(2) : 'Perfect') : '—'} · CS/min {duration?(60*total('total_minions_killed')/duration).toFixed(1):'—'}</span></section>
            <div className="filter-bar">{[['all','All games'],...queues].map(([id,name])=><button className="queue-filter" aria-pressed={id===queue} key={id} onClick={()=>filter(id,result)}>{name}</button>)}
            <select aria-label="Filter by result" value={result} onChange={e=>filter(queue,e.target.value)}>{['all','victory','defeat','remake','unknown'].map(v=><option key={v}>{v}</option>)}</select></div>
            {data.matches.map(m=><Card key={m.match_id} m={m} hidden={!visible(m)}/>)}{!data.matches.some(visible) && <button onClick={()=>filter('all','all')}>No matching games · Clear filters</button>}</> : <h2>{data.has_player?'No matches yet':'Your next insight starts here'}</h2>}
        {data.next_offset != null && <a id="load-more" className="button" href={playerUrl('/matches',{offset:data.next_offset,queue,result})}>{data.error?'Retry loading matches':'Load more matches'}</a>}
        {data.has_player && <footer className="page-footer"><Post reset/></footer>}</main>;
}
createRoot(document.getElementById('client')).render(<History/>);
