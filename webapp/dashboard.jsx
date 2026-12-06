import React from 'react';
import {createRoot} from 'react-dom/client';
import './dashboard.css';

function Profile({name, profile: p, matches}) {
    return <header className="dash-panel" data-view="react-identity">
        <p className="eyebrow">Player dashboard</p>
        {p.profile_icon_url && <img width="64" height="64" src={p.profile_icon_url} alt="Player profile"/>}
        <h1>{name}</h1><p>{p.player_level == null ? 'Level unavailable' : `Level ${p.player_level}`}</p>
        <p>{p.rank_tier && <img width="28" height="28" src={`/static/rank_icons/${p.rank_tier}.png`} alt=""/>} {p.player_rank} {p.ranked_record}</p>
        <a className="button" href={matches}>View matches</a>
    </header>;
}

function ChampionGroup({heading, rows, kda}) {
    return <article className="dash-panel"><h2>{heading}</h2>
        {rows.length ? <ul>{rows.map(row => <li key={row.champ_name}>
            {row.champ_img && <img width="30" height="30" loading="lazy" alt="" src={row.champ_img}/>}
            <strong>{row.champ_name}</strong> · {row.games}G · {row.win_rate.toFixed(1)}%{kda && ` · ${row.kda ?? 'Perfect'} KDA`}
        </li>)}</ul> : <p>No cached entries</p>}</article>;
}

function Dashboard({player_name: name, profile, stats: s, last_played}) {
    const matches = '/matches?' + new URLSearchParams({player_name: name});
    return <main className="page-shell dashboard"><nav aria-label="Main navigation"><a href="/">LEMON · Find a player</a></nav>
        <Profile name={name} profile={profile} matches={matches}/>
        {profile.profile_error && <p role="status">Some profile details are unavailable right now. Cached match analysis is still shown below.</p>}
        {s.games ? <><section className="dash-panel"><h2>Cached match performance</h2>
            <p>{s.games} matches analyzed · {s.wins} wins · {s.losses} losses · {s.win_rate.toFixed(1)}% win rate</p>
            <dl>{Object.entries({'Champions played':s.champion_count,'Ally appearances':s.ally_appearances,'Enemy appearances':s.enemy_appearances,
                'KDA':s.avg_kda ?? 'Perfect','CS / min':s.cs_per_min.toFixed(1),'Average damage':s.avg_damage.toLocaleString(),
                'Average vision':s.avg_vision.toFixed(1),'Primary role':s.primary_role,'Most played':s.top_champion?.champ_name ?? '—','Last game':last_played ?? '—'
            }).map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl></section>
            <section className="dash-groups" data-view="react-champions">
                <ChampionGroup heading="Champion performance" rows={s.champions} kda/>
                <ChampionGroup heading="Ally synergy" rows={s.allies}/><ChampionGroup heading="Opponent record" rows={s.enemies}/>
            </section></> : <section className="dash-panel"><h2>Load match history first</h2><p>No matches cached for this player yet.</p><a href={matches}>Load match history</a></section>}
    </main>;
}
createRoot(document.getElementById('client')).render(<Dashboard {...JSON.parse(document.getElementById('initial-data').textContent)}/>);
