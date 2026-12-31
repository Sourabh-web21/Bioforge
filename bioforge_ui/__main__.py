"""Local HTTP application; bind only to loopback, serve allowlisted artifacts."""
import argparse,csv,io,json,mimetypes,pathlib,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pydantic import ValidationError
from .service import Workbench,evidence,ROOT,RESULTS

STATIC=pathlib.Path(__file__).parent/'static'
REPORTS={'m5_completion.md','m3_m4_report.md','limonene_route.md','m3_resolution.md','eligible_completion.md','validation_report.md','biology_for_beginners.md','dataset_decisions.md','leakage_audit.md','model_card.md','methods_and_metrics.md','related_work.md','reproducibility.md','model_artifacts.md','ui_guide.md','roadmap.md','progress.md'}

def handler_for(workbench):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,format,*args):pass
        def allowed_host(self):
            return self.headers.get('Host') in {f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}
        def send(self,status,body,content_type='application/json',attachment=None):
            if not isinstance(body,bytes):body=json.dumps(body,allow_nan=False).encode('utf-8')
            self.send_response(status);self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(len(body)));self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
            if attachment:self.send_header('Content-Disposition',f'attachment; filename="{attachment}"')
            self.end_headers();self.wfile.write(body)
        def do_GET(self):
            if not self.allowed_host():return self.send(403,{'error':'Local host required'})
            path=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
            try:
                if path=='/api/health':return self.send(200,{'status':'ready','service':'Bioforge local workbench'})
                if path=='/api/metadata':return self.send(200,workbench.metadata())
                if path=='/api/evidence':return self.send(200,evidence())
                if path=='/api/production':return self.send(200,workbench.production_metadata())
                if path=='/api/history':return self.send(200,workbench.history())
                if path.startswith('/api/run/'):return self.send(200,workbench.get_run(path.rsplit('/',1)[1]))
                if path.startswith('/api/download/'):
                    run=workbench.get_run(path.rsplit('/',1)[1]);query=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
                    if query.get('format')==['csv']:
                        if run['kind']!='simulation' or 'fluxes' not in run['result']:return self.send(422,{'error':'Flux export requires a successful simulation'})
                        stream=io.StringIO(newline='');rows=run['result']['fluxes'];writer=csv.DictWriter(stream,fieldnames=['id','name','flux','lower','upper','gpr']);writer.writeheader();writer.writerows(rows)
                        return self.send(200,stream.getvalue().encode('utf-8'),'text/csv; charset=utf-8',f"bioforge-{run['id']}-fluxes.csv")
                    return self.send(200,json.dumps(run,indent=2).encode('utf-8'),'application/json',f"bioforge-{run['id']}.json")
                if path.startswith('/api/checkpoint/'):
                    kind=path.rsplit('/',1)[1]
                    if kind not in ['trees','ridge','mean']:raise FileNotFoundError()
                    workbench.estimator(kind)
                    return self.send(200,(RESULTS/'checkpoints'/f'{kind}.joblib').read_bytes(),'application/octet-stream',f'{kind}.joblib')
                if path.startswith('/reports/'):
                    name=path.rsplit('/',1)[1]
                    if name not in REPORTS:raise FileNotFoundError()
                    return self.send(200,(ROOT/'docs'/name).read_bytes(),'text/plain; charset=utf-8')
                if path.startswith('/figures/'):
                    name=path.rsplit('/',1)[1]
                    if '/' in name or pathlib.Path(name).suffix not in ['.png','.svg']:raise FileNotFoundError()
                    p=(RESULTS/'figures'/name).resolve()
                    if p.parent!=(RESULTS/'figures').resolve():raise FileNotFoundError()
                    return self.send(200,p.read_bytes(),mimetypes.guess_type(str(p))[0] or 'application/octet-stream')
                target=STATIC/'index.html' if path=='/' else (STATIC/path.lstrip('/')).resolve()
                if not target.is_relative_to(STATIC.resolve()) or not target.is_file():raise FileNotFoundError()
                return self.send(200,target.read_bytes(),('text/javascript' if target.suffix=='.js' else mimetypes.guess_type(str(target))[0]) or 'application/octet-stream')
            except (FileNotFoundError,ValueError) as error:return self.send(404,{'error':str(error) or 'Not found'})
            except Exception as error:return self.send(500,{'error':type(error).__name__+': '+str(error)})
        def do_POST(self):
            if not self.allowed_host():return self.send(403,{'error':'Local host required'})
            origin=self.headers.get('Origin')
            if origin and origin not in {f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'}:return self.send(403,{'error':'Same-origin request required'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'application/json required'})
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=16384:return self.send(413,{'error':'Request exceeds the 16 KB limit'})
                payload=json.loads(self.rfile.read(size),parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Finite JSON required')))
                if self.path=='/api/simulate':record=workbench.simulation(payload)
                elif self.path=='/api/predict':record=workbench.prediction(payload)
                elif self.path=='/api/production-tool':record=workbench.production_tool(payload)
                else:return self.send(404,{'error':'Unknown tool'})
                return self.send(200,record)
            except (ValidationError,ValueError,TypeError) as error:return self.send(422,{'error':str(error)})
            except Exception as error:
                # Preserve failed executed tools; validation failures are not biological outcomes.
                failure=workbench.save('tool_failure',{'tool':self.path},dict(status='failed',error=type(error).__name__+': '+str(error),explanation='Tool execution failed. No biological negative label is inferred.'))
                return self.send(500,{'error':failure['result']['error'],'run_id':failure['id']})
    return Handler

def create_server(port=8765,workbench=None):return ThreadingHTTPServer(('127.0.0.1',port),handler_for(workbench or Workbench()))
def main():
    p=argparse.ArgumentParser(description='Open the local Bioforge scientific workbench');p.add_argument('--port',type=int,default=8765);args=p.parse_args()
    server=create_server(args.port)
    print(f'Bioforge workbench: http://127.0.0.1:{server.server_port}',flush=True)
    print('Local compute; Ctrl+C stops the server. First model load may take several seconds.',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
