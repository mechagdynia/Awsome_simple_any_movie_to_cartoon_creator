#!/usr/bin/env bash
# Split a two-view character sheet with an evenly colored backdrop.
set -euo pipefail

if (( $# < 2 || $# > 4 )); then
    printf 'Usage: bash %s SHEET.png OUTPUT_PREFIX [HEX_BACKGROUND] [EDGE_TRIM_PX]\n' "$0" >&2
    exit 2
fi

sheet=$1
prefix=$2
key=${3:-d0d0cf}
trim=${4:-0}
if [[ ! $key =~ ^[[:xdigit:]]{6}$ ]]; then
    printf 'Background must be a six-digit RGB color.\n' >&2
    exit 2
fi
if [[ ! $trim =~ ^[0-6]$ ]]; then
    printf 'Edge trim must be between zero and six pixels.\n' >&2
    exit 2
fi

front=${prefix}_front.png
profile=${prefix}_profile.png
if [[ -e $front || -e $profile ]]; then
    printf 'Output already exists. Choose a new prefix.\n' >&2
    exit 2
fi

# Flood-fill the backdrop from the frame edge to retain similarly colored enclosed details.
trim_filters=''
for (( i = 0; i < trim; i++ )); do
    trim_filters+=',erosion'
done
ffmpeg -nostdin -hide_banner -loglevel error -n -i "$sheet" \
    -filter_complex "[0:v]format=rgba,split[rgb][key];[key]colorkey=0x${key}:0.065:0.035,alphaextract,lut=y='if(lt(val,128),0,255)',floodfill=s0=0:d0=128,lut=y='if(eq(val,128),0,255)'${trim_filters}[alpha];[rgb][alpha]alphamerge,split=2[a][b];[a]crop=iw/2:ih:0:0[front];[b]crop=iw/2:ih:iw/2:0[profile]" \
    -map '[front]' -frames:v 1 "$front" \
    -map '[profile]' -frames:v 1 "$profile"
