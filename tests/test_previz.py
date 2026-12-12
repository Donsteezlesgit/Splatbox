"""V061: launcher + Pre-viz Editor basics: shapes (metres), saving, scene file round trip."""
import json
from harness import *
async def run(br,site,fx):
    # ---- launcher on a fresh page (no skip flag)
    ctx=await br.new_context(viewport={"width":1200,"height":800},accept_downloads=True); pg=await ctx.new_page()
    t=T(pg,"previz"); t.ctx=ctx; ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    ok("the launcher shows first",await t.ev("!$('launch').hidden"))
    ok("with both choices",await t.ev("!!$('launchSplats')&&!!$('launchPreviz')"))
    await pg.click("#launchSplats"); await t.wait(400)
    ok("Splats Editor hides the launcher and shows the usual home",await t.ev("$('launch').hidden&&!$('home').hidden&&APPMODE==='splats'&&$('hh2').textContent==='Projects'&&$('homeScene').hidden"))
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    sid=await t.ev("cur.id")
    ok("a splat project has no pre-viz type",await t.ev("!cur.type"))
    await t.ev("goHome();0"); await t.wait(1200)
    await pg.click("#homeSwitch"); await t.wait(300)
    ok("Switch editor brings the launcher back",await t.ev("!$('launch').hidden"))
    await pg.click("#launchPreviz"); await t.wait(500)
    ok("Pre-viz Editor changes the home",await t.ev("APPMODE==='previz'&&$('hh2').textContent==='Pre-viz projects'&&!$('homeScene').hidden"))
    ok("splat projects are not listed in pre-viz",await t.ev("document.querySelectorAll('#grid .card:not(.new)').length")==0)
    # ---- a pre-viz project and its shapes
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    ok("a new pre-viz project is typed previz",await t.ev("cur.type==='previz'"))
    for ty in ["room","box","plane","cylinder","sphere"]:
        await t.ev(f"addPrim('{ty}');0"); await t.wait(150)
    ok("five shapes added",await t.ev("OBJS.filter(function(o){return o.prim}).length")==5)
    ok("every shape has real geometry in metres",await t.ev("OBJS.every(function(o){var e=o.mesh.ext;return o.mesh.ni>=6&&e.x1>e.x0&&e.y1>e.y0&&e.z1>=e.z0})"))
    ok("the room is 10 x 3 x 8 m and hollow (culls outside faces)",await t.ev("(function(){var r=OBJS[0],e=r.mesh.ext;return r.prim.t==='room'&&r.mesh.cull&&Math.abs((e.x1-e.x0)-10)<1e-4&&Math.abs((e.y1-e.y0)-3)<1e-4&&Math.abs((e.z1-e.z0)-8)<1e-4})()"))
    ok("the box stands on the floor",await t.ev("(function(){var b=OBJS[1];return Math.abs(b.pos[1]-b.prim.h/2)<1e-6})()"))
    await t.wait(500)
    ok("no GL error drawing them",await t.ev("gl.getError()")==0)
    # ---- editing size and colour
    await t.ev("SEL=OBJS[1];openTool('primobj');0"); await t.wait(400)
    ok("Shape size panel shows the size",await t.ev("$('popB').querySelector('[data-o=zw]').value")=="1")
    await t.ev("(function(){var el=$('popB').querySelector('[data-o=zh]');el.value='2.5';objField(el);var c=$('popB').querySelector('[data-o=zcol]');c.value='#ff0000';objField(c)})();0")
    ok("changing height rebuilds the mesh",await t.ev("Math.abs((SEL.mesh.ext.y1-SEL.mesh.ext.y0)-2.5)<1e-4&&SEL.prim.h===2.5"))
    ok("changing colour changes the vertices",await t.ev("SEL.mesh.data[6]===1&&SEL.mesh.data[7]===0"))
    # ---- save, leave, reopen
    await t.ev("persistObjs();saveNow()"); await t.wait(500)
    pid=await t.ev("cur.id")
    await t.ev("goHome();0"); await t.wait(1500)
    ok("the project is listed on the pre-viz home",await t.ev("document.querySelectorAll('#grid .card:not(.new)').length")==1)
    await t.ev(f"dbAll().then(function(l){{return openSpace(l.filter(function(p){{return p.id==='{pid}'}})[0])}})"); await t.wait(1500)
    ok("shapes come back after reopening",await t.ev("OBJS.filter(function(o){return o.prim}).length")==5)
    ok("with their sizes and colours",await t.ev("(function(){var b=OBJS.filter(function(o){return o.prim.t==='box'})[0];return b.prim.h===2.5&&b.prim.color==='#ff0000'&&Math.abs((b.mesh.ext.y1-b.mesh.ext.y0)-2.5)<1e-4})()"))
    # ---- duplicate and undo a delete
    n0=await t.ev("OBJS.length")
    await t.ev("dupObj(OBJS.filter(function(o){return o.prim.t==='sphere'})[0],{quiet:true});0"); await t.wait(900)
    ok("a shape can be duplicated",await t.ev("OBJS.length")==n0+1 and await t.ev("OBJS[OBJS.length-1].prim&&OBJS[OBJS.length-1].prim.t==='sphere'"))
    await t.ev("removeObj(OBJS[OBJS.length-1]);0"); await t.wait(300)
    ok("and deleted",await t.ev("OBJS.length")==n0)
    await t.ev("document.activeElement&&document.activeElement.blur();0"); await pg.keyboard.press("Control+z"); await t.wait(900)
    ok("undo brings the deleted shape back",await t.ev("OBJS.length")==n0+1 and await t.ev("!!OBJS[OBJS.length-1].prim"))
    # ---- scene file round trip, with a light and a camera
    await t.ev("addLight('spot');addCamera();0"); await t.wait(400)
    j=await t.ev("sceneJSON()")
    ok("scene file is the documented format",j["format"]=="previz-scene" and j["units"]=="metres" and j["up"]=="Y" and j["version"]==1)
    types=sorted(set(o["type"] for o in j["objects"]))
    ok("it lists shapes, a light and a camera",{"room","box","plane","cylinder","sphere","light","camera"}<=set(types),types)
    room=[o for o in j["objects"] if o["type"]=="room"][0]
    ok("the room carries its size in metres",room["size"]==[10,3,8],room)
    j["name"]="Round trip"; room["size"]=[12,3.5,9]; room["name"]="Hall"
    # a file from outside the app (as Claude would hand back)
    await t.ev("window.__f=new File(["+json.dumps(json.dumps(j))+"],'x.previz.json',{type:'application/json'});0")
    await t.ev("goHome();0"); await t.wait(1500)
    await t.ev("openSceneFile(window.__f)"); await t.wait(2000)
    ok("Open scene file makes a NEW project",await t.ev("cur.type==='previz'&&cur.id!=='"+pid+"'&&cur.name.indexOf('Round trip')==0"))
    ok("with the edited room",await t.ev("(function(){var r=OBJS.filter(function(o){return o.prim&&o.prim.t==='room'})[0];return !!r&&r.name==='Hall'&&r.prim.w===12&&Math.abs((r.mesh.ext.x1-r.mesh.ext.x0)-12)<1e-4})()"))
    ok("and the light and camera",await t.ev("OBJS.some(function(o){return o.kind==='spot'})&&OBJS.some(function(o){return o.kind==='camera'})"))
    ok("the original project is untouched",await t.ev(f"dbAll().then(function(l){{var p=l.filter(function(x){{return x.id==='{pid}'}})[0];return p.objs.filter(function(o){{return o.prim&&o.prim.t==='room'}})[0].prim.w}})")==10)
    # ---- bad files never crash
    for bad in ["not json","{\"format\":\"other\"}","{\"format\":\"previz-scene\",\"objects\":[{\"type\":\"box\",\"size\":[\"x\",null,-5],\"position\":[1,\"a\"]},7,null]}"]:
        await t.ev("window.__f=new File(["+json.dumps(bad)+"],'b.json');0")
        await t.ev("goHome();0"); await t.wait(1200)
        await t.ev("openSceneFile(window.__f)"); await t.wait(1200)
    ok("a bad box is clamped, not rejected",await t.ev("OBJS.some(function(o){return o.prim&&o.prim.t==='box'&&o.prim.w>=0.01&&o.prim.h>=0.01&&o.prim.d>=0.01&&isFinite(o.pos[1])})"))
    # ---- reloading while in pre-viz keeps the mode and lists each project once
    await t.ev("goHome();0"); await t.wait(1200)
    await pg.reload(); await t.wait(1500)
    ok("a reload keeps the chosen editor without the launcher",await t.ev("$('launch').hidden&&APPMODE==='previz'"))
    nc=await t.ev("document.querySelectorAll('#grid .card:not(.new)').length")
    ids=await t.ev("dbAll().then(function(l){return l.filter(function(p){return p.type==='previz'}).length})")
    ok("each pre-viz project is listed exactly once",nc==ids and nc>=1,[nc,ids])
    ok("only one New project card",await t.ev("document.querySelectorAll('#grid .card.new').length")==1)
    # ---- the splats side is unchanged
    await t.ev("goHome();0"); await t.wait(1200)
    await pg.click("#homeSwitch"); await pg.click("#launchSplats"); await t.wait(600)
    ok("back in Splats, the splat project is there and the pre-viz ones are not",await t.ev("document.querySelectorAll('#grid .card:not(.new)').length")==1)
    t.errs=[e for e in t.errs if "Scene file" not in e and "scene file" not in e]
    return t.finish()
