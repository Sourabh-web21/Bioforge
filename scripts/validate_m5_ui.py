"""Exercise the M5 evidence, claim-support and route tools in the browser."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def validate(base, output):
    output = Path(output)
    if output.exists():
        raise FileExistsError('Use a new browser validation directory')
    output.mkdir(parents=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(base, wait_until='networkidle')
        page.wait_for_function('()=>window.bioforgeReady===true', timeout=60000)
        page.keyboard.press('Escape')
        page.evaluate("()=>{location.hash='lab'}")
        panel = page.locator('#production-workflow')
        panel.scroll_into_view_if_needed()
        last_id = None

        def wait_record():
            nonlocal last_id
            if last_id is None:
                page.wait_for_function("()=>Boolean(document.querySelector('#production-output').dataset.runId)", timeout=60000)
            else:
                page.wait_for_function('(id)=>document.querySelector("#production-output").dataset.runId!==id', arg=last_id, timeout=60000)
            last_id = page.locator('#production-output').get_attribute('data-run-id')
            return page.request.get(base + '/api/download/' + last_id).json()

        page.locator('#evidence-search').click()
        retrieval = wait_record()
        assert retrieval['result']['results'][0]['id'] == 'rxn:BF_HMGR'
        page.locator('#evidence-query').fill('zebrafish embryogenesis')
        page.locator('#evidence-search').click()
        empty = wait_record()
        assert empty['result']['results'] == []
        support = {}
        for example, expected in [('cofactor', 'supported'), ('wrong_cofactor', 'contradicted'), ('capacity', 'insufficient_evidence')]:
            page.locator('#claim-example').select_option(example)
            page.locator('#claim-check').click()
            support[example] = wait_record()['result']['label']
            assert support[example] == expected
        page.locator('#route-compare').click()
        routes = wait_record()
        assert len(routes['result']['route_conditions']) == 5
        assert next(row for row in routes['result']['route_conditions'] if row['name'] == 'both_entries_off')['status'] == 'infeasible'
        # Exercise saved-run detail rendering, not only API history presence.
        page.evaluate("()=>document.querySelector('#page-notebook').closest('details').open=true")
        page.locator('#refresh-history').click()
        page.locator('#history-list button').filter(has_text='compare routes').first.click()
        page.wait_for_selector('#history-detail a[href="/api/download/' + last_id + '"]')
        panel.screenshot(path=str(output / 'm5-desktop.png'))
        page.add_script_tag(path='tests/assets/axe.min.js')
        audit = "async()=>{const r=await axe.run(document.querySelector('#production-workflow'));return r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}))}"
        desktop = page.evaluate(audit)
        page.set_viewport_size({'width': 390, 'height': 844})
        panel.screenshot(path=str(output / 'm5-mobile.png'))
        mobile = page.evaluate(audit)
        overflow = page.evaluate('()=>document.documentElement.scrollWidth>window.innerWidth')
        report = {'retrieved_first': retrieval['result']['results'][0]['id'], 'unknown_query_returns_empty': True,
                  'claim_cases': support, 'route_conditions': 5, 'negative_feasibility_preserved': True,
                  'notebook_detail_and_download_verified': True, 'desktop_accessibility_violations': desktop,
                  'mobile_accessibility_violations': mobile, 'mobile_horizontal_overflow': overflow, 'page_errors': errors,
                  'scope': 'Executed supported M5 browser tools, saved details/export and scoped automated accessibility; not independent researcher usability.'}
        (output / 'browser_validation.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        browser.close()
    if errors or desktop or mobile or overflow:
        raise ValueError('Browser checks found issues; inspect retained report')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='http://127.0.0.1:8880')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(validate(args.base, args.output), indent=2))
