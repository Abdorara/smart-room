from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.open('/home/claude/work/sn/poster.png').convert('RGB'); d=ImageDraw.Draw(im); f=ImageFont.truetype('/home/claude/work/sn/rakkas-latin.ttf',168); g=ImageFont.truetype('/home/claude/work/sn/zain-800.ttf',64)
t='Honey or sugar?'; w=d.textlength(t,font=f); d.text((168,2700-168),t,font=f,fill='white',anchor='ls'); s='Comment A or B'; d.text((2160-168,2700-172),s,font=g,fill='white',anchor='rs'); print(w)
im.save('/home/claude/work/sn/sniwa-boxes.jpg',quality=93,subsampling=0); im.resize((900,1125),Image.LANCZOS).save('/home/claude/work/sn/pp.jpg',quality=88)
