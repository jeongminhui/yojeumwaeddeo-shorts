from pathlib import Path
import hashlib,subprocess,json,sys,wave
from align import F,read
from PIL import Image
def checksum(fn):
    size=Path(fn).stat().st_size
    sha=hashlib.sha1(f"blob {size}\x00".encode())
    with open(fn,"rb") as f:
        while block:=f.read(1024*1024):sha.update(block)
    return [size,sha.hexdigest()]
def inspect(id):
    long=id=='L06';qa=read(id+'.json')
    pts=[0,.65,1.8,3.1,4.6,6.74]+[qa['seconds']*j/12 for j in range(3,12)]+[qa['seconds']-.21]
    w,h=(320,180) if long else (144,256)
    cols=4 if long else 8
    sheet=Image.new('RGB',(w*cols,h*(len(pts)//cols)))
    filt='select='+ '+'.join('eq(n\\,'+str(round(t*30))+')' for t in pts)+f',scale={w}:{h}'
    cmd=[F,'-loglevel','error','-threads','2','-i',id+'.mp4','-an','-vf',filt,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    raw=subprocess.check_output(cmd)
    step=w*h*3
    assert len(raw)==step*16,(len(raw),step*16)
    for i in range(16):
        im=Image.frombytes('RGB',(w,h),raw[i*step:(i+1)*step]);sheet.paste(im,((i%cols)*w,(i//cols)*h))
    sheet.save(id+'_check.jpg',quality=87)
    files=[id+'.mp4']+(['coverL06.jpg']+[f'{x}.wav' for x in range(1,7)] if long else ['poster'+str(int(id)-22)+'.jpg',str(int(id)-22)+'.wav'])
    print(json.dumps({fn:checksum(fn) for fn in files}),flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]:inspect(name)
