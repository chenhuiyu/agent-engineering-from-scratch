#!/bin/bash
# Assemble video-06-agent-loop.mp4 from slide-XX.png + audio-XX.mp3
# Each slide shows for exactly its narration duration; segments concatenated in order.
set -e
cd "$(dirname "$0")"
rm -f seg-*.mp4 concat.txt
total=0
for i in $(seq -w 1 24); do
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "audio-$i.mp3")
  echo "seg $i: ${dur}s"
  total=$(python3 -c "print($total + $dur)")
  ffmpeg -y -v error -loop 1 -framerate 10 -i "slide-$i.png" -i "audio-$i.mp3" \
    -t "$dur" -c:v libx264 -preset veryfast -tune stillimage -pix_fmt yuv420p -r 10 -c:a aac -b:a 128k -shortest "seg-$i.mp4"
  echo "file 'seg-$i.mp4'" >> concat.txt
done
ffmpeg -y -v error -f concat -safe 0 -i concat.txt -c copy video-06-agent-loop.mp4
echo "TOTAL audio: ${total}s"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 video-06-agent-loop.mp4
