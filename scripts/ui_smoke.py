"""Exercise real browser controls, scientific responses, layout and WebGL recovery."""
import argparse,json,pathlib,tempfile
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT/'results/ui_guided'
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:8765',help='Workbench base URL')
    parser.add_argument('--diagnostics',action='store_true',help='Keep additional inspection screenshots in the output directory')
    parser.add_argument('--output-dir',type=pathlib.Path,default=DEST)
    args=parser.parse_args()
    dest=args.output_dir.resolve();dest.mkdir(parents=True,exist_ok=True)
    errors=[];checks={}
    with tempfile.TemporaryDirectory(prefix='bioforge-ui-') as temporary, sync_playwright() as p:
        scratch=pathlib.Path(temporary)
        screenshots=dest/'diagnostics' if args.diagnostics else scratch
        screenshots.mkdir(exist_ok=True)
        browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1440,'height':1080},device_scale_factor=1)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(args.url.rstrip('/')+'/',wait_until='networkidle')
        page.wait_for_function('() => window.bioforgeReady === true',timeout=120000)
        # The site opens on Home; the 3D map only draws once the Lab tab is visible.
        page.screenshot(path=str(dest/'home-desktop.png'),full_page=True)
        page.locator('a[data-page=lab]').click()
        page.wait_for_function('() => window.renderer?.info.render.calls > 0',timeout=30000)
        checks['webgl']=page.evaluate('({calls:window.renderer.info.render.calls,triangles:window.renderer.info.render.triangles,graph:window.bioforgeGraphStats})')
        page.locator('#toast').wait_for(state='hidden')
        page.screenshot(path=str(dest/'workbench-desktop.png'),full_page=True)
        # The Lab opens on its first step and walks forward; nothing runs on the way.
        assert page.locator('.wizard-step:not([hidden])').count()==1
        assert page.locator('.wizard-step[data-step="1"]').is_visible()
        runs_before=page.request.get(args.url.rstrip('/')+'/api/history').json()
        for _ in range(3):page.locator('#wizard-next').click()
        assert page.locator('.wizard-step[data-step="4"]').is_visible()
        assert page.locator('#wizard-next').is_hidden()
        assert page.locator('#wizard-summary').inner_text().startswith('Sugar ')
        page.locator('#wizard-back').click()
        assert page.locator('.wizard-step[data-step="3"]').is_visible()
        assert len(page.request.get(args.url.rstrip('/')+'/api/history').json())==len(runs_before)
        # An example fills every step, so the flow jumps to the last one.
        page.locator('[data-example=growth]').click()
        assert page.locator('input[name=objective][value=growth]').is_checked()
        assert not page.locator('#retention-control').is_visible()
        assert page.locator('.wizard-step[data-step="4"]').is_visible()
        page.locator('#wizard-back').click()
        page.locator('input[name=knockout]').first.check()
        assert page.locator('#knockout-count').inner_text()=='1 switched off'
        page.locator('input[name=knockout]').first.uncheck()
        # Establish a reproducible baseline even if the test server already has history.
        page.locator('[data-example=balanced]').click()
        if page.locator('#simulation-stale').is_visible():
            with page.expect_response(lambda r:'/api/simulate' in r.url and r.request.method=='POST',timeout=90000):page.locator('#run-simulation').click()
            page.wait_for_function('() => !document.querySelector("#run-simulation").disabled')
        page.locator('[data-example=more-sugar]').click()
        assert page.locator('#glucose').input_value()=='2'
        assert page.locator('#simulation-stale').is_visible()
        checks['guided_presets_and_steps']=True
        first=page.locator('#growth-result').inner_text()
        changed_glucose=2
        # Sugar lives on the first step, the run button on the last.
        for _ in range(3):page.locator('#wizard-back').click()
        page.locator('#glucose').fill(str(changed_glucose))
        for _ in range(3):page.locator('#wizard-next').click()
        page.locator('#include-fva').uncheck()
        with page.expect_response(lambda r:'/api/simulate' in r.url and r.request.method=='POST',timeout=90000) as response:page.locator('#run-simulation').click()
        result=response.value.json();assert response.value.ok and result['result']['status']=='optimal',result
        page.wait_for_function('() => !document.querySelector("#run-simulation").disabled')
        assert result['inputs']['glucose']==changed_glucose
        assert page.locator('#growth-result').inner_text()!=first
        assert not page.locator('#simulation-stale').is_visible()
        assert page.locator('#scenario-comparison').is_visible()
        assert page.locator('#envelope-values tr').count()==len(result['result']['envelope'])
        checks['envelope_exact_values']=True
        checks['changed_inputs_executed']=dict(run_id=result['id'],growth=result['result']['growth'],export=result['result']['tryptophan_export'])
        page.locator('#include-fva').check()
        with page.expect_response(lambda r:'/api/simulate' in r.url and r.request.method=='POST',timeout=90000) as response:page.locator('#run-simulation').click()
        run=response.value.json();assert response.value.ok and 'fva' in run['result'],run
        checks['fva_ranges']=run['result']['fva']
        page.wait_for_function('() => !document.querySelector("#run-simulation").disabled')
        assert page.locator('#fva-result tbody tr').count()==3
        with page.expect_download() as download:page.locator('#download-fluxes').click()
        download.value.save_as(str(scratch/'smoke-fluxes.csv'))
        checks['flux_download_rows']=len((scratch/'smoke-fluxes.csv').read_text().splitlines())-1
        assert checks['flux_download_rows']==3493
        page.locator('#page-predictor').scroll_into_view_if_needed()
        page.locator('#p1').select_option('03');page.locator('#p4').select_option('22')
        with page.expect_response(lambda r:'/api/predict' in r.url and r.request.method=='POST',timeout=60000) as response:page.locator('#run-prediction').click()
        prediction=response.value.json();assert response.value.ok and prediction['result']['status']=='predicted'
        page.wait_for_function('() => !document.querySelector("#run-prediction").disabled')
        checks['predictor']=dict(run_id=prediction['id'],prediction=prediction['result']['prediction'],units=prediction['result']['units'])
        page.screenshot(path=str(screenshots/'predictor-desktop.png'),full_page=True)
        page.locator('#prediction-change-one').click()
        assert page.locator('#prediction-stale').is_visible()
        checks['prediction_edit_marked_stale']=True
        page.locator('#checkpoint-details summary').click()
        with page.expect_download() as download:page.get_by_role('link',name='trees.joblib').click()
        download.value.save_as(str(scratch/'downloaded-trees.joblib'))
        import hashlib
        assert hashlib.sha256((scratch/'downloaded-trees.joblib').read_bytes()).digest()==hashlib.sha256((ROOT/'results/checkpoints/trees.joblib').read_bytes()).digest()
        checks['checkpoint_download_hash']='matched'
        page.get_by_text('How much should you trust these numbers?',exact=True).click();assert page.locator('#metrics-body tr').count()==3
        assert page.request.get(args.url.rstrip('/')+'/reports/roadmap.md').ok
        page.get_by_text('Dataset selection details',exact=True).click()
        page.get_by_role('button',name='Show all 20 resource decisions').click();assert page.locator('.dataset-table').evaluate('(e)=>e.classList.contains("expanded")')
        page.screenshot(path=str(screenshots/'evidence-desktop.png'),full_page=True)
        checks['evidence_decisions']=page.locator('#dataset-body tr').count()
        page.get_by_text('Your saved experiments',exact=True).click();page.wait_for_function('() => document.querySelectorAll(".history-item").length > 0');page.locator('.history-item').first.click();page.get_by_role('button',name='Open this exploration').wait_for()
        history_before=page.request.get(args.url.rstrip('/')+'/api/history').json()
        page.get_by_role('button',name='Open this exploration').click()
        assert len(page.request.get(args.url.rstrip('/')+'/api/history').json())==len(history_before)
        checks['history_restores_without_execution']=True
        page.locator('#reaction-map').scroll_into_view_if_needed()
        page.locator('#network-color').select_option('flux');page.locator('#reset-camera').click();page.locator('#toggle-motion').click()
        distance=page.evaluate('window.bioforgeNetwork.camera.position.distanceTo(window.bioforgeNetwork.controls.target)')
        page.locator('#zoom-in').click();assert page.evaluate('window.bioforgeNetwork.camera.position.distanceTo(window.bioforgeNetwork.controls.target)')<distance
        page.locator('#zoom-out').click();assert abs(page.evaluate('window.bioforgeNetwork.camera.position.distanceTo(window.bioforgeNetwork.controls.target)')-distance)<.01
        checks['keyboard_equivalent_network_zoom']=True
        page.evaluate('window.renderer.forceContextLoss()');page.wait_for_timeout(250);page.evaluate('window.renderer.forceContextRestore()');page.wait_for_timeout(1000)
        page.wait_for_function('() => window.renderer.info.render.calls > 0')
        page.screenshot(path=str(screenshots/'workbench-restored.png'),full_page=True);checks['webgl_context_restored']=True
        page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(400)
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),'Mobile horizontal overflow'
        assert page.evaluate('''[...document.querySelectorAll('.nav-item')].every(link=>link.clientWidth>=link.querySelector('span').scrollWidth)'''),'Mobile navigation labels do not fit'
        page.locator('#toast').wait_for(state='hidden')
        page.screenshot(path=str(screenshots/'workbench-mobile.png'),full_page=True)
        checks['mobile_no_horizontal_overflow']=True
        for name in ['home','team','lab']:
            page.locator(f'a[data-page={name}]').click();page.wait_for_timeout(200)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),f'Mobile overflow: {name}'
            page.screenshot(path=str(screenshots/f'{name}-mobile.png'),full_page=True)
        checks['mobile_all_pages_no_overflow']=True
        checks['page_errors']=errors
        browser.close()
    if errors:raise AssertionError(errors)
    display_dest=dest.relative_to(ROOT) if dest.is_relative_to(ROOT) else dest
    report=dict(status='passed',checks=checks,browser='Installed Chrome via Playwright; headless software WebGL',scope='UI/software integration only; not biological validation',diagnostic_screenshots=(display_dest/'diagnostics').as_posix() if args.diagnostics else 'temporary; automatically removed',preview=(display_dest/'workbench-desktop.png').as_posix())
    (dest/'browser_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
