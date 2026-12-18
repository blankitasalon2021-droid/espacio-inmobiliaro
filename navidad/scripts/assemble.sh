#!/bin/bash
# Montaje final: video + música a -14 LUFS, H.264 + AAC, listo para Reels/TikTok/Stories.
# Uso (desde navidad/): bash scripts/assemble.sh
set -e
python3 scripts/music.py audio/musica_navidad.wav
python3 scripts/render.py /tmp/navidad_noaudio.mp4
ffmpeg -v error -y -i /tmp/navidad_noaudio.mp4 -i audio/musica_navidad.wav \
  -af "loudnorm=I=-14:TP=-1:LRA=11" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  EspacioInmobiliario_Navidad2026.mp4
