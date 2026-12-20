"""Render evidence layout. Reuses captured frames, no relighting or retouching."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
out=Path('Views')
out.mkdir(exist_ok=True)
inputs=Path('.work')
def sheet(key,title,rows):
    w=848
    h=w*9//16
    im=Image.new('RGB',(2*w+84,140+(h+64)*len(rows)),'#172324')
    d=ImageDraw.Draw(im)
    def font(file,size):
        return ImageFont.truetype('C:/Windows/Fonts/'+file+'.ttf',size)
    d.text((33,24),'CAELMOR    /    LOWMARK VALE     •     WHISPERFLOW LANDING                                      '+key.upper(),fill='#dbb87c',font=font('segoeuib',20))
    d.text((31,60),title,fill='#f9ead0',font=font('georgiab',38))
    for j,row in enumerate(rows):
        for i,(path,caption) in enumerate(row):
            x=30+i*(w+24)
            y=133+j*(h+64)
            im.paste(Image.open(inputs/(path+'.jpg')).resize((w,h),Image.Resampling.LANCZOS),(x,y))
            d.text((x,y+h+8),caption,font=font('segoeui',21),fill='#d8dfdc')
    im.save(out/(key+'.jpg'),quality=93,subsampling=0)
def pair(a,b,c,d):
    return [(a,c),(b,d)]
sheet('Passes','First construction and final approach',[
 pair('testwide','lastwide','01    /    First assembly. Empty road shoulders, exposed hull.','04    /    Loaded ferry, bank cover and settlement light. Closer framing.'),
 pair('test0','last0','01    /    Original ruts and abrupt grass transitions.','04    /    Same 7.5 m view. Mud, scattered debris, damp hollows.'),
 pair('test4','last4','01    /    Water visible in the boat. Identical cargo blocks.','04    /    Same lens. Hold decking, rope, crates and covered goods.')])
sheet('Clues','What happened at the crossing?',[
 pair('newE0','newE3','The posted order obscures the river closure.','Five low cuts, one new timber. The dark foot still needs close reading.'),
 pair('newE2','newE5','A drying line and an injured crewman by the fire.','The broken pier lies downstream of the landing.'),
 pair('newE8','newE9','A nest just off the upstream path.','Empty socket and a pale edge below the waterline.')])
sheet('Walk','A working riverbank from the player camera',[
 pair('last1','last2','The queue beside the chalk game.','Split wood and a patched sail at the crew fire.'),
 pair('last6','last10','Tall open grain bays above the bank.','The approach from the Brookhollow road.'),
 pair('last5','last8','The wreck and the old piers.','The reed walk and the geese.')])
sheet('Camera','Readable at a distance?',[
 pair('last0','max','Crossing   /   7.5 m   ·   pitch 32°   ·   vertical FOV 58°','Crossing   /   12 m   ·   same yaw, pitch and focus'),
 pair('newE1','newE4','Inspection   /   The grain team','Inspection   /   The loaded ferry')])
