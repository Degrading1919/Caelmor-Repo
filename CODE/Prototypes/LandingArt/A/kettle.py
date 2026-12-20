# Blackened cauldron over a dry hearth. Z=0 is the building site datum.
from math import pi,sin,cos
def rim(rad,z):
    return [(rad*cos(i*pi/8),rad*sin(i*pi/8),z) for i in range(16)]
profile=[(.088,.335),(.244,.398),(.29,.552),(.223,.711),(.255,.745),(.25,.786),(.207,.78),(.198,.713),(.252,.542),(.218,.417),(.08,.373)]
faces=[(i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j) for i in range(10) for j in range(16)]
faces.extend([tuple(range(16)),tuple(range(160,176))])
add('Kettle_belly','Iron',[v for p in profile for v in rim(*p)],faces)
for i in range(3):
    a=pi/2+i*pi*2/3
    tube('Kettle_legs','Oak',[(d*cos(a),d*sin(a),h) for d,h in [(.816,-.157),(.396,.831),(.061,1.613),(-.091,between(1.93,2.14))]],.046,8)
for i in range(5):loop('Kettle_hitch','Flax',0,0,1.565+.038*i,.136-.008*i,.136-.008*i,.019,True)
for i in range(6):
    a=i*pi/2
    tube('Kettle_chain','Iron',[(.034*cos(j*pi/5)*cos(a),.034*cos(j*pi/5)*sin(a),1.211+.07*i+.059*sin(j*pi/5)) for j in range(11)],.009,5)
tube('Kettle_bail','Iron',[(.293*cos(i*pi/14),0,.659+.515*sin(i*pi/14)) for i in range(15)],.015)
for i in [-1,1]:loop('Kettle_ears','Iron',.265*i,0,.664,.055,.047,.017)
for j in range(11):
    a=j*2*pi/11
    rock('Kettle_hearth',.566*cos(a),.566*sin(a),-.053,.32,.328,between(.21,.334))
tube('Kettle_bed','Char',[(0,0,-.135),(0,0,-.05)],.435,13)
for j in range(8):
    a=((j//3)%2)*pi/2+between(-.231,.231)
    b=(j%3-1)*.133;z=-.016+(j//3)*.101
    tube('Kettle_embers','Char',[(d*cos(a)-b*sin(a),d*sin(a)+b*cos(a),z+dh) for d,dh in [(-.31,0),(.33,.02)]],.061,7)
tube('Kettle_lid','Tar',[(0,0,.574),(0,0,.588)],.228,16)
