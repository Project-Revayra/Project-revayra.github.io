#!/usr/bin/env python3
"""Validate built local references and generator data."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json, sys
from datetime import date
from xml.etree import ElementTree
ROOT=Path(__file__).resolve().parent.parent
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.refs=[]; self.ids=[]
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs)
  if 'id' in attrs: self.ids.append(attrs['id'])
  for key in ('href','src'):
   if key in attrs: self.refs.append(attrs[key])
def main(root):
 errors=[]; pages={}
 for f in root.rglob('*.html'):
  if '.git' in f.parts or 'templates' in f.parts: continue
  text=f.read_text(encoding='utf-8')
  p=Links();p.feed(text);pages[f.resolve()]=p
  if len(p.ids)!=len(set(p.ids)):errors.append(f'{f}: duplicate id')
  if '<meta name="description" content="' not in text: errors.append(f'{f}: missing meta description')
  if '<meta property="og:title" content="' not in text: errors.append(f'{f}: missing Open Graph title')
  if '<link rel="canonical" href="https://' not in text: errors.append(f'{f}: missing canonical link')
 for f,p in pages.items():
  for ref in p.refs:
   u=urlsplit(ref)
   if u.scheme or u.netloc:continue
   dest=(root/unquote(u.path).lstrip('/')).resolve() if u.path.startswith('/') else (f.parent/unquote(u.path)).resolve() if u.path else f
   if dest.is_dir():dest=dest/'index.html'
   if not dest.is_file():errors.append(f'{f}: missing {ref}')
   elif u.fragment and dest in pages and unquote(u.fragment) not in pages[dest].ids:errors.append(f'{f}: missing anchor {ref}')
 categories={'system','display','connectivity','audio','usb','power','media','sensors','cellular','other'}
 for file in (ROOT/'data/hardware').glob('*.json'):
  for row in json.loads(file.read_text()):
   if not row.get('feature') or not row.get('status'):errors.append(f'{file}: missing feature or status')
   if row.get('category') not in categories:errors.append(f'{file}: missing or unknown category')
 planned=json.loads((ROOT/'data/releases/planned.json').read_text())
 try:
  date.fromisoformat(planned['target_date'])
  for field in ('name','version','device','operating_system','classification'):
   if not planned.get(field):errors.append('Planned release missing '+field)
 except (ValueError, KeyError) as exc: errors.append('Invalid planned release: '+str(exc))
 for release in json.loads((ROOT/'data/releases/releases.json').read_text()):
  if not all(release.get(k) for k in ('name','date','url')) or urlsplit(release.get('url','')).scheme != 'https':errors.append('Invalid published release metadata')
 for f in (ROOT/'data/devices').glob('*.json'):
  device=json.loads(f.read_text())
  if not all(device.get(k) for k in ('name','codename','specifications','status','summary')) or device.get('codename') != f.stem:errors.append(str(f)+': invalid device metadata')
  if not (ROOT/'data/hardware'/f.name).is_file():errors.append(str(f)+': missing hardware data')
 for f in (ROOT/'content/pages').glob('*.json'):
  try:
   page=json.loads(f.read_text(encoding='utf-8'))
   if not page.get('description'):errors.append(str(f)+': missing page description')
  except (OSError, ValueError) as exc: errors.append(str(f)+': invalid page JSON: '+str(exc))
 try:
  tree=ElementTree.parse(root/'sitemap.xml')
  urls=[e.text for e in tree.findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
  if len(urls)!=len(set(urls)) or len(urls)!=len(pages)-1:errors.append('Sitemap count or uniqueness mismatch')
 except (OSError, ElementTree.ParseError):errors.append('Invalid sitemap')
 for page in ('index.html','devices/sagit.html','downloads.html','docs/roadmap.html','news/sagit-alpha.html'):
  f=root/page
  if not f.exists() or planned['version'] not in f.read_text() or planned['target_date'] not in f.read_text(): errors.append('Missing planned release on '+page)
 project=json.loads((ROOT/'data/project.json').read_text())
 kernel=project.get('kernel_source',{}).get('url','')
 if urlsplit(kernel).scheme != 'https':errors.append('Invalid kernel source URL')
 for page in ('index.html','devices/sagit.html','downloads.html','docs/kernel-source.html','docs/index.html','contribute.html'):
  f=root/page
  if not f.exists() or kernel not in f.read_text():errors.append('Missing kernel source link on '+page)
 for e in errors:print(e)
 print(f'Checked {len(pages)} HTML pages; {len(errors)} errors')
 return bool(errors)
if __name__=='__main__':sys.exit(main(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT))
