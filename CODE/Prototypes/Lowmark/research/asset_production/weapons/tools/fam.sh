# Build a family and make its board. From the weapons folder: bash tools/fam.sh dawnmetal [ids]
F=$1; W=../../../.work/weapons/fam; mkdir -p $W/$F; I=${2:-$(py -c "
import re,sys; print(','.join(re.findall(r'^def ($F\w+)\(', open('tools/families/$F.py',encoding='utf8').read(), re.M)))")}
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P tools/build.py -- --ids $I --shots $W/$F 2>&1 | grep -E "BUILT|OPEN|CROSS|Error|error|Trace|line " | cut -c1-330
py tools/board.py $W/$F $W/$F.jpg $I
