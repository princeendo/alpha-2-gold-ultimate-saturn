set -eu
mkdir -p build/EXP-0082
ffmpeg -nostdin -loglevel error -y -framerate 15625/262 -start_number "$3" \
  -i "local/evidence/EXP-0082/$1-$2/%d.png" -frames:v "$(($4-$3+1))" -an \
  -vf scale=1152:672:flags=neighbor -c:v libx264 -threads 4 -preset veryfast \
  -crf 13 -pix_fmt yuv420p -movflags +faststart "build/EXP-0082/$1.mp4"
