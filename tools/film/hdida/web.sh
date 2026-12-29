for k in p2 p20 p25 p15 p10 p5; do
 python3 - "$k" <<'P'
import sys; from PIL import Image; k=sys.argv[1]
for suf,n in (('',1024),('-p',512)):
    for m,q in (('c',84),('n',86),('r',60)):
        im=Image.open(f'tex/{k}-{m}.png').convert('RGB'); s=n if m!='r' else n//2; im.resize((s,s),Image.LANCZOS).save(f'site/hdida/{k}-{m}{suf}.webp',quality=q,method=6)
P
done; ls -la site/hdida | awk '{s+=$5} END {print s}'
