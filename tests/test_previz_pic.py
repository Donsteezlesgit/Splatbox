"""V061 step 4: a picture or video on a projector lands on shapes inside the beam, stops behind objects, and is saved with the project."""
from harness import *
W,H=480,480
READ="""(function(c,w,h){var x=document.createElement('canvas');x.width=w;x.height=h;var g=x.getContext('2d');g.drawImage(c,0,0,w,h);return Array.from(g.getImageData(0,0,w,h).data)})"""
def blk(px,cx,cy,r=4):
    n=0;a=[0,0,0]
    for y in range(cy-r,cy+r+1):
        for x in range(cx-r,cx+r+1):
            i=(y*W+x)*4;a[0]+=px[i];a[1]+=px[i+1];a[2]+=px[i+2];n+=1
    return [v/n for v in a]
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1100,"height":760}); pg=await ctx.new_page()
    t=T(pg,"previz-pic"); ok=t.ok; t.ctx=ctx
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    await t.ev("""(function(){S.amb=0.12;
      addPrim('room');var r=OBJS[OBJS.length-1];r.prim.w=10;r.prim.h=4;r.prim.d=10;r.prim.color='#bbbbbb';rebuildPrim(r);r.pos=[0,2,0];
      var l=addLight('sun');l.inten=0;
      addCamera();var c=ACAM;c.pos=[0,1.6,2];c.R=rFromEuler(0,0,0);c.fov=60;c.fdist=3;
      addProj();var p=SEL;p.pos=[0,1.6,3.5];p.pj.len=8.5;p.pj.test=false;
      closeTool();enterThru(ACAM);0})()""")
    async def shot():
        await t.ev(f"rBegin({W},{H},false);draw(null);0")
        px=await pg.evaluate("("+READ+f")(document.getElementById('gl'),{W},{H})")
        await t.ev("rEnd();0"); return px
    base=await shot()
    ok("without a picture the wall is just dark ambient",max(blk(base,240,240))<60,blk(base,240,240))
    await t.ev("openTool('lightobj');0"); await t.wait(200)
    ok("the projector panel offers a picture button",await t.ev("!!$('popB').querySelector('[data-act=pjPick]')"))
    await pg.set_input_files("#objPic","/tmp/quad.png"); await t.wait(700)
    ok("the file is stored on the projector",await t.ev("!!SEL.blob&&SEL.fmt==='png'&&SEL.pj.file==='quad.png'"))
    ok("the panel now offers Remove picture",await t.ev("!!$('popB').querySelector('[data-act=pjClear]')"))
    await shot(); await t.wait(300)
    px=await shot()
    tl,tr,bl,br_=blk(px,240-78,240-44),blk(px,240+78,240-44),blk(px,240-78,240+44),blk(px,240+78,240+44)
    ok("top-left of the picture is red",tl[0]>60 and tl[0]>3*tl[1] and tl[0]>3*tl[2],tl)
    ok("top-right is green (not mirrored)",tr[1]>60 and tr[1]>3*tr[0] and tr[1]>3*tr[2],tr)
    ok("bottom-left is blue (upright, not flipped)",bl[2]>60 and bl[2]>3*bl[0] and bl[2]>3*bl[1],bl)
    ok("bottom-right is yellow",br_[0]>60 and br_[1]>60 and br_[2]<0.4*br_[0],br_)
    out=blk(px,240+195,240)
    ok("outside the beam the wall stays dark",max(out)<60,out)
    # lumens scale the picture
    await t.ev("SEL.pj.lum=1500;dirty=true;0"); lo=blk(await shot(),240+78,240-44)
    await t.ev("SEL.pj.lum=3000;dirty=true;0"); hi=blk(await shot(),240+78,240-44)
    ok("fewer lumens gives a dimmer picture",lo[1]<hi[1]*0.75,[lo,hi])
    # occlusion: a box between the projector and the wall puts a shadow of the picture on the wall
    free=blk(px,293,216)
    await t.ev("(function(){var b=addPrim('box');b.prim.w=0.6;b.prim.h=0.6;b.prim.d=0.6;b.prim.color='#bbbbbb';rebuildPrim(b);b.pos=[0.8,1.6,0.5];SEL=null;dirty=true})();0")
    await shot(); px2=await shot()
    sh=blk(px2,346,216); fr=blk(px2,293,216)
    ok("the picture is blocked behind the box",sh[1]<0.45*max(1,free[1]) and sh[1]<60,[sh,free])
    ok("and still lands beside the shadow",fr[1]>60,fr)
    # the walk-around shows the same picture, in the same place, stopped by the same box (the editor is the truth)
    await t.ev("OBJS.forEach(function(o){if(isProj(o))SEL=o});0")
    cam=await t.ev("(function(){var c=ACAM;return {pos:c.pos,R:c.R,fov:c.fov}})()")
    ed=await shot()
    async with pg.expect_download() as dl:
        await t.ev("exportWalkaround();0")
    d=await dl.value; import os,tempfile,json,re
    path=os.path.join(tempfile.mkdtemp(prefix="pvp-"),"w.html"); await d.save_as(path)
    html=open(path,encoding="utf-8").read()
    sj=json.loads(re.search(r'<script id="scene" type="application/json">(.*?)</script>',html,re.S).group(1).replace("<\\/script","</script>"))
    pr=[o for o in sj["objects"] if o["type"]=="projector"][0]["projector"]
    ok("the picture is embedded in the walk-around file",pr.get("picture",{}).get("data","").startswith("data:image/png"),list(pr.keys()))
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":W,"height":H})
    await v.goto("file://"+path+"?aa=0"); await v.wait_for_timeout(800)
    await v.wait_for_function("window.__pv&&__pv.pjMed.length&&__pv.pjMed.every(function(m){return m.ready})",timeout=8000)
    await v.evaluate(f"__pv.setCamera({json.dumps(cam['pos'])},{json.dumps(cam['R'])},{cam['fov']})"); await v.wait_for_timeout(300)
    await v.evaluate("__pv.render()"); await v.wait_for_timeout(200)
    wa=await v.evaluate("("+READ+f")(document.getElementById('c'),{W},{H})")
    n=len(ed)//4; tot=0; big=0
    for i in range(0,len(ed),4):
        dd=max(abs(ed[i]-wa[i]),abs(ed[i+1]-wa[i+1]),abs(ed[i+2]-wa[i+2])); tot+=dd
        if dd>20: big+=1
    ok("the walk-around matches the editor (mean diff under 2/255)",tot/n<2.0,tot/n)
    ok("and under 1.5% of pixels differ by more than 20/255",100.0*big/n<1.5,100.0*big/n)
    g=blk(wa,346,216); h2=blk(wa,293,216)
    ok("the walk-around also stops the picture behind the box",g[1]<60 and h2[1]>60,[g,h2])
    ok("the walk-around has no errors",not errs,errs[:3])
    await v.close()
    # a big video is shrunk on export (real time), and plays in the walk-around
    await pg.set_input_files("#objPic","/tmp/big.webm"); await t.wait(1200)
    async with pg.expect_download(timeout=60000) as dl:
        await t.ev("exportWalkaround();0")
    d=await dl.value; path2=os.path.join(tempfile.mkdtemp(prefix="pvp-"),"w.html"); await d.save_as(path2)
    html2=open(path2,encoding="utf-8").read()
    sj2=json.loads(re.search(r'<script id="scene" type="application/json">(.*?)</script>',html2,re.S).group(1).replace("<\\/script","</script>"))
    pc=[o for o in sj2["objects"] if o["type"]=="projector"][0]["projector"].get("picture",{})
    emb=len(pc.get("data",""))*3//4
    ok("a big video is embedded as a smaller webm",pc.get("mime","").startswith("video/webm") and 0<emb<os.path.getsize("/tmp/big.webm")*0.8,[pc.get("mime"),emb,os.path.getsize("/tmp/big.webm")])
    ok("the message says the video was shrunk",await t.ev("$('toast').textContent.indexOf('Video shrunk from')>=0"),await t.ev("$('toast').textContent"))
    v2=await ctx.new_page(); errs=[]
    v2.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v2.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v2.set_viewport_size({"width":W,"height":H}); await v2.goto("file://"+path2+"?aa=0"); await v2.wait_for_timeout(800)
    await v2.wait_for_function("window.__pv&&__pv.pjMed.length&&__pv.pjMed.every(function(m){return m.ready})",timeout=10000)
    await v2.evaluate(f"__pv.setCamera({json.dumps(cam['pos'])},{json.dumps(cam['R'])},{cam['fov']})"); await v2.wait_for_timeout(600)
    ok("the shrunk video plays in the walk-around",await v2.evaluate("!__pv.pjMed[0].vid.paused&&__pv.pjMed[0].vid.videoWidth<=1280"),await v2.evaluate("[__pv.pjMed[0].vid.paused,__pv.pjMed[0].vid.videoWidth]"))
    await v2.evaluate("__pv.render()"); await v2.wait_for_timeout(200)
    wv=await v2.evaluate("("+READ+f")(document.getElementById('c'),{W},{H})")
    ok("and the video lights the wall",max(blk(wv,240,240))>25,blk(wv,240,240))
    ok("the video walk-around has no errors",not errs,errs[:3])
    await v2.close()
    await pg.set_input_files("#objPic","/tmp/quad.png"); await t.wait(500)
    # coverage readout
    await t.ev("OBJS.forEach(function(o){if(isProj(o))SEL=o});openTool('lightobj');0"); await t.wait(700)
    cv=await t.ev("$('pjCov')?$('pjCov').textContent:''")
    ok("coverage shows the throw distance",("Throw distance 8.50 m" in cv),cv)
    ok("and the picture size on the wall",("5.31 x 2.99 m" in cv),cv)
    ok("and says it hits square-on, with only the box's shadow spilling",("square-on" in cv and "14% of the picture spills" in cv),cv)
    ok("and a rough lux figure",("About 189 lux" in cv and "dim room" in cv),cv)
    await t.ev("(function(){var s=addPrim('plane');s.prim.w=1;s.prim.h=1;rebuildPrim(s);s.pos=[0,1.6,-2];s.name='Screen';OBJS.forEach(function(o){if(isProj(o))SEL=o});openTool('lightobj');})();0"); await t.wait(700)
    cv=await t.ev("$('pjCov').textContent")
    ok("a small screen in the way: coverage is measured on it",("on Screen" in cv and "Throw distance 5.50 m" in cv),cv)
    ok("and most of the picture spills past it",("spills off this surface" in cv),cv)
    await t.ev("OBJS=OBJS.filter(function(o){return o.name!=='Screen'});OBJS.forEach(function(o){if(isProj(o)){o.R=rotFromTo([0,1,0],[0,0,1]);SEL=o}});openTool('lightobj');0"); await t.wait(500)
    # saved with the project
    await t.ev("OBJS.forEach(function(o){if(isProj(o))SEL=o});persistObjs();0")
    await t.ev("saveNow().then(function(){return idbAll()}).then(function(a){var r=a.filter(function(x){return x.id===cur.id})[0];var o=r.objs.filter(function(o){return o.pj})[0];window.__pb=o.blob?o.blob.size+':'+o.fmt:'none'});0"); await t.wait(700)
    ok("the picture is saved with the project",str(await t.ev("window.__pb")).endswith(":png"),await t.ev("window.__pb"))
    await t.ev("dupObj(SEL,{quiet:true});0"); await t.wait(400)
    ok("a copy keeps the picture",await t.ev("OBJS.filter(function(o){return isProj(o)&&o.blob}).length")==2)
    await t.ev("OBJS.filter(isProj).slice(1).forEach(function(o){removeObj(o,true)});OBJS.filter(isProj).forEach(function(o){SEL=o});0")
    # video
    await pg.set_input_files("#objPic","/tmp/test.webm"); await t.wait(1200)
    ok("a video is accepted and plays (muted, looping)",await t.ev("(function(){var m=PJM[SEL.id];return !!m&&m.kind==='video'&&m.ready&&!m.el.paused})()"),await t.ev("(function(){var m=PJM[SEL.id];return m?[m.kind,m.ready,m.el.paused,m.el.readyState]:null})()"))
    await shot(); await t.wait(400); pv=await shot()
    ok("the video lands on the wall",max(blk(pv,240,240))>25,blk(pv,240,240))
    await t.ev("SEL.blob&&pjClearFile(SEL);0"); await t.wait(300)
    ok("removing the picture clears it",await t.ev("!SEL.blob&&!SEL.pj.file"))
    ok("and the test grid comes back by itself",await t.ev("pjMedia(SEL).grid===true"))
    await t.ev("SEL.pj.test=false;0")
    pn=await shot()
    ok("and the wall goes dark again",max(blk(pn,240,240))<60,blk(pn,240,240))
    ok("no page errors",not t.errs,t.errs[:3])
    ok("no GL error",await t.ev("gl.getError()")==0)
    return t.finish()
