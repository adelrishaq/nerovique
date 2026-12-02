# usage: sheet.sh <framesdir> <out.jpg>  (1 fps sheet, 8 cols)
ffmpeg -loglevel error -y -pattern_type glob -i "$1/*.jpg" -vf "scale=270:480,tile=8x3:padding=4" -frames:v 1 "$2"
