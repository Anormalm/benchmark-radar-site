"""Noncommercial, attributed mirror of an audited public Benchmark Radar release.
Mirror adaptations by Anormalm, licensed under GNU AGPL-3.0-only.
"""
from pathlib import Path, PurePosixPath
import hashlib, json, re, shutil, subprocess, sys, tarfile, zipfile

repo = 'ktwu01/benchmark-radar'
rev = '583fb75c0e78fce4a79625bcf86fd9106994ab79'
run_id = 49690559506
asset = 16953135148
digest = '1916dae6733625f0eb44757a59c2b5a3ac7c4b63adaf535e063c2eee0736a422'
host = 'radar.anormalm.com'
source = f'https://github.com/{repo}/tree/{rev}'
dist = Path('dist')
local = len(sys.argv)>1

def api(route):
    return json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/{route}']))

if local:
    archive = Path(sys.argv[1])
else:
    meta = api(f'runs/{run_id}')
    assert meta['conclusion']=='success' and meta['head_sha']==rev and meta['head_branch']=='main'
    assert meta['path']=='.github/workflows/pages.yml'
    artifact = api(f'artifacts/{asset}')
    assert artifact['workflow_run']['id']==run_id and artifact['name']=='github-pages'
    assert artifact['digest']=='sha256:'+digest
    archive = Path('release.zip')
    with archive.open('wb') as out:
        subprocess.run(['gh','api',f'repos/{repo}/actions/artifacts/{asset}/zip'],check=True,stdout=out)
with archive.open('rb') as src:
    assert hashlib.file_digest(src,'sha256').hexdigest()==digest
dist.mkdir()
with zipfile.ZipFile(archive) as z:
    assert z.namelist()==['artifact.tar'] and z.getinfo('artifact.tar').file_size < 1700*1024**2
    with z.open('artifact.tar') as raw, tarfile.open(fileobj=raw,mode='r|') as tar:
        for member in tar:
            key = PurePosixPath(member.name)
            assert not key.is_absolute() and '..' not in key.parts
            if member.isdir():continue
            assert member.isfile() and not member.issym() and not member.islnk()
            target = dist / key
            target.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(member) as stream,target.open('xb') as out:
                shutil.copyfileobj(stream,out)
for required in ['index.html','leaderboard/index.html','library/index.html','saturation/index.html','assets/app.js','data/radar.json','data/benchmark-index.json','LICENSE']:
    assert (dist/required).stat().st_size>0,required
catalog=json.loads((dist/'data/benchmark-index.json').read_text())['benchmarks']
assert len(catalog)>=3000
print('Benchmarks',len(catalog))
corpus=json.loads((dist/'data/radar.json').read_text())
stories=corpus['corpus']['aggregates']['entity_types']['artifact']
assert stories>=29000
print('Discovery artifacts',stories)
print('Largest lists',[(k,len(v)) for k,v in corpus.items() if isinstance(v,list) and len(v)>100])
del corpus
for name in ['LICENSE','LICENSE-CONTENT.md']:
    if local:
        contents=Path('../radar-'+name).read_bytes()
    else:
        contents=subprocess.check_output(['curl','-fsSL','--retry','3',f'https://raw.githubusercontent.com/{repo}/{rev}/{name}'])
    (dist/('DATA-LICENSE.txt' if name=='LICENSE' else 'LICENSE-CONTENT.md')).write_bytes(contents)
assert 'AFFERO GENERAL PUBLIC LICENSE' in (dist/'LICENSE').read_text()
# Serve a clearly identified snapshot. Leave the original canonical URLs intact.
stamp = f'''<div data-independent-mirror style="position:relative;z-index:2;padding:7px 12px;background:#102438;color:white;font:14px/1.45 system-ui;text-align:center">Independent mirror · 16 Dec 2026 · <a style="color:#fff;text-decoration:underline" href="https://benchmark-radar.org/">Original by Koutian Wu and contributors</a> · <a style="color:#fff;text-decoration:underline" href="/mirror/">Source &amp; licenses</a></div>'''
count=0
for page in dist.rglob('*.html'):
    text=page.read_text()
    if not re.search(r'<body\b',text,re.I):continue
    text=re.sub(r'(<body\b[^>]*>)',lambda m:m[1]+stamp,text,count=1,flags=re.I)
    text=re.sub(r'<meta\s+name="robots"[^>]*>', '', text,flags=re.I)
    text=text.replace('</head>','<meta name="robots" content="noindex,follow"></head>',1)
    page.write_text(text)
    count+=1
