import sys,os,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
def words():
    f=ImageFont.truetype('fonts/bs900.ttf',100); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); t='12 PARTS FALL. ONE SNEAKER LANDS.'; s=100
    while d.textlength(t,font=f)>964: s-=1; f=ImageFont.truetype('fonts/bs900.ttf',s)
    d.text((W/2,322),t,font=f,fill=255,anchor='ms'); print('size',s); return np.asarray(im,float)[...,None]/255
M=words(); C=np.array([0x30,0x10,0x0c],float)
def comp(f,d,out): a=cv2.imread(f'{d}/f{f:04d}.png').astype(np.float32); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); a=a*(1-M)+C*M; cv2.imwrite(out,np.clip(a,0,255).astype(np.uint8))
if __name__=='__main__':
    if sys.argv[1]=='all':
        os.makedirs('fin2',exist_ok=True)
        for f in range(256): comp(f,'fr2',f'fin2/{f:04d}.png')
    else:
        fr=[int(x) for x in sys.argv[1].split(',')]; im=Image.new('RGB',(360*len(fr),640))
        for i,f in enumerate(fr): comp(f,'fr2','/tmp/_o2.png'); im.paste(Image.open('/tmp/_o2.png').convert('RGB').resize((360,640),Image.LANCZOS),(360*i,0))
        im.save('t/k2.jpg',quality=88)
