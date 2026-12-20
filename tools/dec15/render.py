"""재현 예시: python3 tools/dec15/render.py 023"""
from pathlib import Path
import sys, subprocess as sp, json, hashlib, io, math, tempfile, re, bisect
from PIL import Image
from sound import mix, timeline, srt, R
from visual import Stage, TOOLS, credit

def save(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    if type(text) in [dict,list]:text=json.dumps(text,indent=2,ensure_ascii=False)
    path.write_text(text+'\n',encoding='utf-8')
def process(ep, *, version="v1", stage_type=Stage, override=None):
    data=json.loads((TOOLS/'input.json').read_text())
    i=next(j for j,e in enumerate(data['subs']) if e.startswith(ep+'_'))
    home=Path('쇼츠' if i<5 else '롱폼')/data['subs'][i]
    dest=home/'언어/ko-KR'
    jobs=[x for x in data['jobs'] if x['name'].startswith(ep+'-')]
    plan=override or json.loads((TOOLS/(ep+'.json')).read_text())
    for folder in ['미리보기','게시','자막','편집','영상','대본']:
        (dest/folder).mkdir(parents=True,exist_ok=True)
    name=f'{ep}_ko-KR_{version}'
    save(dest/f'대본/낭독문_{version}.txt','\n\n'.join(j['script'] for j in jobs))
    audio,shots,caps,chapters=timeline(dest,jobs,plan)
    assert all(c['match']>.60 for c in chapters),chapters
    assert all(c['end']>c['at'] for c in caps)
    save(dest/'자막'/f'{name}.srt',srt(caps))
    save(dest/f'편집/timeline_{version}.json',dict(fps=30,chapters=chapters,shots=shots,captions=caps))
    out=dest/'영상'/(name+'.mp4')
    stage=stage_type(i,home,plan)
    thumbs=[]
    length=len(audio)/R
    if i>4:stage.cover().save(dest/f'미리보기/thumbnail_{version}.jpg',quality=95)
    with tempfile.TemporaryDirectory() as tmp:
        mixfile=Path(tmp)/'mix.wav'
        mix(audio,i,shots,mixfile)
        cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{stage.w}x{stage.h}','-framerate','30','-i','-','-i',str(mixfile),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-profile:v','high','-preset','veryfast','-crf','20' if i<5 else '21','-maxrate','3000k' if i<5 else '1980k','-bufsize','4500k','-g','90','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-af','loudnorm=I=-15.5:LRA=8:TP=-1.6','-c:a','aac','-ar','48000','-b:a','160k','-movflags','+faststart',str(out)]
        pr=sp.Popen(cmd,stdin=sp.PIPE)
        times=[c['at'] for c in caps]
        idx=0
        for j,sh in enumerate(shots):
            stage.scene(sh,j)
            start=idx
            end=math.ceil(sh['end']*30)
            while idx<end:
                t=idx/30
                c=caps[max(0,bisect.bisect_right(times,t)-1)]
                frame=stage.frame((idx-start)/max(1,end-start-1),c['text'])
                if idx==(start+end)//2:
                    row=frame.resize((200,356) if i<5 else (322,181),Image.Resampling.LANCZOS)
                    thumbs.append(row)
                pr.stdin.write(frame.tobytes())
                idx+=1
        pr.stdin.close()
        assert not pr.wait()
    n=4 if i<5 else 5
    x,y=thumbs[0].size
    preview=Image.new('RGB',(n*(x+2),math.ceil(len(thumbs)/n)*(y+2)),'#17191f')
    for j,thumb in enumerate(thumbs):preview.paste(thumb,((j%n)*(x+2),(j//n)*(y+2)))
    preview.save(dest/f'미리보기/storyboard_{version}.jpg',quality=88)
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,duration,sample_rate,nb_frames:format=size,duration','-of','json',str(out)]))
    vid,sound=probe['streams']
    assert vid['codec_name']=='h264' and sound['codec_name']=='aac' and vid['avg_frame_rate']=='30/1'
    assert abs(float(vid['duration'])-float(sound['duration']))<.1
    assert int(probe['format']['size'])<96_000_000
    assert len(shots)==len(thumbs)
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    level=sp.run(['ffmpeg','-v','info','-i',str(out),'-vn','-af','volumedetect','-f','null','-'],capture_output=True,text=True,check=True)
    probe['levels']=re.findall(r'(?:mean|max)_volume: [-.\d]+ dB',level.stderr)
    probe['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
    probe['version']=name
    save(dest/f'편집/검증_{version}.json',probe)
    print(ep,probe,flush=True)
    used={}
    for sh in shots:
        used.setdefault(sh['photo'],[]).append(f"{sh['at']:.2f}–{sh['end']:.2f}초")
    refs='\n'.join(plan['refs'])
    credits=[];meta=[]
    for p,cuts in used.items():
        if p.isdigit() or p.startswith('e'):
            source='공통/장면재현_v1.png' if p.isdigit() else 'tools/dec15/long_v1.png'
            meta.append(f"- {p} · {', '.join(cuts)} · {source} · AI 재현. 현장 및 제품의 세부 모습은 예시.")
        else:
            md=json.loads((TOOLS/'commons'/('pc'+p+'.json')).read_text())
            short=md['title'].removeprefix('File:')
            license=md['link'] or md['license']
            if 'publicdomain/zero/' in license:license='CC0 1.0'
            credits.append(f"{md['author']} — {short}\n{md['url']}\n{license}")
            meta.append(f"- {p} · {', '.join(cuts)} · {md['author']} · [{short}]({md['url']}) · {md['link']} · 원본 SHA-256 {md['sha256']}")
    creditText='\n\n사진 자료 · Wikimedia Commons\n화면 비율에 맞춰 자르고 이동 효과를 적용했습니다. 사진 수정분은 각 원본과 같은 조건으로 제공합니다.\n'+'\n'.join(credits) if credits else ''
    marks=''
    if i>=5:
        marks='\n\n'+ '\n'.join(f"{int(c['time'])//60:02}:{int(c['time'])%60:02} {c['title']}" for c in chapters)
    desc=f"{plan['desc']}{marks}\n\n{plan['tags']}\n\n참고 자료\n{refs}{creditText}\n\n요즘왜떠 제작 · 일부 장면은 AI로 재현했고 한국어 AI 내레이션을 사용했습니다."
    assert len(desc)<4750 and len(plan['t'])<100
    publish=dest/f'게시/youtube_{version}.json'
    current=json.loads(publish.read_text()) if publish.exists() else {}
    if not current.get('video_id'):
        save(publish,dict(title=plan['t'],description=desc,comment=plan['q'],target='private',locale='ko-KR',synthetic=False,status=current.get('status','렌더 완료'),video_id=current.get('video_id',None),sha256=probe['sha256']))
    save(home/f'공통/라이선스_출처_{version}.md',f"# {ep} · 한국어 {version} 자료 기록\n\n확인일 2026-12-15 · 요즘왜떠\n\n## 사실과 수치의 범위\n\n{plan['desc']}\n\n{refs}\n\n## 화면 사용 구간\n\n"+'\n'.join(meta)+"\n\n사진 원본 정보는 tools/dec15/commons의 ID별 JSON에 보관합니다. 크롭과 줌을 적용한 사진은 원본과 동일한 라이선스 조건을 따릅니다. AI 재현 컷은 시각적 설명용으로 만들었고 사실의 근거는 위의 보도와 공식 자료입니다. 음악과 전환음은 sound.py로 직접 합성했습니다. 음성은 채널의 Gemini Leda 설정으로 생성해 원음 속도를 유지했습니다.")
    save(dest/f'대본/대본_업로드세트_{version}.md',f"# {plan['t']}\n\n"+'\n\n'.join(j['script'] for j in jobs)+f"\n\n## 소개글\n\n{desc}\n\n## 고정 댓글 후보\n\n{plan['q']}\n\n기존 기획은 이력으로 보존합니다. 최종 원고에서는 조사 대상과 기간을 명시하고 장면과 자료를 구분했습니다. 이 파일은 검수용이며 게시 기록은 게시/youtube_{version}.json을 기준으로 합니다.")
    if version!='v1':return dest
    read=home/'README.md'
    prev=read.read_text() if read.exists() else ''
    if '## v1 제작 기록' not in prev:
        readme=f"""# {ep} · {plan['t']}

## v1 제작 기록

한국어 ko-KR · {length:.2f}초 · {stage.w}×{stage.h} · 30 fps · Leda 원음 1.0배 · 비공개 검수용

[완성 MP4](언어/ko-KR/영상/{name}.mp4) · [장면 검수](언어/ko-KR/미리보기/storyboard_v1.jpg) · [실제 녹음 대본](언어/ko-KR/대본/낭독문_v1.txt) · [원음과 설정](언어/ko-KR/내레이션) · [자막](언어/ko-KR/자막/{name}.srt) · [컷과 자막 시점](언어/ko-KR/편집/timeline_v1.json) · [사실과 화면 출처](공통/라이선스_출처_v1.md) · [게시 정보](언어/ko-KR/게시/youtube_v1.json)

편집은 저장소 루트에서 `python3 tools/dec15/render.py {ep}`로 재현합니다. [공통 소스와 환경](../../tools/dec15/README.md)을 참고하세요. 영상 상태는 게시 기록을 기준으로 확인합니다.
"""
        save(read,readme+('\n---\n\n## 초기 기획 이력 · 제작 전 기록\n\n'+prev if prev else ''))
if __name__=='__main__':process(sys.argv[1])