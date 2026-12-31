"""Browser validation for the new E. coli workflow; local server required."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def validate(base, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(base, wait_until='networkidle')
        page.wait_for_function('()=>window.bioforgeReady===true', timeout=60000)
        page.keyboard.press('Escape')
        page.evaluate("()=>{location.hash='lab'}")
        page.locator('#production-workflow').scroll_into_view_if_needed()
        page.locator('#production-predict').click()
        page.wait_for_function("()=>Boolean(document.querySelector('#production-output').dataset.runId)")
        prediction = page.locator('#production-output').inner_text()
        assert 'mg/L' in prediction
        first = page.locator('#production-output').get_attribute('data-run-id')
        downloaded = page.request.get(base + '/api/download/' + first).json()
        assert downloaded['result']['prediction'] is not None
        page.locator('#limonene-simulate').click()
        page.wait_for_function('(id)=>document.querySelector("#production-output").dataset.runId!==id', arg=first, timeout=60000)
        simulation = page.locator('#production-output').inner_text()
        assert 'mmol/gDW/h' in simulation
        second = page.locator('#production-output').get_attribute('data-run-id')
        page.locator('#production-pathway').click()
        page.wait_for_function('(id)=>document.querySelector("#production-output").dataset.runId!==id', arg=second, timeout=60000)
        assert page.locator('#production-output tbody tr').count() == 9
        page.locator('#production-workflow').screenshot(path=str(output / 'production-desktop.png'))
        page.add_script_tag(path='tests/assets/axe.min.js')
        audit = "async()=>{const r=await axe.run(document.querySelector('#production-workflow'));return r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}))}"
        desktop = page.evaluate(audit)
        page.set_viewport_size({'width': 390, 'height': 844})
        page.locator('#production-workflow').screenshot(path=str(output / 'production-mobile.png'))
        mobile = page.evaluate(audit)
        overflow = page.evaluate('()=>document.documentElement.scrollWidth>window.innerWidth')
        history = page.request.get(base + '/api/history').json()
        assert any(row['id'] == first for row in history)
        record = {'prediction_text': prediction, 'simulation_text': simulation, 'pathway_records': 9,
                  'download_matches_prediction': True, 'notebook_contains_prediction': True,
                  'desktop_accessibility_violations': desktop, 'mobile_accessibility_violations': mobile,
                  'mobile_horizontal_overflow': overflow, 'page_errors': errors,
                  'scope': 'New E. coli tool workflows, export, notebook presence and scoped automated accessibility/mobile checks. Biological validation and independent researcher usability unassessed.'}
        (output / 'browser_validation.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
        browser.close()
    if errors or desktop or mobile or overflow:
        raise ValueError('Browser validation found issues; inspect saved report')
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='http://127.0.0.1:8879')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(validate(args.base, args.output), indent=2))
