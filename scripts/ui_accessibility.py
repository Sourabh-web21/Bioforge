"""Automated WCAG checks and keyboard/guide tests; not a compliance certification."""
import argparse,json,pathlib,tempfile
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'results/ui_guided'
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:8765',help='Workbench base URL')
    parser.add_argument('--diagnostics',action='store_true',help='Keep overlay screenshots in the output directory')
    parser.add_argument('--output-dir',type=pathlib.Path,default=OUT)
    args=parser.parse_args()
    dest=args.output_dir.resolve();dest.mkdir(parents=True,exist_ok=True)
    reports={};checks={};errors=[]
    with tempfile.TemporaryDirectory(prefix='bioforge-accessibility-') as temporary, sync_playwright() as p:
        screenshots=dest/'diagnostics' if args.diagnostics else pathlib.Path(temporary)
        screenshots.mkdir(exist_ok=True)
        browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1440,'height':1080})
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(args.url.rstrip('/')+'/',wait_until='networkidle');page.wait_for_function('() => window.bioforgeReady===true',timeout=120000)
        page.add_script_tag(content=(ROOT/'tests/assets/axe.min.js').read_text(encoding='utf-8'))
        for name in ['home','lab','team']:
            page.locator(f'a[data-page={name}]').click();page.wait_for_timeout(150)
            report=page.evaluate("async () => await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}})")
            reports[name]={'violations':report['violations'],'incomplete':report['incomplete'],'passes':len(report['passes'])}
        # The Lab's steps are their own check: every one reachable by keyboard.
        page.locator('a[data-page=lab]').click()
        for step in range(2,5):
            page.locator('#wizard-next').wait_for(state='visible')
            page.locator('#wizard-next').focus();page.keyboard.press('Enter');page.wait_for_timeout(200)
            assert page.locator(f'.wizard-step[data-step="{step}"]').is_visible(),f'step {step} not reachable'
        checks['keyboard_walks_every_lab_step']=True
        page.get_by_role('button',name='New to this? Take a quick tour').click();assert page.locator('#help-dialog').evaluate('(e)=>e.open')
        page.wait_for_timeout(100)
        report=page.evaluate("async () => await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}})")
        reports['quick_start_overlay']={'violations':report['violations'],'incomplete':report['incomplete'],'passes':len(report['passes'])}
        for _ in range(16):
            page.keyboard.press('Tab');assert page.evaluate('() => document.querySelector("#help-dialog").contains(document.activeElement)'), 'Modal focus escaped'
        checks['modal_keyboard_focus_contained']=True
        page.get_by_role('button',name='Units',exact=True).click();assert 'gDW' in page.locator('#help-content').inner_text()
        page.get_by_role('button',name='3D map',exact=True).click();assert 'Spheres' in page.locator('#help-content').inner_text()
        page.get_by_role('button',name='Image credits',exact=True).click();page.wait_for_selector('.media-credits-grid img')
        assert page.locator('.media-credits-grid img').count()==3
        assert page.locator('.media-credits-grid').evaluate('(e)=>[...e.querySelectorAll("img")].every(i=>i.complete&&i.naturalWidth>0)')
        page.screenshot(path=str(screenshots/'image-credits-overlay.png'),full_page=True)
        checks['licensed_image_credits_and_loaded_images']=True
        page.keyboard.press('Escape');assert not page.locator('#help-dialog').evaluate('(e)=>e.open')
        assert page.get_by_role('button',name='New to this? Take a quick tour').evaluate('(e)=>e===document.activeElement')
        checks['escape_closes_and_returns_focus']=True
        page.locator('#reaction-inspector').select_option(index=1);assert page.locator('#node-inspector').is_visible();checks['keyboard_equivalent_reaction_inspection']=True
        page.locator('#close-inspector').click()
        page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Units?').click()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert page.locator('#help-dialog').bounding_box()['width']<=390
        page.screenshot(path=str(screenshots/'field-guide-mobile.png'),full_page=True)
        checks['mobile_guide_fits']=True
        page.keyboard.press('Escape')
        page.set_viewport_size({'width':720,'height':540});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');checks['narrow_reflow']=True
        browser.close()
    report={'axe_version':json.loads((ROOT/'tests/assets/manifest.json').read_text())[0]['version'],'pages':reports,'interaction_checks':checks,'page_errors':errors,'scope':'Automated WCAG-tagged checks and keyboard smoke tests; incomplete findings need human review. Not full accessibility certification.'}
    (dest/'accessibility_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    summary={page:[{'rule':r['id'],'impact':r['impact'],'nodes':len(r['nodes']),'examples':[n['target'] for n in r['nodes'][:6]]} for r in data['violations']] for page,data in reports.items()}
    print(json.dumps({'violations':summary,'interaction_checks':checks,'errors':errors},indent=2))
    if errors:raise AssertionError(errors)
    if any(data['violations'] for data in reports.values()):raise AssertionError('Automated accessibility violations remain; see saved report')
if __name__=='__main__':main()
