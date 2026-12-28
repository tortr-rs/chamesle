cd "$(dirname "$0")"
mkdir -p f; python3 sound.py sound.wav; nice -n 15 blender -b -P film.py -- 18:451 1920 14 > render.log 2>&1
n=$(ls f/0*.jpg | wc -l); echo "pictures: $n"; [ $n = 433 ] || { tail -5 render.log; exit 1; }
# glow, a white flash where night turns to day, the sound without its first 17 frames
nice -n 15 ffmpeg -v error -y -framerate 30 -start_number 18 -i f/%04d.jpg -ss 0.5667 -i sound.wav -filter_complex "
[0:v]format=gbrp,split=3[a][b][c];
[a]trim=end_frame=114,setpts=PTS-STARTPTS,split[n1][n2];[n2]scale=480:270,gblur=9,scale=1920:1080[ng];[n1][ng]blend=all_mode=screen:all_opacity=.75,fade=t=in:st=0:d=0.4,fade=t=out:st=3.55:d=0.25:color=white[night];
[b]trim=start_frame=114,setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.7:color=white,fade=t=out:st=10.1:d=0.5[day];[c]nullsink;
[night][day]concat=n=2:v=1,format=yuv420p[v]" -map '[v]' -map 1:a -c:v libx264 -crf 16 -preset medium -c:a aac -b:a 256k -shortest -movflags +faststart intro.mp4 && ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 intro.mp4
