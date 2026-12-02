"""Export Hinge QGIS geometry to Google Earth KML using QGIS/GDAL CRS conversion."""
from pathlib import Path
import json,subprocess,tempfile,os,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
NS='http://www.opengis.net/kml/2.2';ET.register_namespace('',NS)
def node(parent,tag,text=None,**attrs):
 e=ET.SubElement(parent,'{'+NS+'}'+tag,attrs)
 if text is not None:e.text=str(text)
 return e

def main():
 data=json.loads((ROOT/'data.json').read_text());features=[]
 def add(name,folder,geometry,**props):features.append({'type':'Feature','properties':{'name':name,'folder':folder,**props},'geometry':geometry})
 ring=[list(p) for p in data['boundary'][0]]
 if ring[0]!=ring[-1]:ring.append(ring[0])
 add('Hinge site boundary','Site boundaries',{'type':'Polygon','coordinates':[ring]},style='site',source='QGIS Site boundary.shp',note='Original outline closed across the approximately 0.1 m digitising gap.')
 for z in data['zones']['areas']:add(z['label'],'Site boundaries',{'type':'Polygon','coordinates':[z['polygon']]},style='zone'+z['id'],source=data['zones']['source'],note=data['zones']['note'])
 divider=[]
 for p in data['zones']['divider']:
  if not divider or p!=divider[-1]:divider.append(p)
 add('QGIS zone divider','Site boundaries',{'type':'LineString','coordinates':divider},style='divider',source=data['zones']['source'])
 for p in data['points']:
  category=p['category']
  if category not in ['Bored pile','Driven pile','CPT','SCPT / DMT']:continue
  folder={'Bored pile':'Bored test piles','Driven pile':'Driven test piles','CPT':'CPT locations','SCPT / DMT':'SCPT / DMT locations'}[category]
  add(p['name'],folder,{'type':'Point','coordinates':[p['x'],p['y']]},style={'Bored pile':'bored','Driven pile':'driven','CPT':'cpt','SCPT / DMT':'scpt'}[category],category=category,zone=p.get('zone',''),source=p['coordinateSource'],easting_m=p['x'],northing_m=p['y'])
 with tempfile.TemporaryDirectory() as temp:
  src=Path(temp)/'projected.geojson';out=Path(temp)/'geographic.geojson';src.write_text(json.dumps({'type':'FeatureCollection','features':features}))
  subprocess.run(['/Applications/QGIS.app/Contents/MacOS/ogr2ogr','-f','GeoJSON',str(out),str(src),'-s_srs','EPSG:25832','-t_srs','EPSG:4326'],check=True,env={**os.environ,'PROJ_DATA':'/Applications/QGIS.app/Contents/Resources/qgis/proj'})
  converted=json.loads(out.read_text())['features']
 kml=ET.Element('{'+NS+'}kml');doc=node(kml,'Document');node(doc,'name','Hinge test site — boundaries, test piles and CPTs');node(doc,'description','QGIS geometry: ETRS89 / UTM 32N (EPSG:25832), transformed to WGS84 longitude/latitude for Google Earth. All features clamp to Google Earth terrain. Zone polygons follow the QGIS divider; this is a research site outline, not a cadastral boundary. Exported 2 December 2026.')
 view=node(doc,'LookAt');node(view,'longitude',10.0504);node(view,'latitude',56.38595);node(view,'range',240);node(view,'tilt',0);node(view,'altitudeMode','clampToGround')
 for ident,color in [('bored','ffdb7024'),('driven','ff2474e3'),('cpt','ff16b7ee'),('scpt','ff65b245')]:
  style=node(doc,'Style',id=ident);icon=node(style,'IconStyle');node(icon,'color',color);node(icon,'scale',1.0);img=node(icon,'Icon');node(img,'href','https://maps.google.com/mapfiles/kml/shapes/placemark_circle.png');label=node(style,'LabelStyle');node(label,'scale',.75)
 for ident,color,fill in [('site','ff4ab054','004ab054'),('zoneA','ffbb7519','22bb7519'),('zoneB','ff226ccf','22226ccf'),('divider','ff4ab054','00000000')]:
  style=node(doc,'Style',id=ident);line=node(style,'LineStyle');node(line,'color',color);node(line,'width',3 if ident=='site' else 2);poly=node(style,'PolyStyle');node(poly,'color',fill);node(poly,'fill',0 if ident in ['site','divider'] else 1);node(poly,'outline',1)
 folders={}
 for f in converted:
  props=f['properties'];folder=props['folder']
  if folder not in folders:folders[folder]=node(doc,'Folder');node(folders[folder],'name',folder);node(folders[folder],'open',1)
  mark=node(folders[folder],'Placemark');node(mark,'name',props['name']);node(mark,'styleUrl','#'+props['style']);ext=node(mark,'ExtendedData')
  for key,val in props.items():
   if key not in ['name','folder','style'] and val is not None:item=node(ext,'Data',name=key);node(item,'value',val)
  geo=f['geometry'];coords=geo['coordinates'];kind=geo['type']
  if kind=='Point':g=node(mark,'Point');node(g,'altitudeMode','clampToGround');node(g,'coordinates',f'{coords[0]:.10f},{coords[1]:.10f},0')
  elif kind=='LineString':g=node(mark,'LineString');node(g,'tessellate',1);node(g,'altitudeMode','clampToGround');node(g,'coordinates',' '.join(f'{x:.10f},{y:.10f},0' for x,y,*_ in coords))
  else:
   g=node(mark,'Polygon');node(g,'tessellate',1);node(g,'altitudeMode','clampToGround');ring=node(node(g,'outerBoundaryIs'),'LinearRing');node(ring,'coordinates',' '.join(f'{x:.10f},{y:.10f},0' for x,y,*_ in coords[0]))
 output=ROOT/'exports/Hinge_boundaries_piles_CPT.kml';output.parent.mkdir(exist_ok=True);ET.indent(kml);ET.ElementTree(kml).write(output,encoding='utf-8',xml_declaration=True)
 print(output)
 for folder in folders:print(folder,sum(f['properties']['folder']==folder for f in converted))
if __name__=='__main__':main()
