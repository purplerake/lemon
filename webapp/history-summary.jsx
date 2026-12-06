import React from 'react';

// Derive statistics from the visible matches, not from a second piece of UI state.
function summarize(matches) {
    let games = 0, wins = 0, losses = 0, kills = 0, deaths = 0, assists = 0, cs = 0, seconds = 0;
    for (const {main_player: player, result, game_duration: duration} of matches) {
        if (!player) continue;
        games++;
        if (result === 'victory') wins++;
        if (result === 'defeat') losses++;
        kills += player.kills;
        deaths += player.deaths;
        assists += player.assists;
        if (duration > 0 && Number.isFinite(player.total_minions_killed)) {
            cs += player.total_minions_killed;
            seconds += duration;
        }
    }
    const average = n => games ? (n / games).toFixed(1) : '—';
    const rate = wins + losses ? 100 * wins / (wins + losses) : 0;
    return {games, wins, losses, rate, winRate: games ? `${rate.toFixed(0)}%` : '—',
        kills: average(kills), deaths: average(deaths), assists: average(assists),
        ratio: !games ? '—' : deaths ? `${((kills + assists) / deaths).toFixed(2)}:1 KDA` : 'Perfect KDA',
        farming: !games ? '—' : seconds ? (cs * 60 / seconds).toFixed(1) : '0.0'};
}

export function HistorySummary({matches}) {
    const s = summarize(matches);
    return <section className="history-overview" aria-label="Recent performance">
        <div className="winrate-ring" style={{'--win-rate': `${s.rate}%`}}><div>
            <strong data-stat="win-rate">{s.winRate}</strong><span>Win rate</span>
        </div></div>
        <div className="overview-record"><span className="overline">Recent performance</span><strong>
            <span data-stat="games">{s.games}</span> games / <span data-stat="wins">{s.wins}</span>W · <span data-stat="losses">{s.losses}</span>L
        </strong></div>
        <div className="overview-metric"><span className="overline">Average KDA</span><strong>
            <span data-stat="avg-kills">{s.kills}</span> / <span data-stat="avg-deaths">{s.deaths}</span> / <span data-stat="avg-assists">{s.assists}</span>
        </strong><span data-stat="kda-ratio">{s.ratio}</span></div>
        <div className="overview-metric cs-overview"><span className="overline">Farming</span><strong>
            <span data-stat="cs-per-min">{s.farming}</span> <small>CS / min</small>
        </strong></div>
    </section>;
}
