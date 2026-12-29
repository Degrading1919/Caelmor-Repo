# All weapons of a family in hand. From the Lowmark folder: bash research/asset_production/weapons/tools/family_hand.sh dawnmetal out.jpg [near|game] [wear] [extra flags]
F=$1; O=$2; C=${3:-near}; W=${4-$F}; shift 4 2>/dev/null
g=research/asset_production/weapons; J=(); a(){ [ -f $g/glb/${F}_$1.glb ] && J+=("$W|${F}_$1|$2|$3|$4|$5|$C"); }
a dagger "" ready_1h 0.3 -45; a sword "" ready_1h 0.3 -45; a curved_sword "" ready_1h 0.3 -45; a greatsword "" ready_great 0.3 -45; a mace "" ready_1h 0.3 -45; a warhammer "" ready_2h 0.3 -45; a battleaxe "" ready_2h 0.3 -45; a spear "" thrust 0.05 -45; a polearm "" thrust 0.05 -45; a crossbow "" ready_xbow 0.3 -45; a hatchet "" chop 0.05 -45; a pickaxe "" mine 0.05 -45
[ -f $g/glb/${F}_bow.glb ] && J+=("$W||${F}_bow|bow|0.05|-45|$C"); a staff "" ready_staff 0.3 -20
[ -f $g/glb/${F}_shield.glb ] && J+=("$W|${F}_sword|${F}_shield|block|0.4|-10|$C")
timeout 200 node $g/tools/hand.mjs $O --cols 6 "$@" "${J[@]}" 2>&1 | tail -4
