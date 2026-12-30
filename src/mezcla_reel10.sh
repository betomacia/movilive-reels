#!/bin/bash
# Uso: mezcla_reel10.sh imagen.mp4 voz_bobby.mp3 words.json salida.mp4 [velocidad]
# La velocidad (p. ej. 1.06) debe ser la misma con la que se escalaron los tiempos de words.json.
# Voz a los 0,5 s (tras la portada), cierre de James 0,3 s después de la voz, todo a -14 LUFS.
set -e
J="$(dirname "$0")/../audio/cierre_james_corto_v1.wav"
END=$(python3 -c "import json,sys;print(int((json.load(open(sys.argv[1]))[-1][2]+0.8)*1000))" "$3")
lufs(){ ffmpeg -hide_banner -i "$1" -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}'; }
GB=$(python3 -c "print(-14-($(lufs "$2")))"); GJ=$(python3 -c "print(-14-($(lufs "$J")))")
ffmpeg -y -v error -i "$1" -i "$2" -i "$J" -filter_complex "[1:a]atempo=${5:-1.0},aresample=48000,volume=${GB}dB,aformat=channel_layouts=stereo,adelay=500:all=1[b];[2:a]aresample=48000,volume=${GJ}dB,aformat=channel_layouts=stereo,adelay=${END}:all=1[j];[b][j]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0,apad[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$4"
echo "LUFS final: $(lufs "$4")"
