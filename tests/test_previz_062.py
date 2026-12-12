"""V062: Pre-viz cleanup, projector test grid and on/off, auto-aim, walk-around sliders editor, notes and labels, measure, fixtures in the beam."""
import json, os, re, tempfile
from harness import *

def scene():
    o=[]
    def add(i,n,t,p,**k):
        d={"id":i,"name":n,"type":t,"position":p,"rotationDeg":[0,0,0],"visible":True}; d.update(k); o.append(d)
    add("room","Room","room",[0,2.2,0],size=[12,4.4,12],colour="#8c9197")
    for k in range(6): add("ball-%d"%(k+1),"Ball %d"%(k+1),"sphere",[k*0.7-1.7,4.2,0],size=[0.45,0.45,0.45],colour="#eeeeee")
    add("pa","Projector A","projector",[0,0.4,-3],projector={"throwRatio":0.5,"aspect":1.778,"shiftX":0,"shiftY":0.65,"rollDeg":0,"lumens":4200,"beamLength":6},label="Projector A label")
    add("pb","Projector B","projector",[0,0.4,3],projector={"throwRatio":0.5,"aspect":1.778,"shiftX":0,"shiftY":0.65,"rollDeg":0,"lumens":4200,"beamLength":6,"off":True,"testGrid":False})
    add("cam","Cam","camera",[0,1.6,5.5],fov=60)
    return {"format":"previz-scene","version":1,"name":"t062","units":"metres","up":"Y","environment":{"background":"#0a0c0d","ambient":0.45},"objects":o,
            "notes":"Call notes here","controls":[{"type":"count","label":"Balls","targets":["Ball*"]}]}

