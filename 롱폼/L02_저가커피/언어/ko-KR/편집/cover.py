"""Export the title card from a shot used in the episode."""
import sys
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
import graphics as art

def export(assets):
    art.FONTS=assets
    frame=subprocess.check_output(['ffmpeg','-v','error','-ss','2.47','-i',str(assets/'3582.mp4'),
          '-vf','scale=1920:1080','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
    poster=Image.frombytes('RGB',art.SIZE,frame)
    panel=Image.new('RGBA',art.SIZE,(15,18,19,0))
    d=ImageDraw.Draw(panel)
    for x in range(1920):
        opacity=round(241*(1-min(1,(x/1215)**3)))
        d.line((x,0,x,1079),fill=(10,15,15,opacity))
    poster.paste(panel,mask=panel.getchannel('A'))
    d=ImageDraw.Draw(poster)
    art.rectangle(d,(62,114,426,194),art.YELLOW,8)
    art.label(d,244,153,'1,500원 커피',50,art.INK,'mm')
    for title,top,sz,color in [('딱 20잔 더 팔고',302,113,art.WHITE),('이익이 3배?',455,145,art.YELLOW)]:
        art.label(d,59,top+5,title,sz,art.INK,limit=704)
        art.label(d,56,top,title,sz,color,limit=704)
    art.label(d,66,600,'요즘왜떠   /   가상 매장 실험',30,art.WHITE)
    poster.save(Path(__file__).resolve().parents[1]/'미리보기/L02_Coffee_cover.jpg',quality=93,subsampling=0)

if __name__=='__main__':
    export(Path(sys.argv[1]))
