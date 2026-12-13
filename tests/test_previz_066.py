"""V066: projector body and stand, room light, private vs walk-around notes."""
import json, os, tempfile
from harness import *
from test_previz_063 import scene

async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1300,"height":820}); pg=await ctx.new_page()
    t=T(pg,"previz-066"); ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    sc=scene(); sc["notes"]="SECRET call note"; sc["walkAroundNotes"]="Public note for viewers"; sc["environment"]["ambient"]=0.1
    for o in sc["objects"]:
        if o["id"]=="pb": o["projector"]["mount"]="ceiling"
    sp=os.path.join(tempfile.mkdtemp(),"t066.previz.json"); json.dump(sc,open(sp,"w"))
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(400)
    await pg.set_input_files("#sceneIn",sp); await t.wait(2500)
    ok("room light comes from the file",abs(await t.ev("S.amb")-0.1)<1e-6)
    ok("Room light pane is under View",await t.ev("(function(){var g=GROUPS.filter(function(g){return g[0]==='pvv'})[0];return g[2].indexOf('pvroom')>=0&&openTool('pvroom')&&!!$('popB').querySelector('#c-amb')})()"))
    ok("private and walk-around notes both load",await t.ev("cur.notes")=="SECRET call note" and await t.ev("cur.wnotes")=="Public note for viewers")
    ok("two notes boxes",await t.ev("(function(){openTool('notes');return $('popB').querySelectorAll('textarea[data-nt]').length})()")==2)
    ok("projector A at 0.4 m gets a tripod (auto)",await t.ev("pjMountOf(findObj('pa'))")=="tripod")
    ok("a floor projector gets no stand",await t.ev("(function(){var o=findObj('pa');var y=o.pos[1];o.pos[1]=0.1;var m=pjMountOf(o);o.pos[1]=y;return m})()") in ("none","floor"))
    ok("projector B is a ceiling mount",await t.ev("pjMountOf(findObj('pb'))")=="ceiling")
    ok("ceiling is the room top",abs(await t.ev("pjCeilY(findObj('pb'))")-4.4)<1e-6)
    ok("body is drawn as a model mesh",await t.ev("(function(){var l=pjModels();return l.length===2&&l.every(function(q){return q.mesh&&q.mesh.ni>100})})()"))
    ok("tripod model is bigger than the bare body",await t.ev("pjModelObj(findObj('pa')).mesh.ni")>await t.ev("(function(){var o=findObj('pa');o.pj.mount='none';var n=pjModelObj(o).mesh.ni;delete o.pj.mount;return n})()"))
    ok("moving the projector rebuilds the model",await t.ev("(function(){var o=findObj('pa'),a=pjModelObj(o);o.pos[0]+=0.5;var b=pjModelObj(o);o.pos[0]-=0.5;return a!==b&&!!b.mesh.vbo})()"))
    await t.ev("SEL=findObj('pa');openTool('lightobj',true);0"); await t.wait(300)
    ok("stand buttons are in the projector panel",await t.ev("document.querySelectorAll('#popB [data-act=stMode]').length")==6 and await t.ev("!!$('popB').querySelector('[data-act=stVis]')"))
    await pg.click("#popB [data-act=stMode][data-v=ceiling]"); await t.wait(300)
    ok("Ceiling mount is chosen",await t.ev("findObj('pa').pj.mount")=="ceiling")
    await pg.click("#popB [data-act=stVis]"); await t.wait(300)
    ok("hide the stand",await t.ev("stGet(findObj('pa')).v")==False)
    j=json.loads(await t.ev("JSON.stringify(sceneJSON())"))
    pa=[o for o in j["objects"] if o["id"]=="pa"][0]["projector"]
    ok("scene file carries mount and stand",pa.get("mount")=="ceiling" and pa.get("standVisible")==False,pa)
    ok("scene file keeps both notes",j["notes"]=="SECRET call note" and j["walkAroundNotes"]=="Public note for viewers")
    await pg.click("#popB [data-act=stVis]"); await t.wait(200)
    await pg.click("#popB [data-act=stMode][data-v=auto]"); await t.wait(200)
    await t.shot("editor066") if hasattr(t,"shot") else None
    # walk-around
    await t.ev("closeTool();openTool('pvexport');0"); await t.wait(300)
    async with pg.expect_download(timeout=90000) as dl:
        await pg.click("[data-act=pWalk]")
    d=await dl.value; path=os.path.join(tempfile.mkdtemp(prefix="pv66-"),"w.html"); await d.save_as(path)
    html=open(path,encoding="utf8").read()
    ok("private notes are NOT in the export",("SECRET call note" not in html))
    ok("walk-around notes ARE in the export","Public note for viewers" in html)
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":1000,"height":640}); await v.goto("file://"+path); await v.wait_for_timeout(1200)
    try: await v.wait_for_function("window.__pv&&window.__ready",timeout=10000)
    except Exception as e:
        ok("walk-around starts",False,errs[:4]); return t.finish()
    ok("each projector has a model mesh",await v.evaluate("__pv.projs.every(function(o){return !!o._mdl&&o._mdl.geometry.index.count>100})"))
    ok("ceiling projector pole reaches the room top",await v.evaluate("(function(){var o=__pv.projs[1],a=o._mdl.geometry.getAttribute('position'),mx=-1e9,i;for(i=0;i<a.count;i++)mx=Math.max(mx,a.getY(i));return Math.abs(o.position[1]+mx-4.4)<0.02})()"))
    ok("room light slider is in the panel",await v.evaluate("Array.from(document.querySelectorAll('#pvp summary')).some(function(s){return /Room light/.test(s.textContent)})"))
    ok("starts at the file's room light",abs(await v.evaluate("__pv.shapes[0].material.uniforms.uAmb.value.x")-0.1)<1e-6)
    await v.evaluate("(function(){var r=Array.from(document.querySelectorAll('#pvp .pvc')).filter(function(x){return /Room light/.test(x.textContent)})[0].querySelector('input[type=range]');r.value=0.6;r.oninput()})()")
    ok("moving it changes every material",await v.evaluate("__pv.shapes.every(function(m){return Math.abs(m.material.uniforms.uAmb.value.x-0.6)<1e-6})") and await v.evaluate("__pv.projs.every(function(o){return Math.abs(o._mdl.material.uniforms.uAmb.value.x-0.6)<1e-6})"))
    await v.evaluate("(function(){var r=Array.from(document.querySelectorAll('#pvp .pvc')).filter(function(x){return /stands/.test(x.textContent)});return r.length})()")
    ok("walk-around has no errors",not errs,errs[:3])
    return t.finish()
