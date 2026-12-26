# Paint, reduce and export items with approach B. bash textures/tools/run.sh <work folder> <master size> <runtime long side> <ids...>   (JOBS=3 at once, KEEP=1024 px map stored beside the runtime one)
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; W=$1; S=$2; R=$3; shift 3; mkdir -p "$W"; H=textures/tools
one() { i=$1
 "$B" -b --factory-startup -P $H/prep.py -- "$W" $S $i > "$W/$i.log" 2>&1 && py $H/paint.py "$W" $i B > "$W/$i.p.log" 2>&1 && py $H/reduce.py "$W" $i B && "$B" -b --factory-startup -P $H/export.py -- "$W" textures $i B $R ${KEEP:-1024} > "$W/$i.x.log" 2>&1
 [ -n "$BUFFERS" ] || rm -f "$W/$i.npz" "$W/${i}_B_normal.png" "$W/${i}_B_orm.png"      # about 200 MB an item at 2048 px; BUFFERS=1 keeps them
 grep -h "PREP\|EXPORT\|Error" "$W/$i.log" "$W/$i.p.log" "$W/$i.x.log" | cut -c1-230; tail -qn1 "$W/$i.p.log"; }
n=0; for i in "$@"; do one $i & n=$((n+1)); [ $n -ge ${JOBS:-3} ] && wait -n; done; wait
