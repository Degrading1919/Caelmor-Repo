"""Resample project material masters, preserving linear data and metric repeat."""
from pathlib import Path
import bpy,numpy as np
base=Path('../../../MEDIA/Materials').resolve()
out=Path('maps').resolve()
out.mkdir(exist_ok=True)
library={
 'Oak':('Structural_Timber',1024,256),
 'Ash':('Planked_Oak_Joinery_Wood_Weathered',512,256),
 'Stone':('Fieldstone_Masonry',512,512),
 'Lime':('Lime_Plaster_Whitewash_Aged',512,512),
 'Iron':('Forged_Iron_Hardware_Weathered',256,256),
 'Reed':('Brookoak_RoofShingles_RivenBake',1024,1024),
 'Yarn':('hemp_plain_canvas',256,256),
 'Path':('Packed_Earth_Worn_Footpaths_Worn_Footpath',768,768)}
for mat,(stem,w,h) in library.items():
    folder=base/'procedurally_generated'
    for key in ['albedo','normal','rough']:
        if mat=='Yarn' and key!='albedo':continue
        path=base/'masters'/(stem+'.png') if mat=='Yarn' else folder/('Lowmark_'+stem+'_'+key+('.exr' if key=='rough' else '.png'))
        if not path.is_file():continue
        im=bpy.data.images.load(str(path))
        im.colorspace_settings.name='sRGB' if key=='albedo' else 'Non-Color'
        tw,th=w,h
        if key=='rough' or (mat in ('Lime','Iron','Stone') and key=='normal'):tw,th=w//2,h//2
        im.scale(tw,th)
        if key in ('normal','rough'):
            a=np.empty(tw*th*4,dtype='f');im.pixels.foreach_get(a);a=a.reshape((-1,4))
            if key=='normal':
                n=a[:,:3]*2-1
                a[:,:3]=.5+.5*n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),.0001)
            else:
                a[:,1]=np.clip(a[:,0],.24,.96)
                a[:,0]=1;a[:,2]=.78 if mat=='Iron' else 0
            a[:,3]=1
            bpy.data.images.remove(im)
            im=bpy.data.images.new('Packed',width=tw,height=th,alpha=False,float_buffer=False,is_data=True)
            im.pixels.foreach_set(a.ravel())
        im.filepath_raw=str(out/(mat+'_'+key+'.png'));im.file_format='PNG'
        im.save()
        bpy.data.images.remove(im)
        print('MAP',mat,key,tw,th)
