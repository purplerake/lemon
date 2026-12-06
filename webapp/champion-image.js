// Data Dragon's display name can differ from its case-sensitive image filename.
const origin = 'https://ddragon.leagueoflegends.com';
const manifests = new Map();

export async function championReplacement(source, champion) {
    if (!champion) return null;
    let url;
    try { url = new URL(source); } catch { return null; }
    const path = /^\/cdn\/(\d+\.\d+\.\d+)\/img\/champion\/[^/]+\.png$/.exec(url.pathname);
    if (url.origin !== origin || !path) return null;
    const patch = path[1];
    let filename = 'Fiddlesticks.png';
    if (champion !== 'FiddleSticks') {
        if (!manifests.has(patch)) {
            manifests.set(patch, fetch(`${origin}/cdn/${patch}/data/en_US/champion.json`)
                .then(response => response.ok ? response.json() : null).catch(() => null));
        }
        const manifest = await manifests.get(patch);
        const key = champion.toLowerCase();
        const entry = Object.values(manifest?.data || {}).find(({id, name}) =>
            id?.toLowerCase() === key || name?.toLowerCase() === key);
        filename = entry?.image?.full;
    }
    if (!filename || !/^[A-Za-z0-9_-]+\.png$/.test(filename)) return null;
    const replacement = `/cdn/${patch}/img/champion/${filename}`;
    return replacement === url.pathname ? null : origin + replacement;
}
