def weather():
    # Rubble curb supports the deck and carries the first splash line.
    for x0,x1,y in [(-4.42,.62,-2.616),(.77,4.4,-1.819),(-4.42,4.39,2.631)]:
        n=round((x1-x0)/.68)
        for i in range(n):
            w=(x1-x0)/n
            rock('Feet_curb',x0+w*(i+.5),y,-.058,w+.06,.403,.434)
    for x,a in [(-4.365,-2.52),(4.31,-1.71)]:
        for i in range(8):rock('Feet_curb',x,a+(2.7-a)*(i+.5)/8,-.068,.33,(2.7-a)/8+.06,.49)
    # Counter-weight side and header for the workbench canopy.
    cube('Lean_string','Oak',.62,.31,2.327,.209,5.106,.241,.01)
    cube('Lean_head','Oak',.71,.29,3.252,.232,5.415,.178,.007)
    for y in [-1.857,.15,2.67]:
        cube('Lean_strut','Oak',.706,y,2.824,.151,.184,1.007,.009)
    # Scarf-plate repairs and drawbored oak pins.
    for x,y in [(-4.38,-2.64),(.62,-2.64),(4.43,-1.84)]:
        for z in [.7,1.69]:
            cube('Frame_patch','Iron',x,y,z,.278,.293,.052,.004)
            pin(x,y-.138,z)
    for s in [-1,1]:
        for i in range(5):
            x=-1.88+s*(.47+i*.526)
            z=5.34-(.47+i*.526)*.814
            tube('Cover_nails','Iron',[(x,-3.434,z),(x,-3.484,z)],.029)
    for x in [-4.211,-2.29,-.39]:
        cube('Wall_lath','Ash',x,2.796,1.493,.105,.102,2.197,.006)
    for x in [-3.13,-.63,1.6,3.48]:
        for j in range(3):cube('Wall_damp','Ash',x,2.829,.56+j*.142,2.36 if x<1 else 1.74,.069,.142,.004)
    # Lapped salvaged boards reclose a storm-damaged section.
    for j in range(5):
        h=between(.65,1.09)
        cube('Wall_mend','Ash',-4.519,-1.52+.219*j,.925+h*.5,.063,.209,h,.004)
    beam('Wall_mend','Patch',(-4.56,-1.69,1.213),(-4.56,-.465,1.385),.071,.112,.004)
    # Coil winding frame with a weighted sounding line and dyed distance bindings.
    for t in [0,1]:
        tube('Gear_lead','Iron',[(-3.25,-3.089,.15+t*.07),(-3.25,-3.09,.23+t*.07)],.066-.013*t,7)
    for i in range(5):
        tube('Gear_marker','Ochre',[(-3.333,-2.95,.65+i*.038),(-3.337,-2.95,.672+i*.038)],.032,6)
    # Cut kindling stack below bench. Weathered ends and bark coexist.
    for j in range(3):
        for i in range(7-j):
            x=2.03+(i+j*.531)*.242;y=-1.523+between(-.051,.066);z=.413+j*.199
            tube('Stores_logs','Tar',[(x,y,z),(x+.04,y+.673,z+.013)],.117,8)
            tube('Stores_ends','Patch',[(x,y-.009,z),(x,y+.019,z)],between(.078,.101),8)
    # Mesh repair stretched across the outside rail, corks lashed to its headrope.
    def knot(i,j):
        t=i/12
        return (4.676+.062*sin(t*pi)+.047*sin(j*.81),-1.73+3.96*t,
                1.516-.505*sin(pi*t)-j*.123)
    for row in range(5):
        for i in range(12):
            tube('Net_knots','Flax',[knot(i,row),knot(i+1,row+1)],.008,4)
            tube('Net_knots','Flax',[knot(i+1,row),knot(i,row+1)],.008,4)
    tube('Net_rail','Flax',[knot(i,0) for i in range(13)],.026)
    for i in range(1,12,2):
        x,y,z=knot(i,0)
        tube('Net_cork','Patch',[(x,y-.088,z),(x,y+.088,z)],.071,8)
        tube('Net_lash','Ochre',[(x,y-.02,z),(x,y+.02,z)],.075,8)
    # Turn both ends back to the posts, belay the lower corners.
    for i,y in [(0,-1.84),(12,2.68)]:
        for j in [0,5]:
            q=knot(i,j)
            tube('Net_rail','Flax',[q,(4.614,y,q[2]+.104),(4.415,y,q[2]+.11)],.021,6)
            tube('Net_peg','Oak',[(4.43,y,q[2]+.106),(4.674,y,q[2]+.106)],.038,7)
    for x,u in [(1.05,0),(2.47,1)]:
        tube('Drying_cleat','Patch',[(x,-1.84,2.387),(x,-2.092,2.453)],.042,7)
        tube('Drying_loop','Flax',[(x,-2.021,2.154),(x+(.027 if not u else -.012),-1.99+.056*sin(21*u+.09),2.147)],.019,6)
    # Storm patch on the sail. The edge follows its curved surface.
    def sail(u,v):
        return (1.04+1.43*u+.094*v*v,-2.016+.056*sin(21*u+.9*v)-.15*v*v,
                2.255-.14*sin(pi*u)-v*(1.24-.22*u+.046*sin(u*13)))
    for i in range(5):
        a=.255+i*.039
        q=[sail(a,.283),sail(a+.039,.283),sail(a+.039,.508),sail(a,.508)]
        add('Drying_mend','Ochre',q,[(0,1,2,3)])
    # Carved lip and bridge pins on the vent hood.
    for i in range(7):
        x=-2.44+i*.188
        q=[(x-.087,-3.004,3.551),(x+.087,-3.004,3.551),(x,-3.004,3.454)]
        prism('Gable_teeth','Patch',q,[(a,b+.063,c) for a,b,c in q],e=.004)
    for i in range(4):
        x=-3.48+.237*i
        beam('Roof_scarf','Ash',(x-.113,-3.37,5.34-abs(x+.0+1.88)*.814+.077),(x+.132,-3.37,5.34-abs(x+1.88)*.814+.279),.185,.035,.004)
