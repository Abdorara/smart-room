from PIL import Image,ImageDraw,ImageFont
import sys
F=sys.argv[1]
def steps(d,x,y,s,c): # the mark: three stairs, the line of the side panel
    d.polygon([(x,y+3*s),(x,y+2*s),(x+s,y+2*s),(x+s,y+s),(x+2*s,y+s),(x+2*s,y),(x+3.4*s,y),(x+3.4*s,y+3*s)],fill=c)
W,H=640,450; im=Image.new('RGB',(W,H),'#1430ff'); d=ImageDraw.Draw(im); f=ImageFont.truetype(F,112); w=d.textlength('Khatwa',font=f); steps(d,W/2-68,52,40,'#ffffff'); d.text(((W-w)/2,205),'Khatwa',font=f,fill='#ffffff'); d.rectangle((14,14,W-15,H-15),outline='#8fa0ff',width=5)
f2=ImageFont.truetype(F,46); t='No. 01'; d.text(((W-d.textlength(t,font=f2))/2,350),t,font=f2,fill='#ffffff'); im.transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_TOP_BOTTOM).save('tex/label.png')
W,H=1450,550; im=Image.new('RGB',(W,H),'#1430ff'); d=ImageDraw.Draw(im); f=ImageFont.truetype(F,150); d.text((150,H/2),'Khatwa',font=f,fill='#ffffff',anchor='lm'); im.save('tex/insole.png')
