#!/usr/bin/env python3
"""Local GeoData viewer with allowlisted links to original Hinge source files."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import unquote,urlsplit
import argparse,json,webbrowser
from workspace_paths import resolve_site
ROOT=Path(__file__).resolve().parent
SITE=None
DATA=json.loads((ROOT/'data.json').read_text())
ALLOWED={f['path'] for p in DATA['points']+DATA.get('unlocated',[]) for f in p['files']} | set(DATA.get('mineralogy',{}).get('files',[]))
SEM_ASSETS={'/'+s['path'] for s in DATA.get('mineralogy',{}).get('sem',[])} | {'/'+p for p in DATA.get('mineralogy',{}).get('bundled_files',[])}
PARTNER_ASSETS={'/assets/partners/'+p['file'] for p in json.loads((ROOT/'assets/partners/manifest.json').read_text())}
LAB_RESPONSE_ASSETS={'/'+p.relative_to(ROOT).as_posix() for p in (ROOT/'assets/lab-response').glob('*.json')}
SECTION_ASSETS={'/exports/Hinge_triaxial_failure_max_abs_q_over_p.csv','/lab-landmarks.js','/strength-fitting.js','/lab-response.js','/section-model.js','/section-geometry.js','/figure-zoom.js'}
class Handler(SimpleHTTPRequestHandler):
 def translate_path(self,path):
  path=unquote(urlsplit(path).path)
  if path.startswith('/source/'):
   rel=path[len('/source/'):]
   if SITE is None:return str(ROOT/'__source_folder_not_found__')
   target=(SITE/rel).resolve()
   if rel in ALLOWED and target.is_relative_to(SITE.resolve()):return str(target)
   return str(ROOT/'__not_available__')
  if path in SEM_ASSETS or path in PARTNER_ASSETS or path in SECTION_ASSETS or path in LAB_RESPONSE_ASSETS:return str(ROOT/path.lstrip('/'))
  if path in ['/assets/denmark-eocene.png','/assets/denmark-google-earth.png','/reference-pages.js','/figure-style.js','/equations.js','/vane-sensitivity.js','/assets/fonts/STIXTwoMath-Regular.ttf','/assets/fonts/STIX-OFL.txt','/mineralogy-viewer.js','/topic-pages.js','/REFERENCES.md','/README.md','/exports/Hinge_boundaries_piles_CPT.kml','/assets/hinge_orthophoto.png','/assets/hinge-fly-in.mp4','/assets/hinge-contours.png','/assets/denmark.geojson','/assets/eocene-succession.png','/assets/geomorphology-geus.png','/assets/cpt-sbt-reference.png','/assets/robertson-2016-sbtn-figure4.png']:
   return str(ROOT/path.lstrip('/'))
  if path in ['/','/index.html']:return str(ROOT/'index.html')
  return str(ROOT/'__not_available__')
 def end_headers(self):
  self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('Cache-Control','no-store')
  super().end_headers()
 def send_error(self,code,message=None,explain=None):
  super().send_error(code,message,'The source file may need downloading from OneDrive on this computer.' if code==404 else explain)
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true');p.add_argument('--site',type=Path);args=p.parse_args()
SITE=resolve_site(args.site,required=False)
server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
url=f'http://127.0.0.1:{server.server_port}/'
print('GeoData local viewer: '+url,flush=True)
if not args.no_browser:webbrowser.open(url)
try:server.serve_forever()
except KeyboardInterrupt:server.server_close()
