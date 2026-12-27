# enc.sh list.txt mix.wav out.mp4 seconds
ffmpeg -y -v error -f concat -i $1 -i $2 -map 0:v -map 1:a -af "volume=${5:-0}dB" -c:v libx264 -preset medium -b:v 10M -maxrate 12M -bufsize 20M -pix_fmt yuv420p -g 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -aac_coder fast -movflags +faststart -t $4 $3
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $3; ls -la $3; ffmpeg -nostats -hide_banner -i $3 -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"
