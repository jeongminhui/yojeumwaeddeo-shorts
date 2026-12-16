"""v4 전용 표지. 영상과 같은 그림 도구로 1280x720을 그린다."""
import movie4 as m, ink6 as k
from PIL import Image, ImageDraw
k.T = m.T = 1.3; k.S = 2; k.M = (0, 0, 2, 0); k.img = Image.new('RGB', (1920, 1080), k.P); k.d = ImageDraw.Draw(k.img)
m.rays(1.3, '#fff0c4', '#ffe08a', 330, 300, 18)
m.deop(330, 230, 1.55, 'panic', 'hold', 0, 4)
m.cup(330, 315, 1.35, 'panic')
m.sweat(450, 110, 1.8); m.sweat(205, 140, 1.4)
m.pricetag(720, 360, 1.4, '1,100원', m.R, -8, m.W, 200)

m.stickertag(835, 300, 1.0, '+100', -10)
m.txt(730, 120, '다이소엔 왜', 62, m.I, 420, False, 6, m.W)
m.txt(730, 205, '1,100원이 없을까?', 70, m.berry, 430, False, 7, m.W)
m.box(560, 448, 300, 54, m.navy, 18, 0); m.label(710, 475, '유리컵 하나의 가격 계산', m.W, 26, 280)
k.img.resize((1280, 720), Image.Resampling.LANCZOS).save('../../미리보기/thumbnail_v4.jpg', quality=92)
