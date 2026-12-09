#!/bin/bash
# Usage: put Anaïs voice files vin/s01.wav..s50.wav (one per scene of script.py), then: bash finish.sh
set -e
cd /home/claude/attal
python3 plan_attal.py
python3 build_attal.py
python3 desc.py
T=$(python3 -c "import json;t=json.load(open('timeline.json'));print(round(t[-1]['start']+t[-1]['dur']+1.5,2))")
echo "TOTAL $T s"
rm -rf out && mkdir -p out
bash chunks.sh /home/claude/hf/attal /home/claude/attal/out/chunks $T
ffmpeg -loglevel error -y -f concat -safe 0 -i out/chunks/list.txt -c copy out/video_noaudio.mp4
python3 mixer2.py timeline.json out/mix_yt.wav
ffmpeg -loglevel error -y -i out/video_noaudio.mp4 -i out/mix_yt.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-2:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest out/Et_si_Attal_gagnait_2027.mp4
ffmpeg -loglevel error -y -i out/Et_si_Attal_gagnait_2027.mp4 -c:v libx264 -preset veryfast -b:v 1300k -maxrate 2200k -bufsize 4400k -c:a aac -b:a 128k out/upload.mp4
ls -la out/*.mp4