# Disable the original operator's analytics on this different origin.
(dist/'assets/clarity.js').write_text('/* Analytics disabled on the independent mirror. */\n')
(dist/'mirror').mkdir(exist_ok=True)
(dist/'mirror/index.html').write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Benchmark Radar mirror · Source and licenses</title>
<style>body{{max-width:43rem;margin:8vh auto;padding:1.5rem;font:18px/1.6 system-ui;color:#102438}}a{{color:#1551ab}}</style>
<main><a href="/">Back to the dashboard</a><h1>About this mirror</h1>
<p>This independent, noncommercial snapshot of <a href="https://benchmark-radar.org/">Benchmark Radar</a> by Koutian Wu and contributors was built from their <a href="https://github.com/{repo}/actions/runs/{run_id}">16 December 2026 release</a>. Visit the original for live updates.</p>
<p>On 16 December 2026 Anormalm added mirror identification and source links, disabled the original analytics loader, requested no indexing and compressed the four largest archives for lossless browser decompression. The original data and rankings are unchanged.</p>
<h2>Source and reuse</h2><ul>
<li><a href="{source}">Full upstream source at {rev[:8]}</a> and <a href="https://github.com/Anormalm/benchmark-radar-site">mirror changes and build instructions</a>. The UI and these changes are licensed under <a href="/LICENSE">GNU AGPL v3 only</a>.</li>
<li>Pipeline and data files under the <a href="/DATA-LICENSE.txt">MIT license</a>.</li>
<li>Technical report and original editorial content under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. Third-party materials retain their original terms. Read all <a href="/LICENSE-CONTENT.md">content and attribution notices</a>.</li>
</ul></main></html>""")
(dist/'CNAME').write_text(host+'\n')
(dist/'.nojekyll').touch()
(dist/'deployment.json').write_text(json.dumps(dict(project='Benchmark Radar',host=host,revision=rev,source=source,artifact_sha256=digest,benchmarks=len(catalog),artifacts=stories,pages=count)))
# Preserve all four archives losslessly, without exceeding the Pages site limit.
import gzip
archives=['radar.json']+[f'radar-window-{days}d.json' for days in [30,60,90]]
for name in archives:
    path=dist/'data'/name
    compressed=path.with_suffix('.json.gz')
    with path.open('rb') as raw,gzip.open(compressed,'wb',compresslevel=6) as zipped:
        shutil.copyfileobj(raw,zipped,1024*1024)
    with path.open('rb') as raw,gzip.open(compressed,'rb') as unpacked:
        assert hashlib.file_digest(raw,'sha256').digest()==hashlib.file_digest(unpacked,'sha256').digest()
    print('Verified lossless compression',name,path.stat().st_size,compressed.stat().st_size)
    path.unlink()
app=dist/'assets/app.js'
js=app.read_text()
assert 'fetch(' in js and 'mirrorFetch' not in js
js=js.replace('fetch(', 'mirrorFetch(')
shim="""// AGPL-3.0-only. Anormalm mirror change, 2026-12-16. Decode full archives locally.
async function mirrorFetch(resource,init) {
  if(typeof resource!=='string'||!/^\\/data\\/radar(?:-window-(?:30|60|90)d)?\\.json$/.test(resource))return fetch(resource,init);
  const response=await fetch(resource+'.gz',init);
  if(!response.ok)return response;
  return new Response(response.body.pipeThrough(new DecompressionStream('gzip')), {headers:{'Content-Type':'application/json'}});
}
"""
app.write_text(shim+js)

size=sum(p.stat().st_size for p in dist.rglob('*') if p.is_file())
print('Mirror pages',count,'bytes',size)
assert size<1024**3
