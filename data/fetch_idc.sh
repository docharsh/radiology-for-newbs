#!/usr/bin/env bash
# Usage: fetch_idc.sh <crdc_series_uuid> <dest folder>   Downloads one DICOM series from the public IDC bucket.
set -e; B=https://idc-open-data.s3.amazonaws.com; mkdir -p "$2"; T=""; : > "$2/.keys"
while :; do
  X=$(curl -sSf --retry 4 "$B/?list-type=2&prefix=$1/$T")
  echo "$X" | grep -o '<Key>[^<]*\.dcm</Key>' | sed 's/<[^>]*>//g' >> "$2/.keys"
  N=$(echo "$X" | grep -o '<NextContinuationToken>[^<]*' | sed 's/.*>//' || true)
  [ -z "$N" ] && break
  T="&continuation-token=$(python -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe=""))' "$N")"
done
awk -v b="$B" -v d="$2" '{n=split($0,a,"/"); printf "url = \"%s/%s\"\noutput = \"%s/%s\"\n",b,$0,d,a[n]}' "$2/.keys" > "$2/.cfg"
curl -sSf --retry 4 --parallel --parallel-max 16 -K "$2/.cfg"
echo "$1: $(wc -l < "$2/.keys") listed, $(ls "$2"/*.dcm | wc -l) saved, $(du -sm "$2" | cut -f1) MB"; rm "$2/.cfg" "$2/.keys"