async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1300,"height":820},accept_downloads=True); pg=await ctx.new_page()
    t=T(pg,"previz-062"); ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    sp=os.path.join(tempfile.mkdtemp(),"t062.previz.json"); json.dump(scene(),open(sp,"w"))
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(400)
    # ---- cleanup
    ok("Pre-viz hides the Look tools",await t.ev("GROUPS.filter(function(g){return g[0]==='look'})[0][2].length===0&&Array.prototype.some.call(rail.children,function(b){return b.dataset.tool==='look'&&b.style.display==='none'})"))
    ok("Add has Shapes, sliders, notes, measure but no splat Bring in",await t.ev("(function(){var a=GROUPS[0][2];return a.indexOf('add')<0&&a.indexOf('addshape')>=0&&a.indexOf('sliders')>=0&&a.indexOf('notes')>=0&&a.indexOf('measure')>=0})()"))
    ok("Light the splats and Display are gone",await t.ev("GROUPS.every(function(g){return g[2].indexOf('lighting')<0&&g[2].indexOf('display')<0})"))
    await pg.set_input_files("#sceneIn",sp); await t.wait(2500)
    await t.ev("closeTool();openTool('addshape');0"); await t.wait(300)
    ok("Shapes has a 3D model import button",await t.ev("!!document.querySelector('#popB [data-act=oAddMesh]')"))
    # ---- test grid and off
    ok("a projector without a picture throws the test grid",await t.ev("(function(){var m=pjMedia(findObj('pa'));return !!(m&&m.grid&&m.ready)})()"))
    ok("an off projector is not active, the other is",await t.ev("pjActive().map(function(a){return a.o.id}).join()")=="pa")
    ok("the file's off and testGrid false are read",await t.ev("findObj('pb').pj.off===true&&findObj('pb').pj.test===false"))
    await t.ev("SEL=findObj('pa');closeTool();openTool('lightobj');0"); await t.wait(400)
    ok("projector panel shows the on/off and grid buttons",await t.ev("!!document.querySelector('#popB [data-act=pjOff]')&&!!document.querySelector('#popB [data-act=pjGrid]')"))
    await pg.click("#popB [data-act=pjOff]"); await t.wait(300)
    ok("Turn projector off works from the panel",await t.ev("findObj('pa').pj.off===true&&pjActive().length===0"))
    ok("the panel says it is off",await t.ev("/This projector is off/.test($('popB').textContent)"))
    await pg.click("#popB [data-act=pjOff]"); await t.wait(300)
    ok("and on again",await t.ev("!findObj('pa').pj.off&&pjActive().length===1"))
    await pg.click("#popB [data-act=pjGrid]"); await t.wait(300)
    ok("Hide test grid: the projector shows nothing without a picture",await t.ev("pjMedia(findObj('pa'))===null&&pjActive().length===0"))
    await pg.click("#popB [data-act=pjGrid]"); await t.wait(300)
    ok("Show test grid brings it back",await t.ev("pjMedia(findObj('pa')).grid===true"))
    await pg.set_input_files("#objPic","/tmp/quad.png"); await t.wait(1200)
    ok("a picture replaces the grid by itself",await t.ev("(function(){var m=pjMedia(findObj('pa'));return !!m&&!m.grid})()"))
    await t.ev("closeTool();openTool('lightobj');0"); await t.wait(300)
    await pg.click("#popB [data-act=pjGrid]"); await t.wait(300)
    ok("the grid can be brought back over a picture",await t.ev("pjMedia(findObj('pa')).grid===true&&!!findObj('pa').blob"))
    # ---- scene file round trip of off / grid / label / notes / controls
    j=json.loads(await t.ev("JSON.stringify(sceneJSON())"))
    pbj=[x for x in j["objects"] if x["id"]=="pb"][0]["projector"]; paj=[x for x in j["objects"] if x["id"]=="pa"][0]
    ok("scene file keeps off and testGrid",pbj.get("off") is True and pbj.get("testGrid") is False and paj["projector"].get("testGrid") is True,[pbj,paj["projector"]])
    ok("scene file keeps label, notes and sliders",paj.get("label")=="Projector A label" and j.get("notes")=="Call notes here" and len(j.get("controls",[]))==1)
    # ---- auto aim
    await t.ev("SEL=findObj('pa');closeTool();openTool('lightobj');0"); await t.wait(300)
    await t.ev("document.getElementById('pjAimSel').value='g:Ball'")
    ok("the aim list offers all Balls as one target",await t.ev("Array.prototype.some.call(document.getElementById('pjAimSel').options,function(o){return o.value==='g:Ball'&&/All Ball \\(6\\)/.test(o.textContent)})"))
    await pg.click("#popB [data-act=pjAim]"); await t.wait(400)
    err=await t.ev("""(function(){var p=findObj('pa'),R1=pjRect(p,1),W=worldOf(p),m=[0,0,0];OBJS.forEach(function(q){if(q.name.indexOf('Ball')===0){m[0]+=q.pos[0]/6;m[1]+=q.pos[1]/6;m[2]+=(q.pos[2]+ZC)/6}});
      var d=[R1.c[0]-W[0],R1.c[1]-W[1],R1.c[2]-W[2]],e=[m[0]-W[0],m[1]-W[1],m[2]-W[2]],l=Math.hypot.apply(null,d),n=Math.hypot.apply(null,e);return Math.acos(Math.min(1,(d[0]*e[0]+d[1]*e[1]+d[2]*e[2])/(l*n)))*180/Math.PI})()""")
    ok("aiming puts the middle of the picture on the middle of the balls",err<0.01,err)
    ok("aiming did not move or change the lens shift",await t.ev("(function(){var p=findObj('pa');return p.pos[1]===0.4&&p.pos[2]===-3&&pjGet(p,'shy')===0.65})()"))
    await t.ev("var q=findObj('pa');q.R=rotFromTo([0,1,0],[0,0,1]);0")
    await t.ev("pjAimAt(findObj('pa'),[5,3,1]);0")
    err2=await t.ev("""(function(){var p=findObj('pa'),R1=pjRect(p,1),W=worldOf(p),T=[5,3,1],d=[R1.c[0]-W[0],R1.c[1]-W[1],R1.c[2]-W[2]],e=[T[0]-W[0],T[1]-W[1],T[2]-W[2]],l=Math.hypot.apply(null,d),n=Math.hypot.apply(null,e);return Math.acos(Math.min(1,(d[0]*e[0]+d[1]*e[1]+d[2]*e[2])/(l*n)))*180/Math.PI})()""")
    ok("aiming at a sideways point also lands on it",err2<0.01,err2)
    # ---- fixtures in the beam
    await t.ev("pjAimAt(findObj('pa'),[0,4.4,-0.4+ZC]);0")
    await t.ev("addPrim('box');SEL.name='Light fixture 1';SEL.pos=[0,3.9,0];SEL.vis=true;0")
    ok("a fixture in the beam is named in the coverage text",await t.ev("/1 fixture in the beam: Light fixture 1/.test(pjCovHtml(findObj('pa')))"),await t.ev("pjCovHtml(findObj('pa')).slice(-300)"))
    await t.ev("SEL.pos=[8,3.9,5];0")
    ok("a fixture well out of the beam is not named",await t.ev("!/fixture/.test(pjCovHtml(findObj('pa')).replace(/Light fixture/g,''))&&pjCover(findObj('pa')).block.length===0"))
    await t.ev("removeObj(SEL,true);0")
    # ---- sliders editor (real clicks)
    await t.ev("closeTool();openTool('sliders');0"); await t.wait(400)
    ok("the slider list shows the file's slider",await t.ev("/Balls/.test($('popB').textContent)&&/Sliders in the walk-around \\(1\\)/.test($('popB').textContent)"))
    await pg.select_option("#popB [data-ctl=type]","move"); await t.wait(300)
    await pg.fill("#popB [data-ctl=label]","Balls across"); await pg.fill("#popB [data-ctl=targets]","Ball*"); await pg.select_option("#popB [data-ctl=axis]","x"); await t.wait(200)
    await pg.fill("#popB [data-ctl=min]","-2"); await pg.fill("#popB [data-ctl=max]","2"); await pg.fill("#popB [data-ctl=step]","0.5")
    await pg.click("#popB [data-act=ctlSave]"); await t.wait(400)
    c=await t.ev("JSON.stringify(cur.controls)"); cj=json.loads(c)
    ok("Add slider saved a move slider with its range",len(cj)==2 and cj[1]=={"type":"move","label":"Balls across","targets":["Ball*"],"axis":"x","min":-2,"max":2,"step":0.5},c)
    await t.ev("CTLD.label='Nothing';CTLD.targets='Nope*';CTLD.type='toggle';0"); await t.ev("openTool('sliders',true);0"); await t.wait(200)
    await pg.click("#popB [data-act=ctlSave]"); await t.wait(300)
    ok("a slider that matches no shapes is refused",await t.ev("cur.controls.length")==2)
    await pg.click("#popB [data-act=ctlEdit][data-i='1']"); await t.wait(300)
    await pg.fill("#popB [data-ctl=label]","Balls sideways"); await pg.click("#popB [data-act=ctlSave]"); await t.wait(300)
    ok("Edit changes the slider in place",await t.ev("cur.controls.length===2&&cur.controls[1].label==='Balls sideways'"))
    await pg.click("#popB [data-act=ctlDel][data-i='0']"); await t.wait(300)
    ok("Delete removes a slider",await t.ev("cur.controls.length===1&&cur.controls[0].label==='Balls sideways'"))
    await t.ev("SEL=findObj('ball-2');0"); await t.ev("CTLD={i:-1,type:'toggle',label:'',targets:'',axis:'x',min:'',max:'',step:''};openTool('sliders',true);0"); await t.wait(200)
    await pg.click("#popB [data-act=ctlUse]"); await t.wait(300)
    ok("Use the selected object turns Ball 2 into Ball*",await t.ev("CTLD.targets==='Ball*'"),await t.ev("CTLD.targets"))
    # ---- notes and labels
    await t.ev("SEL=findObj('ball-1');closeTool();openTool('notes');0"); await t.wait(300)
    await pg.fill("#popB [data-nt]","Venue is tight"); await t.wait(200)
    ok("typing in Notes saves them in the project",await t.ev("cur.notes")=="Venue is tight")
    await pg.fill("#popB [data-lbl]","First balloon"); await t.wait(200)
    ok("typing a label puts it on the object",await t.ev("findObj('ball-1').label")=="First balloon")
    j=json.loads(await t.ev("JSON.stringify(sceneJSON())"))
    ok("notes and label reach the scene file",j.get("notes")=="Venue is tight" and [x for x in j["objects"] if x["id"]=="ball-1"][0].get("label")=="First balloon")
    # ---- measure
    await t.ev("closeTool();openTool('measure');0"); await t.wait(300)
    await t.ev("MS.a='pa';MS.b='ball-1';MS.cables='4, 12';openTool('measure',true);0"); await t.wait(300)
    txt=await t.ev("$('popB').textContent")
    ok("Measure shows straight, floor and cable answer",bool(re.search(r"Straight line\s*\d",txt)) and "A 12 m cable covers it" in txt,txt[-300:])
    # ---- open as a project keeps all of it; update from file changes label and off
    j2=json.loads(await t.ev("JSON.stringify(sceneJSON())"))
    for x in j2["objects"]:
        if x["id"]=="pa": x["label"]="Renamed label"; x["projector"]["off"]=True
    j2["notes"]="Updated notes"
    up=os.path.join(tempfile.mkdtemp(),"u.previz.json"); json.dump(j2,open(up,"w"))
    await t.ev("closeTool();openTool('addshape');0"); await t.wait(300)
    await pg.set_input_files("#sceneUpd",up); await t.wait(1200)
    ok("the update preview mentions notes",await t.ev("/Notes/.test($('popB').textContent)"))
    await t.ev("updApply(false);0"); await t.wait(1500)
    ok("update from file changed label, off and notes",await t.ev("findObj('pa').label==='Renamed label'&&findObj('pa').pj.off===true&&cur.notes==='Updated notes'"))
    await t.ev("undoDo();0"); await t.wait(600)
    ok("and one undo puts the notes back",await t.ev("cur.notes")=="Venue is tight",await t.ev("cur.notes"))
    # ---- walk-around has labels, notes, sliders, grid, off
    await t.ev("closeTool();openTool('addshape');0"); await t.wait(300)
    async with pg.expect_download(timeout=90000) as dl:
        await pg.click("[data-act=pWalk]")
    d=await dl.value; path=os.path.join(tempfile.mkdtemp(prefix="pv62-"),"w.html"); await d.save_as(path)
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":1000,"height":640}); await v.goto("file://"+path); await v.wait_for_timeout(1200)
    await v.wait_for_function("window.__pv&&window.__ready",timeout=10000)
    btns=await v.evaluate("Array.from(document.querySelectorAll('#pvb button')).map(function(b){return b.textContent})")
    ok("walk-around has Labels, Notes and Controls buttons",all(x in btns for x in ["Labels","Notes","Controls"]),btns)
    ok("walk-around labels are on screen",await v.evaluate("Array.from(document.querySelectorAll('.pvl')).filter(function(d){return d.style.display==='block'}).length")>=1)
    ok("notes panel carries the notes",await v.evaluate("Array.from(document.querySelectorAll('.pvn')).some(function(d){return d.textContent==='Venue is tight'})"))
    ok("a projector with a picture shows the test grid because testGrid is true, an off one is not lit",await v.evaluate("__pv.pjMed.length===1&&__pv.pjMed[0].ready&&__pv.pjMed[0].o.id==='pa'")
       ,await v.evaluate("__pv.pjMed.map(function(m){return [m.o.id,m.ready]})"))
    ok("walk-around has no errors",not errs,errs[:3])
    # ---- back in Splats mode everything returns
    await t.ev("setAppMode('splats');0")
    ok("splat editor gets its tools back",await t.ev("GROUPS[0][2].indexOf('add')>=0&&GROUPS[1][2].length===4&&Array.prototype.every.call(rail.children,function(b){return b.style.display!=='none'})"))
    await t.ev("setAppMode('previz');0")
    ok("no page errors",not t.errs,t.errs[:3])
    return t.finish()
