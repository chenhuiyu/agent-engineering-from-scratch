#!/bin/bash
# Assemble video-06-agent-loop-v2.mp4 from slide2-XX.png + audio2-XX.mp3
# (v2: female voice, speed 95, subtitles burned in)
# Each slide shows for exactly its narration duration; segments concatenated.
# Step 1: per-segment encodes (no subtitles yet)
# Step 2: concat to intermediate video-06-agent-loop-v2-nosub.mp4
# Step 3: burn subtitles.srt in (video re-encode, audio copy) -> final v2 mp4
set -e
cd "$(dirname "$0")"
rm -f seg2-*.mp4 concat2.txt
total=0
for i in $(seq -w 1 24); do
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "audio2-$i.mp3")
  echo "seg2 $i: ${dur}s"
  total=$(python3 -c "print($total + $dur)")
  ffmpeg -y -v error -loop 1 -framerate 10 -i "slide2-$i.png" -i "audio2-$i.mp3" \
    -t "$dur" -c:v libx264 -preset veryfast -tune stillimage -pix_fmt yuv420p -r 10 -c:a aac -b:a 128k -shortest "seg2-$i.mp4"
  echo "file 'seg2-$i.mp4'" >> concat2.txt
done
ffmpeg -y -v error -f concat -safe 0 -i concat2.txt -c copy video-06-agent-loop-v2-nosub.mp4
echo "TOTAL audio: ${total}s"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 video-06-agent-loop-v2-nosub.mp4
