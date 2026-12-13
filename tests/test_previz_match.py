"""V061: the exported walk-around must look like the editor (the editor is the truth). Same scene, same camera, same size, both drawn headless."""
import json, os, tempfile, base64
from harness import *
W,H=640,400
READ="""(function(c,w,h){var x=document.createElement('canvas');x.width=w;x.height=h;var g=x.getContext('2d');g.drawImage(c,0,0,w,h);return Array.from(g.getImageData(0,0,w,h).data)})"""
def stats(a,b):
    n=len(a)//4; tot=0; mx=0; big=0
    for i in range(0,len(a),4):
        d=max(abs(a[i]-b[i]),abs(a[i+1]-b[i+1]),abs(a[i+2]-b[i+2])); tot+=d; mx=max(mx,d)
        if d>12: big+=1
    return tot/n, mx, 100.0*big/n
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1100,"height":760},accept_downloads=True);
    pg=await ctx.new_page(); t=T(pg,"previz-match"); t.ctx=ctx; ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.add_init_script("window.__SH="+"1")
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    # a scene with every shape, three kinds of light, odd rotations and colours
    await t.ev("""(function(){
      addPrim('room');var r=OBJS[OBJS.length-1];r.prim.w=12;r.prim.h=3.5;r.prim.d=9;r.prim.color='#9a8f84';rebuildPrim(r);r.pos=[0,1.75,0];
      var b=addPrim('box');b.prim.w=1.2;b.prim.h=0.8;b.prim.d=2;b.prim.color='#3d6fb5';rebuildPrim(b);b.pos=[-2,0.4,1];b.R=rFromEuler(0,30,0);
      var p=addPrim('plane');p.prim.w=4;p.prim.h=2.2;p.prim.color='#e8e0d0';rebuildPrim(p);p.pos=[0.5,1.6,-4.4];
      var c=addPrim('cylinder');c.prim.color='#b5513d';rebuildPrim(c);c.pos=[2.2,0.6,0.5];c.nsc=[1.4,0.7,1];
      var s=addPrim('sphere');s.prim.w=1.1;s.prim.d=1.1;s.prim.h=1.1;s.prim.color='#5fb58a';rebuildPrim(s);s.pos=[3.4,0.55,-1.5];s.R=rFromEuler(20,40,10);
      var l1=addLight('sun');l1.R=rotFromTo([0,1,0],[0.3,0.9,0.4]);l1.inten=0.6;if(window.__SH)l1.lx={shadow:1};
      var l2=addLight('point');l2.pos=[-3,2.6,-1];l2.inten=2.5;l2.color='#ffd9a0';
      var l3=addLight('spot');l3.pos=[1,3.2,3];l3.R=rotFromTo([0,1,0],[0.1,1,0.9]);l3.inten=4;l3.color='#a0c8ff';l3.lx={cone:55,soft:0.4,range:9,shadow:window.__SH?1:0};
      addCamera();var cm=ACAM;cm.pos=[-1,1.6,6.5];cm.R=rFromEuler(-6,8,0);cm.fov=62;cm.fdist=5;cm.name='Entrance';
      addProj();ACAM=cm;SEL=null;persistObjs();0})()""")
    await t.wait(400)
    cam=await t.ev("(function(){var c=OBJS.filter(function(o){return o.kind==='camera'})[0];return {pos:c.pos,R:c.R,fov:c.fov}})()")
    # ---- the editor's picture, through that camera, at a fixed size
    await t.ev("closeTool();enterThru(ACAM);0"); await t.wait(500)
    await t.ev(f"rBegin({W},{H},false);draw(null);0")
    ed=await pg.evaluate("("+READ+f")(document.getElementById('gl'),{W},{H})")
    await t.ev("rEnd();0")
    ok("the editor drew the scene",len(ed)==W*H*4 and sum(ed[::4])>0)
    # ---- geometry from the editor, for comparing triangles later
    geo=await t.ev("(function(){var o=OBJS.filter(function(x){return x.prim});return o.map(function(x){return {p:x.prim,d:Array.from(x.mesh.data.slice(0,40*10)),n:x.mesh.nv}})})()")
    # ---- the real export, downloaded
    async with pg.expect_download() as dl:
        await t.ev("exportWalkaround();0")
    d=await dl.value; path=os.path.join(tempfile.mkdtemp(prefix="pvx-"),"w.html"); await d.save_as(path)
    sz=os.path.getsize(path)
    ok("the walk-around is one file, under 1 MB",0<sz<1_000_000,sz)
    html=open(path,encoding="utf-8").read()
    if os.environ.get("PVSAVE"):
        import shutil; shutil.copy(path,"/home/claude/previz-sample-walkaround.html")
    ok("it names three.js's licence",("MIT License" in html or "The MIT License" in html) and "three.js authors" in html)
    ok("it needs no network (no http(s) script or link)","src=\"http" not in html and "href=\"http" not in html)
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":W,"height":H})
    await v.goto("file://"+path+"?aa=0"); await v.wait_for_timeout(1200)
    ok("the walk-around starts without errors",not errs and await v.evaluate("!!window.__ready"),errs[:3])
    await v.evaluate(f"__pv.setCamera({json.dumps(cam['pos'])},{json.dumps(cam['R'])},{cam['fov']})"); await v.wait_for_timeout(300)
    vw=await v.evaluate("("+READ+f")(document.getElementById('c'),{W},{H})")
    mean,mx,big=stats(ed,vw)
    if os.environ.get("PVDUMP"):
        from PIL import Image
        for nm,a in (("editor",ed),("export",vw)):
            Image.frombytes("RGBA",(W,H),bytes(a)).convert("RGB").save("/tmp/pv_%s.png"%nm)
    ok("export vs editor: average difference under 1.5 of 255",mean<1.5,f"mean {mean:.3f}, max {mx}, {big:.3f}% of pixels differ by more than 12")
    ok("and almost no pixel differs noticeably (under 0.6%)",big<0.6,f"{big:.3f}%")
    # a flat-colour region check, so a uniform shift can't hide
    ci=[(y*W+x)*4 for y in range(40,360,40) for x in range(40,600,40)]
    dm=max(max(abs(ed[i+k]-vw[i+k]) for k in range(3)) for i in ci)
    ok("sample points across the picture agree within 6",dm<=6,dm)
    # ---- the same triangles
    gm=await v.evaluate("(function(g){return g.map(function(x){var o=__pv.primGeom({t:x.p.t,w:x.p.w,h:x.p.h,d:x.p.d,color:x.p.color});return {pos:Array.from(o.pos.slice(0,120)),n:o.pos.length/3}})})("+json.dumps([{"p":g["p"]} for g in geo])+")")
    zc=-1.95; worst=0
    for g,m in zip(geo,gm):
        if g["n"]!=m["n"]: worst=999
        for i in range(0,min(len(m["pos"]),len(g["d"])//10*3),3):
            vi=i//3; e=[g["d"][vi*10],g["d"][vi*10+1],g["d"][vi*10+2]-zc]
            worst=max(worst,max(abs(e[k]-m["pos"][i+k]) for k in range(3)))
    ok("every shape has the same vertices as the editor",worst<1e-4,worst)
    await v.evaluate('0')

        # ---- per-axis stretch: panel, save, scene file, copy
    await t.ev("SEL=OBJS.filter(function(o){return o.prim&&o.prim.t==='cylinder'})[0];openTool('primobj');0"); await t.wait(300)
    ok("Size panel shows the stretch",await t.ev("[$('popB').querySelector('[data-o=nx]').value,$('popB').querySelector('[data-o=ny]').value,$('popB').querySelector('[data-o=nz]').value].join()")=="1.4,0.7,1")
    await t.ev("(function(){var el=$('popB').querySelector('[data-o=nz]');el.value='2';objField(el)})();0")
    ok("typing a stretch changes it",await t.ev("SEL.nsc.join()")=="1.4,0.7,2")
    await t.ev("(function(){['0','-3','abc'].forEach(function(v){var el=$('popB').querySelector('[data-o=nx]');el.value=v;objField(el)})})();0")
    ok("0, negative and text are ignored",await t.ev("SEL.nsc[0]")==1.4)
    sj2=await t.ev("sceneJSON()")
    cyl=[o for o in sj2["objects"] if o["name"]=="Cylinder 1"][0]
    ok("the scene file carries the stretch",cyl.get("scaleAxes")==[1.4,0.7,2.0],cyl.get("scaleAxes"))
    rr=await t.ev("(function(){var j=sceneJSON();var r=sceneRecs(j);var c=r.recs.filter(function(x){return x.name==='Cylinder 1'})[0];return c.nsc})()")
    ok("and it comes back on open",rr==[1.4,0.7,2.0],rr)
    bad=await t.ev("(function(){var j=sceneJSON();j.objects.forEach(function(o){if(o.name==='Cylinder 1')o.scaleAxes=[0,'x',1e9]});var r=sceneRecs(j);var c=r.recs.filter(function(x){return x.name==='Cylinder 1'})[0];return c.nsc||null})()")
    ok("a bad stretch in a file is clamped, not trusted",bad is None or all(0.02<=v<=60 for v in bad),bad)
    await t.ev("dupObj(SEL,{quiet:true});0"); await t.wait(500)
    ok("a copy keeps the stretch",await t.ev("OBJS.filter(function(o){return o.nsc&&o.nsc[2]===2}).length")==2)
    await t.ev("(function(){var b=$('popB').querySelector('[data-act=nReset]');b.click()})();0"); await t.wait(200)
    ok("Reset stretch puts it back to 1",await t.ev("!SEL.nsc"))
    await t.ev("OBJS.forEach(function(o){if(o.prim&&o.prim.t==='cylinder')o.nsc=[1.4,0.7,1]});persistObjs();0")
    # ---- shadows: the switch, the picture without them, and that they really change the picture
    ed_sh=ed
    await t.ev("SEL=OBJS.filter(function(o){return o.kind==='sun'})[0];openTool('lightobj');0"); await t.wait(300)
    ok("light panel has a Shadows switch",await t.ev("!!$('popB').querySelector('[data-act=lxShadow]')"))
    await t.ev("OBJS.forEach(function(o){if(o.lx)o.lx.shadow=0});persistObjs();closeTool();enterThru(ACAM);0"); await t.wait(400)
    await t.ev(f"rBegin({W},{H},false);draw(null);0")
    ed0=await pg.evaluate("("+READ+f")(document.getElementById('gl'),{W},{H})")
    await t.ev("rEnd();0")
    _,_,bsh=stats(ed_sh,ed0)
    ok("shadows visibly change the editor picture",bsh>0.15,f"{bsh:.3f}% of pixels")
    async with pg.expect_download() as dl4:
        await t.ev("exportWalkaround();0")
    d4=await dl4.value; p4=os.path.join(tempfile.mkdtemp(prefix="pvz-"),"w.html"); await d4.save_as(p4)
    v3=await ctx.new_page(); e3=[]; v3.on("pageerror",lambda e:e3.append(str(e)[:200])); v3.on("console",lambda m: e3.append(m.text[:300]) if m.type in ("error","warning") else None); await v3.set_viewport_size({"width":W,"height":H}); await v3.goto("file://"+p4+"?aa=0"); await v3.wait_for_timeout(1000)
    await v3.evaluate(f"__pv.setCamera({json.dumps(cam['pos'])},{json.dumps(cam['R'])},{cam['fov']})"); await v3.wait_for_timeout(300)
    vw0=await v3.evaluate("("+READ+f")(document.getElementById('c'),{W},{H})")
    m0,x0,b0=stats(ed0,vw0)
    if os.environ.get("PVDUMP"):
        from PIL import Image
        for nm,a in (("editor0",ed0),("export0",vw0)):
            Image.frombytes("RGBA",(W,H),bytes(a)).convert("RGB").save("/tmp/pv_%s.png"%nm)
    ok("shadows off: export still matches the editor",m0<1.5 and b0<0.6,f"mean {m0:.3f}, {b0:.3f}%")
    ok("no-shadow walk-around has no errors",not e3,e3[:3])
    await v3.close()
    await t.ev("OBJS.forEach(function(o){if(o.kind==='sun')o.lx={shadow:1}});persistObjs();0")
    sj=await t.ev("sceneJSON()")
    ok("the shadow choice is saved in the scene file",any((o.get("options") or {}).get("shadow")==1 for o in sj["objects"] if o.get("light")=="sun"))
    # ---- GLB export, read back by an independent loader (trimesh)
    async with pg.expect_download() as dl3:
        await t.ev("exportGLB();0")
    d3=await dl3.value; p3=os.path.join(tempfile.mkdtemp(prefix="pvg-"),"s.glb"); await d3.save_as(p3)
    raw=open(p3,"rb").read()
    if os.environ.get("PVSAVE"):
        import shutil; shutil.copy(p3,"/home/claude/previz-sample.glb")
    ok("GLB header is valid",raw[:4]==b"glTF" and int.from_bytes(raw[8:12],"little")==len(raw),len(raw))
    try:
        import trimesh, numpy as np
        sc=trimesh.load(p3,force="scene")
        names=set(sc.graph.nodes_geometry)
        ok("GLB loads and holds the five shapes",len(sc.geometry)>=5,list(sc.geometry.keys())[:6])
        b=sc.bounds; ext=b[1]-b[0]
        ok("room is 12 x 3.5 x 9 m (metres, Y up)",abs(ext[0]-12)<0.05 and abs(ext[1]-3.5)<0.05 and abs(ext[2]-9)<0.05,ext.tolist())
        box=[n for n in names if n.lower().startswith("box")]
        bx=sc.geometry[sc.graph[box[0]][1]].bounds if box else None
        T4=sc.graph[box[0]][0] if box else None
        cy=[n for n in names if n.lower().startswith("cylinder")]
        if cy:
            g=sc.geometry[sc.graph[cy[0]][1]].copy(); g.apply_transform(sc.graph[cy[0]][0]); e=np.round(g.extents,2).tolist()
            ok("GLB cylinder carries the stretch (0.84 x 0.84 x 0.6 m)",abs(e[0]-0.84)<0.03 and abs(e[1]-0.84)<0.03 and abs(e[2]-0.6)<0.03,e)
        ok("box is 1.2 x 0.8 x 2 m",bool(box) and sorted(np.round(sc.geometry[sc.graph[box[0]][1]].extents,2).tolist())==[0.8,1.2,2.0],None if not box else sc.geometry[sc.graph[box[0]][1]].extents.tolist())
    except Exception as e:
        ok("GLB read by trimesh",False,repr(e)[:200])
    import json as _j,struct
    jl=int.from_bytes(raw[12:16],"little"); gj=_j.loads(raw[20:20+jl])
    ok("GLB has the camera, the projector (as a camera) and three lights",len(gj.get("cameras",[]))==2 and len(gj["extensions"]["KHR_lights_punctual"]["lights"])==3,gj.get("cameras"))
    ok("shape names are kept",{"Room 1","Box 1","Plane 1","Cylinder 1","Sphere 1"}<=set(n["name"] for n in gj["nodes"]))
    ln=[n for n in gj["nodes"] if "extensions" in n and gj["extensions"]["KHR_lights_punctual"]["lights"][n["extensions"]["KHR_lights_punctual"]["light"]]["type"]=="directional"][0]
    m=ln["matrix"]; dz=[-m[8],-m[9],-m[10]]
    import math
    ed_dir=await t.ev("(function(){var s=OBJS.filter(function(o){return o.kind==='sun'})[0],R=s.R,l=Math.hypot(R[1],R[4],R[7]);return [-R[1]/l,-R[4]/l,-R[7]/l]})()")
    ok("the sun shines the same way as in the editor",max(abs(a-b) for a,b in zip(dz,ed_dir))<1e-3,(dz,ed_dir))

    # ---- portrait (phone) shape: the field of view rule must match too
    PW,PH=400,640
    await t.ev(f"rBegin({PW},{PH},false);draw(null);0")
    edp=await pg.evaluate("("+READ+f")(document.getElementById('gl'),{PW},{PH})")
    await t.ev("rEnd();0")
    await v.set_viewport_size({"width":PW,"height":PH}); await v.wait_for_timeout(500)
    await v.evaluate(f"__pv.setCamera({json.dumps(cam['pos'])},{json.dumps(cam['R'])},{cam['fov']})"); await v.wait_for_timeout(300)
    vwp=await v.evaluate("("+READ+f")(document.getElementById('c'),{PW},{PH})")
    m2,x2,b2=stats(edp,vwp)
    ok("portrait: export still matches the editor",m2<1.5 and b2<0.6,f"mean {m2:.3f}, {b2:.3f}% differ")
    # ---- controls travel with the file and drive the walk-around
    j=await t.ev("sceneJSON()")
    ok("scene file carries the environment",j["environment"]["ambient"]>0 and j["environment"]["background"].startswith("#"))
    res=await t.ev("""(function(){var j=sceneJSON();j.controls=[{type:"count",label:"Boxes",targets:["Box*"]},{type:"toggle",label:"Room",targets:["Room 1"]},{type:"bogus",targets:["x"]},{type:"move",label:"Slide",targets:["Cylinder 1"],axis:"x",min:-1,max:1}];
      var r=sceneRecs(j);return {n:r.controls.length,types:r.controls.map(function(c){return c.type}),recs:r.recs.length}})()""")
    ok("controls are checked on open (bad ones dropped)",res["n"]==3 and "bogus" not in res["types"],res)
    await t.ev("cur.controls=[{type:'toggle',label:'Cylinder',targets:['Cylinder 1']},{type:'move',label:'Slide',targets:['Cylinder 1'],axis:'x',min:-1,max:1,step:0.1}];0")
    await t.ev("saveNow().then(function(){return idbAll()}).then(function(a){window.__ctl=(a.filter(function(x){return x.id===cur.id})[0]||{}).controls;0});0"); await t.wait(600)
    ok("controls are saved with the project",await t.ev("!!window.__ctl&&window.__ctl.length===2"))
    async with pg.expect_download() as dl2:
        await t.ev("exportWalkaround();0")
    d2=await dl2.value; p2=os.path.join(tempfile.mkdtemp(prefix="pvy-"),"w.html"); await d2.save_as(p2)
    v2=await ctx.new_page(); e2=[]
    v2.on("pageerror",lambda e:e2.append(str(e))); await v2.set_viewport_size({"width":W,"height":H})
    await v2.goto("file://"+p2+"?aa=0"); await v2.wait_for_timeout(1000)
    ok("the walk-around shows a Controls button and two sliders",await v2.evaluate("document.querySelectorAll('#pvp .pvc').length")>=3 and not e2,e2)
    r2=await v2.evaluate("""(function(){var c=__pv.shapes.filter(function(m){return m.userData.o.name==='Cylinder 1'})[0];var x0=c.matrix.elements[12];
      var rng=document.querySelectorAll('#pvp input[type=range]')[1];rng.value='0.5';rng.dispatchEvent(new Event('input'));var x1=c.matrix.elements[12];
      var tg=document.querySelector('#pvp details:not(:first-of-type) input[type=checkbox]');tg.checked=false;tg.dispatchEvent(new Event('input'));return {x0:x0,x1:x1,vis:c.visible,cams:document.querySelectorAll('#pvb button').length}})()""")
    ok("the move slider moves the shape by the set amount",abs((r2["x1"]-r2["x0"])-0.5)<1e-5,r2)
    ok("the toggle hides it",r2["vis"] is False)
    ok("a button per camera plus Orbit, Walk, Beams, Controls",r2["cams"]==5,r2["cams"])
    if os.environ.get('PVSHOT'):
        await v2.evaluate("document.querySelector('#pvb button:last-child').click()"); await v2.wait_for_timeout(300); await v2.screenshot(path='/tmp/pv_ui.png')
    await v2.close()
    await v.close()
    t.errs=[e for e in t.errs]
    print("   match numbers: mean %.3f max %d bigpct %.3f"%(mean,mx,big))
    return t.finish()
