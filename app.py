"""Run python app.py for a local browser UI, or python app.py --batch."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, argparse, webbrowser, math, statistics, csv, io
from parcel_network import workload, simulate

ROOT = Path(__file__).resolve().parent
DEFAULT = json.loads((ROOT/'parameters.json').read_text())
FIELDS = {
    'days': ('Independent days',1,500), 'seed': ('First random seed',0,9999999),
    'peak': ('Morning arrivals per hour',1,300), 'later': ('Later arrivals per hour',1,300),
    'fraction': ('Fraction needing relabeling',0,1),
    'identify': ('Identification per hour',1,500), 'relabel': ('Relabeling per hour',1,500),
    'sort_a': ('Sorting per hour · A',1,500), 'sort_b': ('Sorting per hour · B',1,500),
    'shelf': ('Shelving per worker per hour',1,500),
    'staff_a': ('Shelving workers · A',1,10), 'staff_b': ('Shelving workers · B',1,10),
    'threshold': ('Readiness threshold in minutes',1,600)}
INTEGER = {'days','seed','staff_a','staff_b'}

def validate(p):
    if not isinstance(p,dict) or set(p)!=set(FIELDS):
        raise ValueError('Use the same keys as parameters.json.')
    for key,(label,lo,hi) in FIELDS.items():
        v=p[key]
        if type(v) not in (int,float) or not lo<=v<=hi or (key in INTEGER and v!=int(v)):
            raise ValueError(f'{label} must be between {lo} and {hi}'+(' and a whole number' if key in INTEGER else ''))
        if key in INTEGER:
            p[key]=int(v)
    return p

def compare(p):
    p=validate(p)
    rows=[]
    for day in range(p['days']):
        seed=p['seed']+day
        jobs=workload(seed,p['peak'],p['later'],p['fraction'])
        if not jobs:
            raise ValueError('A day has no arrivals. Increase the rates or change the seed.')
        for d in ('a','b'):
            result,_=simulate(jobs,p['sort_'+d],p['staff_'+d],p['shelf'],
                              p['identify'],p['relabel'],p['threshold'])
            rows.append(dict(seed=seed,design=d.upper(),**result))
    means=[{k:statistics.mean(x[k] for x in rows[i::2]) for k in result} for i in (0,1)]
    differences=[a['mean_minutes']-b['mean_minutes'] for a,b in zip(rows[::2],rows[1::2])]
    gain=statistics.mean(differences)
    half=1.96*statistics.stdev(differences)/math.sqrt(len(differences)) if len(differences)>=30 else None
    return dict(means=means,gain=gain,half=half,rows=rows,parameters=p)

class Handler(BaseHTTPRequestHandler):
    def respond(self,status,data,kind='application/json'):
        self.send_response(status)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path!='/':
            return self.send_error(404)
        page=(ROOT/'interface.html').read_text(encoding='utf8')
        page=page.replace('CONFIG_DATA',json.dumps([DEFAULT,FIELDS,sorted(INTEGER)]))
        self.respond(200,page.encode(),'text/html')
    def do_POST(self):
        if self.path!='/run' or self.headers.get_content_type()!='application/json':
            return self.send_error(400)
        try:
            length=int(self.headers.get('Content-Length',0))
            if not 0<length<4096:
                raise ValueError('Invalid input size')
            result=compare(json.loads(self.rfile.read(length)))
            self.respond(200,json.dumps(result).encode())
        except (ValueError,TypeError,OverflowError) as error:
            self.respond(400,json.dumps(dict(error=str(error))).encode())

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--batch',action='store_true')
    parser.add_argument('--config',type=Path,default=ROOT/'parameters.json')
    args=parser.parse_args()
    DEFAULT=validate(json.loads(args.config.read_text(encoding='utf-8-sig')))
    if args.batch:
        print(json.dumps(compare(DEFAULT),indent=2))
    else:
        with HTTPServer(('127.0.0.1',0),Handler) as server:
            url='http://127.0.0.1:'+str(server.server_port)+'/'
            print('Open',url,'and press Ctrl+C here to stop.',flush=True)
            webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
