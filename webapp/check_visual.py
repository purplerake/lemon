"""Two-app layout inspection, synthetic screenshots and optional axe checks; no real player data."""
import argparse
import json
from pathlib import Path

from .check_parity import mixed_history
from .compare import paired_pages


def inspect(output, tailwind, axe=None):
    output.mkdir(parents=True, exist_ok=True)
    findings = []
    with paired_pages(mixed_history(), tailwind=tailwind) as pages:
        for width, height in [(1440,900), (768,1024), (375,812), (320,640)]:
            for view, path, selector in [('home','/','form'), ('history','/matches?player_name=Alpha%23NA1','.match-card'),
                    ('details','/matches?player_name=Alpha%23NA1','.match-card'),
                    ('dashboard','/dashboard?player_name=Alpha%23NA1','h1'),
                    ('invalid','/matches?player_name=invalid','[role=alert]')]:
                for name, page in pages.items():
                    page.set_viewport_size(dict(width=width,height=height))
                    page.goto(path)
                    page.locator(selector).first.wait_for()
                    if name == 'Python' and view in ('home','dashboard'):
                        page.wait_for_function("getComputedStyle(document.body).backgroundColor !== 'rgba(0, 0, 0, 0)'")
                    if view == 'details':
                        page.locator('.expand-match').first.click()
                        page.locator('[aria-label="Full match scoreboard"]:visible').first.wait_for()
                    metrics = page.evaluate('''() => ({width: innerWidth, documentWidth: document.documentElement.scrollWidth,
                        headings: [...document.querySelectorAll('h1')].map(e=>e.innerText),
                        controlsOutside: [...document.querySelectorAll('input,select,button')].filter(e=> {
                            const r=e.getBoundingClientRect(); return r.width>0 && (r.left< -1 || r.right>innerWidth+1)
                            && !e.closest('.scoreboard-scroll,.queue-filters')}).map(e=>e.textContent.trim() || e.name)})''')
                    record = dict(app=name, view=view, **metrics)
                    if width in (375,1440):
                        page.screenshot(path=output/f'{name}-{view}-{width}.png',full_page=True,animations='disabled')
                    if axe and name=='React' and width in (375,1440):
                        page.add_script_tag(path=axe)
                        record['violations'] = page.evaluate('''async () => (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}})).violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target)}))''')
                    findings.append(record)
                    (output/'findings.json').write_text(json.dumps(findings,indent=2))
    failures = [r for r in findings if r['app']=='React' and (r['width'] < r['documentWidth'] or r['controlsOutside'] or r.get('violations'))]
    print(f'{len(findings)} app/view/viewport combinations; {len(failures)} React findings. Details: {output}')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--tailwind', type=Path, required=True)
    p.add_argument('--axe', type=Path)
    a=p.parse_args()
    inspect(a.output, a.tailwind, a.axe)
