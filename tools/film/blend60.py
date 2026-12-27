# two neighbours of the 60 pictures a second become one of 30: soft movement
import cv2,subprocess,sys
d,n,out,wav,sec,vol=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5],sys.argv[6]
f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-af',f'volume={vol}dB','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-b:v','10M','-maxrate','12M','-bufsize','20M','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-aac_coder','fast','-movflags','+faststart','-t',sec,out],stdin=subprocess.PIPE)
for i in range(0,n,2):
    a,b=[cv2.imread(f'{d}/{k:04d}.jpg')[:1920,:1080] for k in(i,i+1)]; f.stdin.write(cv2.cvtColor(cv2.addWeighted(a,.5,b,.5,0),cv2.COLOR_BGR2RGB).tobytes())
f.stdin.close(); f.wait()
