"""Draws the sample screen picture (480 x 320 at 2x) used on the display in the render: out/scene/ui.png. The tiles are an illustration, not a screenshot of the firmware."""
import os
from PIL import Image, ImageDraw, ImageFont
O=os.environ.get('BV_SCENE','out/scene'); os.makedirs(O,exist_ok=True)
W,H=960,640
im=Image.new('RGB',(W,H),'#0f1318'); d=ImageDraw.Draw(im)
try:
    F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s); f=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
except Exception: F=f=lambda s: ImageFont.load_default()
d.text((40,28),'Filament Selector',font=F(40),fill='#e8edf2'); d.text((40,82),'Tap a slot, then scan the spool',font=f(26),fill='#8b97a4')
cols=[('#15171a','Black','PLA Pro',82),('#f2f2ee','White','PLA Pro',55),('#2f6fd0','Blue','PLA Pro',34),('#4a4e54','Dark gray','PETG',91)]
x0,y0,w,h,g=40,150,200,380,26
for i,(c,n,m,p) in enumerate(cols):
    x=x0+i*(w+g)
    d.rounded_rectangle([x,y0,x+w,y0+h],radius=22,fill='#1a2028',outline='#2c3744',width=3)
    d.text((x+22,y0+18),f'Slot {i+1}',font=F(30),fill='#e8edf2')
    d.ellipse([x+40,y0+80,x+160,y0+200],fill=c,outline='#55606c',width=4)
    d.text((x+22,y0+222),n,font=F(30),fill='#e8edf2'); d.text((x+22,y0+264),m,font=f(26),fill='#8b97a4')
    d.rounded_rectangle([x+22,y0+318,x+w-22,y0+338],radius=10,fill='#0f1318')
    d.rounded_rectangle([x+22,y0+318,x+22+int((w-44)*p/100),y0+338],radius=10,fill='#3fb97a')
    d.text((x+22,y0+346),f'{p}% left',font=f(22),fill='#8b97a4')
d.rounded_rectangle([40,560,920,610],radius=16,fill='#16301f'); d.text((64,570),'Ready: hold a tag over the reader',font=F(28),fill='#7be0a4')
im.save(os.path.join(O,'ui.png')); print('ui ok')
