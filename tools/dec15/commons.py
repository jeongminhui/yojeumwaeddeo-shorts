"""Download the list of CC-licensed stills and collect the actual credits."""
import io, re, json, time, html, hashlib, requests
from PIL import Image,ImageOps
from pathlib import Path
from urllib.parse import quote
from bs4 import BeautifulSoup
folder=Path("tools/dec15/commons")
folder.mkdir(exist_ok=True,parents=True)
titles=json.loads((folder.parent/"stills.json").read_text())
s=requests.Session()
s.headers["User-Agent"]="YojumVideo/1.0 (https://github.com/jeongminhui/yojeumwaeddeo-shorts; media for Korean editorial videos)"
def clean(txt):
    return BeautifulSoup(txt, "html.parser").get_text(" ",strip=True)[:330]
def run(key,title,meta):
    slug=title.split(':',1)[1].replace(' ','_')
    md=hashlib.md5(slug.encode()).hexdigest()
    page='https://commons.wikimedia.org/wiki/File:'+quote(slug,safe="(),")
    url=f'https://upload.wikimedia.org/wikipedia/commons/{md[0]}/{md[:2]}/'+quote(slug,safe="(),")
    if meta:
        url=meta['url']
        m=meta['extmetadata']
        author=clean(m.get('Artist',{}).get('value',''))
        link=m.get('LicenseUrl',{}).get('value','')
        license=m.get('LicenseShortName',{}).get('value','')
    else:
        orig=s.get(page,timeout=12)
        orig.raise_for_status()
        doc=BeautifulSoup(orig.content,'html.parser')
        obj=doc.select_one('#file a[href*="upload.wikimedia"]') or doc.select_one('.fullImageLink a')
        if obj: url=obj['href']
        lab=doc.select_one('#fileinfotpl_aut')
        author=lab.find_next_sibling().get_text(' ',strip=True)[:260] if lab and lab.find_next_sibling() else ''
        links=[a['href'] for a in doc.select('a[href*="creativecommons.org"]') if re.search('/licenses/by(-sa)?/|/publicdomain/zero/',a['href'])]
        link=next((l for l in links if '/zero/' in l or '/by/' in l), (links or [''])[0])
        license=clean(link)
    if link.startswith('//'):link='https:'+link
    if not (re.search(r'creativecommons.org/(licenses/by(-sa)?/|publicdomain/zero/)',link) or license in ('CC0','Public domain','CC0 1.0')):print('SKIP license',key,license,link,flush=True);return
    if not author and ('/by' in link):return
    if not url.startswith("https://upload.wikimedia.org/"):return
    r=s.get(url,timeout=16);r.raise_for_status()
    img=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert("RGB")
    img.thumbnail((1700,1700),Image.Resampling.LANCZOS)
    out=folder/(key+'.jpg')
    img.save(out,quality=91,optimize=True)
    record=dict(title=title,author=author,license=license,link=link,url=page,original=url,sha256=hashlib.sha256(r.content).hexdigest())
    out.with_suffix('.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
    print('OK',key,img.size,author[:55],link,flush=True)
metadata={}
try:
    r=s.get("https://commons.wikimedia.org/w/api.php",params=dict(action="query",format="json",prop="imageinfo",iiprop="url|extmetadata",titles='|'.join(titles.values())),timeout=18)
    print('metadata',r.status_code,flush=True)
    metadata={a["title"]:a["imageinfo"][0] for a in r.json()["query"]["pages"].values() if "imageinfo" in a}
except Exception as e: print(str(e)[:120])
for key,title in titles.items():
    if (folder/(key+'.jpg')).exists():continue
    try:run(key,title,metadata.get(title))
    except Exception as e:print('skip',key,str(e)[:150],flush=True)
    time.sleep(0.65)
