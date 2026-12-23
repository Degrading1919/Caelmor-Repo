"""Local art and collision overlays. Brook coordinates are metres east and south of (2680,203)."""
from pathlib import Path
import math,json
W=Path('.work')
W.mkdir(exist_ok=True)
data=json.loads(Path('../../Scripts/terrain_generation/lowmark_controls.json').read_text(encoding='utf-8-sig'))
source=next(r for r in data['routes'] if r['id']=='brookhollow_to_landing')
def transform(e,n):return [round((e-2342+n-282)/math.sqrt(2),4),round((e-2342-n+282)/math.sqrt(2),4)]
road=[transform(x*3456,y*3072) for x,y in source['points'][::-1]]
route=[[4,6],[4,27],[-5,39],*road[1:]]
# Preserve the riverbank staging and use the mapped centreline beyond the surveyed approach conflict.
size=dict(shelter=(14,10),glass=(9,8),lamb=(13,10),mender=(9,8),home=(8,7),trade=(11,8))
# type, centre, quarter turns about Y. Working facades face +v at 0.
parcels=[
 ('shelter',0,-10,0),('glass',-16,-9,0),('mender',15,-9,0),
 ('trade',-30,-7,0),('home',-43,-4,0),('home',-54,-2,0),
 ('home',-66,0,0),('trade',-80,1,0),('home',28,-10,0),('trade',41,-9,0),
 ('trade',-19,12,2),('home',-33,14,2),('home',-45,17,2),('home',-60,19,2),
 ('home',18,10,2),('trade',31,11,2),('home',47,12,2),
 ('home',-10,26,1),('home',11,25,-1),('home',-24,28,0),('home',28,26,0),
 ('lamb',-13,46,0),('trade',11,45,0),('home',-31,47,0),('home',-44,48,0),
 ('home',26,45,0),('home',40,46,0),('home',55,45,0),
 ('home',-38,-25,0),('home',-22,-27,0),('home',-9,-31,0),('home',6,-29,0),
 ('home',19,-28,0),('home',32,-29,0),('home',48,-27,0),('home',-57,-29,0)]
buildings=[]
blocks=[[-16,63,5,.92],[-28,65,4.6,.96],[11,63,4.7,.92]]
for i,(kind,x,z,r) in enumerate(parcels):
    w,d=size[kind]
    if r%2:w,d=d,w
    buildings.append([kind,x,z,r,w/2,d/2,101+i])
    blocks.append([x,z,w/2+.46,d/2+.46])
blocks.extend([[2.5,-4,1.2,1.2],[-13,51,6.5,1.8]])
targets=dict(shelter=(0,-2),nan=(-1,-3.4),hearth=(2.4,-2.3),loft_crates=(-6,-3),flood_wall=(-4.8,-4),wet_wood=(5,-3),stores=(6,-2),water_step=(0,3),
    household1=(-7,2),household2=(-4,4),household3=(3,4),household4=(6,3),crew=(8,2),family=(9,3),
    feeding_traces=(26,60),cover=(28,62),sentinel=(33,63),flock_far=(38,65),recovery=(35,66),nesting=(48,64),stakes=(45,64),deep_water=(40,67),
    lanes_clearing=(8,0),extra_night=(7,1),all_fed=(7,0),shelter_post1=(-6,-4),shelter_post2=(6,-4),shelter_post3=(-7,1),shelter_post4=(7,1),
    nest_north=(48,61),nest_east=(51,64),nest_south=(48,67),nest_west=(45,64))
markers={'fk_'+k:v for k,v in targets.items()}
markers.update(FK_goose1=(43,60),FK_goose2=(46,59),FK_leech=(39,66))
# Stage the households and working population separately.
people=[(-15,-3),(-12,-2),(-18,-2),(-21,2),(-28,0),(-33,1),(-46,5),(-51,11),(-39,6),(-59,9),(-70,12),
 (12,-2),(16,-3),(18,1),(23,2),(25,-3),(30,4),(38,1),(-11,5),(-9,3),(1,6),(7,7),(-3,11),(4,15),
 (2,22),(-4,30),(5,34),(-2,40),(-4,47),(6,50),(-10,54),(-16,55),(-22,54),(-26,55),(-34,57),
 (-3,60),(3,63),(-2,73),(2,79),(10,60),(14,57),(19,55),(25,56),(32,54),(41,56)]
def write():
    import numpy as np
    grid=np.load('../../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy')
    assert grid.shape==(385,433)
    grid[0:68,268:369].astype('<f4').tofile(W/'vale.bin')
    plan=dict(road=road,route=route,buildings=buildings,people=people,blocks=blocks,markers=markers)
    (W/'plan.js').write_text("export default "+json.dumps(plan,separators=(',',':')),encoding='utf8')
    (W/'plan.tsv').write_text(''.join(' '.join(map(str,[k,*v]))+'\n' for k,v in [('path',p) for p in route]+[('block',p) for p in blocks]+list(markers.items())),encoding='utf8')
    print('Road',road,'source',sum(map(math.dist,road,road[1:])),'trial',sum(map(math.dist,route,route[1:])))
