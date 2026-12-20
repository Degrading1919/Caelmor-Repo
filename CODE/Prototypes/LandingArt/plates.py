"""Label unretouched renders from the trial. Run from LandingArt with Pillow on Windows."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
folder=Path('Views')
folder.mkdir(exist_ok=True)
faces=['georgiab','segoeuib','segoeui']
def font(i,n):
    return ImageFont.truetype('C:/Windows/Fonts/'+faces[i]+'.ttf',n)
def plate(file,title,labels,rows):
    w=928
    h=w*9//16
    paper=Image.new('RGB',(2*w+88,158+(h+61)*len(rows)),'#1c2426')
    d=ImageDraw.Draw(paper)
    d.text((32,23),'WHISPERFLOW LANDING     /     D      +      CREW SHELTER     /     '+file.upper(),font=font(1,20),fill='#e4bc86')
    d.text((31,57),title,font=font(0,39),fill='#f6f2da')
    for i,label in enumerate(labels):
        d.text((32+i*(w+24),116),label,font=font(1,22),fill='#c0dada')
    for j,(a,b,notes) in enumerate(rows):
        for i,name in enumerate([a,b]):
            x,y=32+i*(w+24),154+j*(h+61)
            with Image.open('.work/'+name+'.png') as im:
                paper.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
            d.text((x,y+h+9),notes if type(notes)==str else notes[i],font=font(2,21),fill='#f5e8d5')
    paper.save(folder/(file+'.jpg'),quality=93,subsampling=0)
def pair(view,note):
    return ('A_export_'+view,'B_export_'+view,note)
methods=('A    /    Blender','B    /    Three.js + Blender')
plate('Approach','The crew’s shelter and outdoor hearth',methods,[
 pair('hero','Overview   /   12.55 m   ·   24° pitch'),
 pair('play','Approach   /   7.5 m   ·   32° pitch   ·   58° vertical field of view'),
 pair('max','Same focus   /   12 m   ·   32° pitch')])
plate('Work','Where the river crew left off',methods,[
 pair('line','Weighted sounding line   /   3 m'),pair('bench','Mended sail and kindling   /   3 m'),
 pair('cook','Separate hearth asset   /   2.7 m')])
plate('Fabric','The less visible sides',methods,[
 pair('east','Repair net   /   6 m'),pair('rear','Windward wall   /   12 m'),pair('roof','Ridge, verge and shake courses   /   4.8 m'),pair('west','Repaired boards   /   10.7 m')])
plate('Revision','Shift the ramp and open the working bay',('Original entrance','Revised entrance'),[
 ('oldA_door','A_export_door',('A    /    1.716 m clear','A    /    2.196 m clear')),
 ('oldB_door','B_export_door',('B    /    1.723 m clear','B    /    2.203 m clear'))])
plate('Controls','The Director’s local working files',('Covered grain holding shed   /   Joined','Carter’s Rest Hut   /   Shell'),[
 ('A_ref_wide','B_ref_wide','Wide   /   23 m   ·   unchanged source scale'),
 ('A_ref_play','B_ref_play','Approach   /   7.5 m   ·   same focus relative to bounds center')])
plate('Browser','GLBs loaded directly in Edge',methods,[
 ('A_browser','B_browser','Three.js   /   7.5 m   ·   no ground, shadow pass or color grading')])
import json
plot=Image.new('RGB',(1490,901),'#1c2426')
d=ImageDraw.Draw(plot)
d.text((44,21),'Entrance test   /   Plan view, north up',fill='#f5e8d5',font=font(0,36))
d.text((44,81),'Sampled at 0.1 m     •     Green ground     •     Tan deck and ramp     •     Dark cells excluded     •     Gold route',font=font(2,23),fill='#c0dada')
for i,key in enumerate('AB'):
    x0=380+i*725
    field,route=json.loads(Path('.work/grid'+key+'.json').read_text())
    d.text((x0-332,133),methods[i],fill='#f5e8d5',font=font(1,23))
    for x,y,z in field:
        a=x0+x*6;b=394-y*6
        d.rectangle((a-3,b-3,a+2,b+2),fill='#506962' if z<-.1 or (z<0 and y>-29) else '#a18062')
    points=[(x0+x*6,394-y*6) for x,y in route]
    d.line(points,fill='#372f21',width=11)
    d.line(points,fill='#ffd369',width=6)
    for a,b in (points[0],points[-1]):
        d.ellipse((a-8,b-8,a+8,b+8),fill='#fff6dd')
    d.text((x0+120,695),'Fire',fill='#f5e8d5',font=font(1,17),anchor='mm')
    d.text((x0-332,835),'9.33 m   /   0.31 m radius   /   1.82 m headroom',fill='#f5e8d5',font=font(2,21))
plot.save(folder/'Route.png')
for key in 'AB':
    Image.open('.work/'+key+'_export_hero.png').convert('RGB').save(folder/('Crew_'+key+'.jpg'),quality=96,subsampling=0)
