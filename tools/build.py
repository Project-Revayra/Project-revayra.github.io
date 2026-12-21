#!/usr/bin/env python3
"""Build the root-deployed website with Python's standard library."""
import argparse
import html
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DESCRIPTION = 'Independent native Linux development for smartphones.'

def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

def esc(value):
    return html.escape(str(value), quote=True)

def build(output):
    project = load('data/project.json')
    output.mkdir(parents=True, exist_ok=True)
    if output.resolve() != ROOT:
        shutil.copytree(ROOT / 'assets', output / 'assets', dirs_exist_ok=True)
    footer = (ROOT / 'templates/footer.html').read_text(encoding='utf-8')
    template = (ROOT / 'templates/page.html').read_text(encoding='utf-8')
    paths = []
    for source in sorted((ROOT / 'content/pages').glob('*.json')):
        page = json.loads(source.read_text(encoding='utf-8'))
        path = Path(page['path'])
        prefix = '../' * len(path.parts[:-1])
        nav = ''.join('<a href="{}{}"{}>{}</a>'.format(prefix, esc(url), ' aria-current="page"' if (str(path)==url or (url.endswith('/index.html') and str(path).startswith(url.split('/')[0]+'/'))) else '', esc(label)) for label,url in project['navigation'])
        nav += '<a href="https://github.com/Project-Revayra">GitHub ↗</a>'
        body = page['body']
        source = project['kernel_source']
        body = body.replace('{{kernel_source}}', '<a href="{}">{}</a>'.format(esc(source['url']), esc(source['label'])))
        if '{{planned_release}}' in body:
            r = load('data/releases/planned.json')
            summary = '<section class="notice"><h2>{}</h2><p><strong>{}</strong> · {} · {} · {}</p><p>Target: <time datetime="{}">{}</time>. This is a target, not a guaranteed release date. Publication depends on hardware safety, stability, reproducibility and installation testing. No download is available yet.</p></section>'.format(esc(r['name']),esc(r['version']),esc(r['device']),esc(r['operating_system']),esc(r['classification']),esc(r['target_date']),esc(r['target_date']))
            body = body.replace('{{planned_release}}',summary)
        if '{{device_directory}}' in body or '{{home_devices}}' in body:
            entries = []
            for code in project['device_order']:
                d = load('data/devices/' + code + '.json')
                spec = d['specifications']
                entries.append('<div class="device-row" data-device="{status}"><img src="{prefix}assets/Images/{code}.svg" alt="{name} illustration" width="96" height="94"><div><h3><a href="{prefix}devices/{code}.html">{name}</a></h3><p class="small">{code} · {cpu} · {year}</p><p>{summary}</p></div><div class="meta"><span class="status {status}">{label}</span></div></div>'.format(status=esc(d['status']),prefix=prefix,code=esc(code),name=esc(d['name']),cpu=esc(spec.get('Processor','')),year=esc(spec.get('Released','')),summary=esc(d['summary']),label=esc(d['status_label'])))
            body = body.replace('{{device_directory}}', ''.join(entries)).replace('{{home_devices}}', ''.join(entries[:3]))
        if '{{releases}}' in body:
            releases = load('data/releases/releases.json')
            if releases:
                release_html = '<ul>' + ''.join('<li><a href="{}">{}</a> — {}</li>'.format(esc(r['url']), esc(r['name']), esc(r['date'])) for r in releases) + '</ul>'
            else:
                release_html = '<p>No public Revayra releases are available yet.</p>'
            body = body.replace('{{releases}}', release_html)
        device_path = ROOT / 'data/devices' / (path.stem + '.json')
        if path.parent.name == 'devices' and device_path.exists():
            device = load('data/devices/' + path.stem + '.json')
            status = '<span class="status {}">{}</span>'.format(
                esc(device['status']), esc(device['status_label'])
            )
            specs = '<dl class="specs">' + ''.join('<div><dt>{}</dt><dd>{}</dd></div>'.format(esc(k),esc(v)) for k,v in device['specifications'].items()) + '</dl>'
            rows = load('data/hardware/' + path.stem + '.json')
            table = '<div class="table-wrap"><table><thead><tr><th>Subsystem</th><th>Status</th><th>Evidence / limitations</th></tr></thead><tbody>'
            for row in rows:
                description = esc(row['description'])
                if row.get('evidence_url'):
                    description += ' <a href="{}">{}</a>.'.format(esc(row['evidence_url']), esc(row['evidence']))
                    if row['last_verified']:
                        description += ' <time datetime="{0}">{0}</time> · {1}.'.format(
                            esc(row['last_verified']), esc(row['configuration'])
                        )
                table += '<tr><td>{}</td><td>{}</td><td>{}</td></tr>'.format(
                    esc(row['feature']), esc(row['status']), description
                )
            table += '</tbody></table></div>'
            body = body.replace('{{device_status}}',status).replace('{{specifications}}',specs).replace('{{hardware}}',table)
        description = esc(page.get('description') or DEFAULT_DESCRIPTION)
        content = template.replace('{{title}}',esc(page['title'])).replace('{{description}}',description).replace('{{prefix}}',prefix).replace('{{navigation}}',nav).replace('{{canonical}}',esc(project['base_url'].rstrip('/')+'/'+str(path))).replace('{{body}}',body).replace('{{footer}}',footer.replace('{{prefix}}',prefix))
        target=output / path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(content,encoding='utf-8')
        paths.append(str(path))
    # A deliberately small Markdown subset: headings and paragraphs.
    for source in sorted((ROOT / 'content/docs').glob('*.md')):
        lines = source.read_text(encoding='utf-8').splitlines()
        title = lines[0].removeprefix('# ')
        blocks = []
        paragraph = []
        def flush():
            if paragraph:
                blocks.append('<p>' + esc(' '.join(paragraph)) + '</p>')
                paragraph.clear()
        for line in lines[1:]:
            if line.startswith('## '):
                flush(); blocks.append('<h2>' + esc(line[3:]) + '</h2>')
            elif line.strip(): paragraph.append(line.strip())
            else: flush()
        flush()
        body = '<div class="page-head"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> / <a href="index.html">Documentation</a></p><h1>' + esc(title) + '</h1></div></div><div class="wrap page-body"><article class="article">' + ''.join(blocks) + '</article></div>'
        nav = ''.join('<a href="../{}">{}</a>'.format(esc(url),esc(label)) for label,url in project['navigation'])
        description = esc('Documentation for Project Revayra: ' + title + '.')
        content = template.replace('{{title}}',esc(title + ' | Project Revayra')).replace('{{description}}',description).replace('{{prefix}}','../').replace('{{navigation}}',nav).replace('{{canonical}}',esc(project['base_url'].rstrip('/')+'/docs/'+source.stem+'.html')).replace('{{body}}',body).replace('{{footer}}',footer.replace('{{prefix}}','../'))
        path='docs/' + source.stem + '.html'
        (output / path).parent.mkdir(parents=True,exist_ok=True)
        (output / path).write_text(content,encoding='utf-8')
        paths.append(path)
    base=project['base_url'].rstrip('/')
    (output/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
    (output/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+esc(base+'/'+p)+'</loc></url>\n' for p in paths if p!='404.html')+'</urlset>\n')
    print(f'Built {len(paths)} pages in {output}')

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT)
    build(parser.parse_args().output)
