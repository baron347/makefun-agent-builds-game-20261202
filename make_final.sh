#!/bin/bash
# Add make.fun's referral end card (press pack, 16:9 transparent webm, used as-is)
# to the 14s clip, per https://make.fun/press/llms.txt recipe.
# HOLD=5: the clip's last frame is held 5s AFTER the 14s clip (total 19s) and
# the card starts at T=14, the moment the content ends: its 2.5s animation
# runs 14->16.5, then its last frame is frozen to 19s, so the typed code
# stays visible ~3.6s (from 15.433s to 19s).
# (The stock recipe ties card start to the hold; here they are decoupled so
# the code holds longer. Card file itself is used exactly as downloaded.)
# Usage: ./make_final.sh [clip.mp4] [out.mp4]
set -euo pipefail
CLIP="${1:-clip.mp4}"
OUT="${2:-video.mp4}"
CODE="na41kg1z"
FONT="JetBrainsMono-Bold.ttf"
CARD="card-16x9.webm"
W=1920 H=1080 LEN=2.5 REST=1.433 CX=432 CY=694 CW=5 CH=77 MID=733 SIZE=62
HOLD=5
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$CLIP")
T="$D"
ffmpeg -y -v error -i "$CLIP" -c:v libvpx-vp9 -i "$CARD" -filter_complex "
[0:v]scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=$HOLD,format=yuva420p,split[clip][soft];
[soft]gblur=sigma=28,eq=saturation=0.35,fade=t=in:st=$T:d=0.8:alpha=1[soft];
[clip][soft]overlay[bg];
[1:v]format=yuva420p,setpts=PTS-STARTPTS+$T/TB,tpad=stop_mode=clone:stop_duration=2.5[card];
[bg][card]overlay=eof_action=pass,
drawbox=x=$CX-2:y=$CY-2:w=$CW+4:h=$CH+4:color=white:t=fill:enable='gte(t,$T+$REST)',
drawtext=fontfile=$FONT:text=$CODE:fontsize=$SIZE:fontcolor=0x191419:x=$CX:y=$MID-(ascent-descent)/2:enable='gte(t,$T+$REST)'[v]" \
  -map '[v]' -map '0:a?' -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac \
  -af "apad,atrim=0:19" -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 "$OUT"
