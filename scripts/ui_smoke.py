"""Exercise real browser controls, scientific responses, layout and WebGL recovery."""
import argparse,json,pathlib,tempfile
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT/'results/ui';DEST.mkdir(exist_ok=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:8765',help='Workbench base URL')
    parser.add_argument('--diagnostics',action='store_true',help='Keep additional inspection screenshots in results/ui/diagnostics')
    args=parser.parse_args()
    errors=[];checks={}
    with tempfile.TemporaryDirectory(prefix='bioforge-ui-') as temporary, sync_playwright() as p:
        scratch=pathlib.Path(temporary)
        screenshots=DEST/'diagnostics' if args.diagnostics else scratch
        screenshots.mkdir(exist_ok=True)
        browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1440,'height':1080},device_scale_factor=1)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(args.url.rstrip('/')+'/',wait_until='networkidle')
        page.wait_for_function('() => window.bioforgeReady === true',timeout=120000)
        page.wait_for_function('() => window.renderer?.info.render.calls > 0',timeout=30000)
        checks['webgl']=page.evaluate('({calls:window.renderer.info.render.calls,triangles:window.renderer.info.render.triangles,graph:window.bioforgeGraphStats})')
        if not (DEST/'workbench-desktop.png').exists():
            page.screenshot(path=str(DEST/'workbench-desktop.png'),full_page=True)
        first=page.locator('#growth-result').inner_text()
        changed_glucose=1 if float(page.locator('#glucose').input_value())!=1 else 2
        page.locator('#glucose').fill(str(changed_glucose))
        page.locator('#include-fva').uncheck()
        with page.expect_response(lambda r:'/api/simulate' in r.url and r.request.method=='POST',timeout=90000) as response:page.locator('#run-simulation').click()
        result=response.value.json();assert response.value.ok and result['result']['status']=='optimal',result
        page.wait_for_function('() => !document.querySelector("#run-simulation").disabled')
        assert result['inputs']['glucose']==changed_glucose
        assert page.locator('#growth-result').inner_text()!=first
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
        page.locator('a[data-page=predictor]').click()
        page.locator('#p1').select_option('03');page.locator('#p4').select_option('22')
        with page.expect_response(lambda r:'/api/predict' in r.url and r.request.method=='POST',timeout=60000) as response:page.locator('#run-prediction').click()
        prediction=response.value.json();assert response.value.ok and prediction['result']['status']=='predicted'
        page.wait_for_function('() => !document.querySelector("#run-prediction").disabled')
        checks['predictor']=dict(run_id=prediction['id'],prediction=prediction['result']['prediction'],units=prediction['result']['units'])
        page.screenshot(path=str(screenshots/'predictor-desktop.png'),full_page=True)
        with page.expect_download() as download:page.get_by_role('link',name='trees.joblib').click()
        download.value.save_as(str(scratch/'downloaded-trees.joblib'))
        import hashlib
        assert hashlib.sha256((scratch/'downloaded-trees.joblib').read_bytes()).digest()==hashlib.sha256((ROOT/'results/checkpoints/trees.joblib').read_bytes()).digest()
        checks['checkpoint_download_hash']='matched'
        page.locator('a[data-page=evidence]').click();assert page.locator('#metrics-body tr').count()==3
        page.get_by_role('button',name='Show all 20 resource decisions').click();assert page.locator('.dataset-table').evaluate('(e)=>e.classList.contains("expanded")')
        page.screenshot(path=str(screenshots/'evidence-desktop.png'),full_page=True)
        checks['evidence_decisions']=page.locator('#dataset-body tr').count()
        page.locator('a[data-page=notebook]').click();page.wait_for_function('() => document.querySelectorAll(".history-item").length > 0');page.locator('.history-item').first.click();page.get_by_role('button',name='Open this exploration').wait_for()
        history_before=page.request.get(args.url.rstrip('/')+'/api/history').json()
        page.get_by_role('button',name='Open this exploration').click()
        assert len(page.request.get(args.url.rstrip('/')+'/api/history').json())==len(history_before)
        checks['history_restores_without_execution']=True
        page.locator('a[data-page=workbench]').click()
        page.locator('#network-color').select_option('flux');page.locator('#reset-camera').click();page.locator('#toggle-motion').click()
        page.evaluate('window.renderer.forceContextLoss()');page.wait_for_timeout(250);page.evaluate('window.renderer.forceContextRestore()');page.wait_for_timeout(1000)
        page.wait_for_function('() => window.renderer.info.render.calls > 0')
        page.screenshot(path=str(screenshots/'workbench-restored.png'),full_page=True);checks['webgl_context_restored']=True
        page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(400)
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),'Mobile horizontal overflow'
        page.screenshot(path=str(screenshots/'workbench-mobile.png'),full_page=True)
        checks['mobile_no_horizontal_overflow']=True
        for name in ['predictor','evidence','notebook']:
            page.locator(f'a[data-page={name}]').click();page.wait_for_timeout(150)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),f'Mobile overflow: {name}'
        checks['mobile_all_pages_no_overflow']=True
        checks['page_errors']=errors
        browser.close()
    if errors:raise AssertionError(errors)
    report=dict(status='passed',checks=checks,browser='Installed Chrome via Playwright; headless software WebGL',scope='UI/software integration only; not biological validation',diagnostic_screenshots='results/ui/diagnostics' if args.diagnostics else 'temporary; automatically removed',preview='results/ui/workbench-desktop.png')
    (DEST/'browser_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
