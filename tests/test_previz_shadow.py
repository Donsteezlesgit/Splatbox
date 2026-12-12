"""V061: shadows fall AWAY from their light. A red box in a room, looked at from above; the shadow must sit on the side opposite the light."""
from harness import *
W,H=480,480
READ="""(function(c,w,h){var x=document.createElement('canvas');x.width=w;x.height=h;var g=x.getContext('2d');g.drawImage(c,0,0,w,h);return Array.from(g.getImageData(0,0,w,h).data)})"""
def analyse(px):
    """centroid of the red box and of the dark floor patch next to it (screen pixels)"""
    box=[];floor=[]
    for y in range(H):
        for x in range(W):
            i=(y*W+x)*4;r,g,b=px[i],px[i+1],px[i+2]
            if r>25 and r>1.8*g and r>1.8*b: box.append((x,y))
            elif abs(r-g)<25 and abs(g-b)<30: floor.append((x,y,(r+g+b)/3))
    lit=sorted(f[2] for f in floor)[int(len(floor)*0.7)] if floor else 0
    bc=(sum(p[0] for p in box)/len(box),sum(p[1] for p in box)/len(box)) if box else (0,0)
    dark=[(x,y) for x,y,v in floor if v<lit*0.72 and abs(x-bc[0])<150 and abs(y-bc[1])<150]
    c=lambda a:(sum(p[0] for p in a)/len(a),sum(p[1] for p in a)/len(a)) if a else None
    return c(box),c(dark),len(dark)
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1100,"height":760}); pg=await ctx.new_page()
    t=T(pg,"previz-shadow"); ok=t.ok; t.ctx=ctx
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    await t.ev("""(function(){S.amb=0.15;
      addPrim('room');var r=OBJS[OBJS.length-1];r.prim.w=10;r.prim.h=4;r.prim.d=10;r.prim.color='#aaaaaa';rebuildPrim(r);r.pos=[0,2,0];
      var b=addPrim('box');b.prim.w=1;b.prim.h=1;b.prim.d=1;b.prim.color='#d02020';rebuildPrim(b);b.pos=[0,0.5,0];
      addCamera();var c=ACAM;c.pos=[0,3.6,0];c.R=rFromEuler(-90,0,0);c.fov=60;c.fdist=3;
      closeTool();enterThru(ACAM);0})()""")
    async def shot():
        await t.ev(f"rBegin({W},{H},false);draw(null);0")
        px=await pg.evaluate("("+READ+f")(document.getElementById('gl'),{W},{H})")
        await t.ev("rEnd();0"); return px
    async def setlight(kind,pos,toward,shadow,intens):
        await t.ev("""(function(){OBJS=OBJS.filter(function(o){return !isLight(o)});var l=addLight(%r);l.inten=%s;
          if(l.kind==='sun'){l.R=rotFromTo([0,1,0],%s)}else{l.pos=%s;l.R=rotFromTo([0,1,0],[-(%s)[0],-(%s)[1],-(%s)[2]])}
          l.lx={shadow:%d,range:0,cone:80};dirty=true;0})()"""%(kind,intens,toward,pos,toward,toward,toward,shadow))
        await t.wait(300)
    # sun from +x (and up): shadow must fall toward -x (left on screen, since the camera's right is +x)
    await setlight("sun","[0,0,0]","[1,1,0]",1,1.2)
    box,dark,n=analyse(await shot())
    ok("sun from +x: box and a shadow are both found",box is not None and dark is not None and n>200,(box,dark,n))
    ok("sun from +x: the shadow is on the -x side of the box",dark is not None and dark[0]<box[0]-8,(box,dark))
    ok("sun from +x: it is level with the box, not above or below",dark is not None and abs(dark[1]-box[1])<25,(box,dark))
    # sun from -z: shadow toward +z; camera looks down with up = -z, so +z is DOWN the picture
    await setlight("sun","[0,0,0]","[0,1,-1]",1,1.2)
    box,dark,n=analyse(await shot())
    ok("sun from -z: the shadow is on the +z side",dark is not None and abs(dark[0]-box[0])<25 and dark[1]>box[1]+8,(box,dark))
    # same sun, shadows off: no shadow patch
    await setlight("sun","[0,0,0]","[1,1,0]",0,1.2)
    box,dark,n=analyse(await shot())
    ok("shadows off: no shadow patch",n<60,n)
    # spot light on the +x side, aimed at the box: shadow toward -x
    await setlight("spot","[3,2.5,0]","[-3,-2.5,0]",1,6)
    px=await shot()
    import os
    if os.environ.get("PVDUMP"):
        from PIL import Image
        Image.frombytes("RGBA",(W,H),bytes(px)).convert("RGB").save("/tmp/pv_spot.png")
    box,dark,n=analyse(px)
    ok("spot at +x: shadow is on the -x side",dark is not None and n>150 and dark[0]<box[0]-8,(box,dark,n))
    # spot on the -x side: it flips
    await setlight("spot","[-3,2.5,0]","[3,-2.5,0]",1,6)
    box,dark,n=analyse(await shot())
    ok("spot at -x: the shadow flips to the +x side",dark is not None and n>150 and dark[0]>box[0]+8,(box,dark,n))
    # a shadow never lands on top of the box's own lit face
    ok("no GL error",await t.ev("gl.getError()")==0)
    return t.finish()
