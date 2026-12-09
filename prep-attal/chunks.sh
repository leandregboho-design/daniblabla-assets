#!/bin/bash
# usage: chunks.sh projdir outdir total_seconds
P=$1; O=$2; T=$3; mkdir -p $O; cd $P
s=0; i=0
while (( $(echo "$s < $T" | bc) )); do
  e=$(echo "$s+60" | bc); if (( $(echo "$e > $T" | bc) )); then e=$T; fi
  f=$(printf "%s/c%02d.mp4" $O $i)
  if [ ! -s "$f" ]; then
    npx --yes hyperframes@0.9.83 render . --start=$s --end=$e -o $O/tmp_c.mp4 --quiet > $O/log_$i.txt 2>&1 && mv $O/tmp_c.mp4 $f
  fi
  s=$e; i=$((i+1))
done
ls $O/c*.mp4 | sed "s#.*#file '&'#" > $O/list.txt
echo DONE > $O/done
