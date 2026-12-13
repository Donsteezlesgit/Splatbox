"""V063: projector sliders (editor and walk-around), base sliders."""
import json, os, re, tempfile
from harness import *

def scene():
    o=[]
    def add(i,n,t,p,**k):
        d={"id":i,"name":n,"type":t,"position":p,"rotationDeg":[0,0,0],"visible":True}; d.update(k); o.append(d)
    add("room","Room","room",[0,2.2,0],size=[12,4.4,12],colour="#8c9197")
    add("wall","Screen wall","box",[0,1.5,3],size=[8,4,0.2],colour="#dddddd")
    add("stage","Stage","box",[0,0.3,0],size=[4,0.6,3],colour="#555555")
    for k in range(5): add("ch-%d"%(k+1),"Chair %d"%(k+1),"box",[k*0.7-1.7,0.25,1],size=[0.4,0.5,0.4],colour="#aa8855")
    add("pa","Projector A - Optoma","projector",[0,0.4,-3],projector={"throwRatio":0.5,"aspect":1.778,"shiftX":0,"shiftY":0.65,"rollDeg":0,"lumens":4200,"beamLength":6})
    add("pb","Projector B - Optoma","projector",[1,0.4,-3],projector={"throwRatio":0.5,"aspect":1.778,"shiftX":0,"shiftY":0.65,"rollDeg":0,"lumens":4200,"beamLength":6})
    add("cam","Cam","camera",[0,1.6,-5.5],fov=60)
    return {"format":"previz-scene","version":1,"name":"t063","units":"metres","up":"Y","environment":{"background":"#0a0c0d","ambient":0.45},"objects":o}

async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1300,"height":820},accept_downloads=True); pg=await ctx.new_page()
    t=T(pg,"previz-063"); ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    sp=os.path.join(tempfile.mkdtemp(),"t063.previz.json"); json.dump(scene(),open(sp,"w"))
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(400)
    await pg.set_input_files("#sceneIn",sp); await t.wait(2500)
    await t.ev("pjAimAt(findObj('pa'),worldOf(findObj('wall')));pjAimAt(findObj('pb'),worldOf(findObj('wall')));0"); await t.wait(300)
    # ---- base sliders
    await t.ev("closeTool();openTool('sliders');0"); await t.wait(300)
    ok("the panel has the base sliders button",await t.ev("!!document.querySelector('#popB [data-act=ctlBase]')"))
    await pg.click("#popB [data-act=ctlBase]"); await t.wait(500)
    L=json.loads(await t.ev("JSON.stringify(cur.controls)"))
    ok("base set: 8 sliders per projector, a count for chairs, toggles for big things",
       len([c for c in L if c["type"]=="projector"])==16 and any(c["type"]=="count" and c["targets"]==["Chair*"] for c in L) and any(c["type"]=="toggle" and c["targets"]==["Screen wall"] for c in L) and not any(c["targets"]==["Room"] for c in L),
       [(c["type"],c.get("prop"),c["targets"]) for c in L][:8])
    await pg.click("#popB [data-act=ctlBase]"); await t.wait(400)
    ok("pressing it again adds nothing",len(json.loads(await t.ev("JSON.stringify(cur.controls)")))==len(L))
    # ---- add one by hand through the panel
    await t.ev("CTLD={i:-1,type:'projector',label:'',targets:'',axis:'x',prop:'x',aim:'yes',min:'',max:'',step:''};openTool('sliders',true);0"); await t.wait(300)
    await t.ev("SEL=findObj('pa');0")
    await pg.click("#popB [data-act=ctlUse]"); await t.wait(300)
    ok("Use the selected object picks the projector",await t.ev("CTLD.targets")=="Projector A - Optoma",await t.ev("CTLD.targets"))
    await pg.select_option("#popB [data-ctl=prop]","throw"); await t.wait(300)
    await pg.fill("#popB [data-ctl=label]","Hand made zoom"); await pg.click("#popB [data-act=ctlSave]"); await t.wait(400)
    ok("saved with prop throw",await t.ev("cur.controls[cur.controls.length-1].prop")=="throw")
    ok("a shape cannot be picked for a projector slider",await t.ev("(function(){SEL=findObj('stage');CTLD.targets='Stage';return ctlCount(CTLD.targets,'projector')})()")==0)
    # ---- scene file round trip
    j=json.loads(await t.ev("JSON.stringify(sceneJSON())"))
    ok("scene file carries projector sliders",len([c for c in j["controls"] if c["type"]=="projector"])==17)
    # ---- walk-around
    await t.ev("closeTool();openTool('pvexport');0"); await t.wait(300)
    async with pg.expect_download(timeout=90000) as dl:
        await pg.click("[data-act=pWalk]")
    d=await dl.value; path=os.path.join(tempfile.mkdtemp(prefix="pv63-"),"w.html"); await d.save_as(path)
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":1000,"height":640}); await v.goto("file://"+path); await v.wait_for_timeout(1200)
    try: await v.wait_for_function("window.__pv&&window.__ready",timeout=10000)
    except Exception as e:
        ok("walk-around starts",False,errs[:4]); return t.finish()
    n=await v.evaluate("document.querySelectorAll('#pvp .pvc').length")
    ok("walk-around lists every slider",n>=len(j["controls"])-1,n)
    labs=await v.evaluate("Array.from(document.querySelectorAll('#pvp .pvc')).map(function(r){var l=r.querySelector(':scope>label')||r.querySelector('span');return r.closest('details').querySelector('summary').textContent+': '+l.textContent})")
    ok("projector sliders sit in a section named for the projector",any("Projector A: Move up" in l for l in labs),labs[:6])
    def idx(name): return labs.index(name)
    # aim check helper: dot of centre ray with direction to the original target
    JS="""(function(){var o=__pv.projs[0],c=__pv.pjCentre(o),T=o._T,p=o.position,d=[T[0]-p[0],T[1]-p[1],T[2]-p[2]],l=Math.hypot(d[0],d[1],d[2]);return [c[0]*d[0]/l+c[1]*d[1]/l+c[2]*d[2]/l,p[0],p[1],p[2]]})()"""
    async def setv(name,val):
        i=idx(name)
        await v.evaluate("(function(i,val){var r=document.querySelectorAll('#pvp .pvc')[i].querySelector('input');if(r.type==='checkbox'){r.checked=val;}else{r.value=val}r.dispatchEvent(new Event('input'))})(%d,%s)"%(i,json.dumps(val)))
    before=await v.evaluate("__pv.projs[0].position.slice()")
    await setv("Projector A: Move across",1.5); await v.wait_for_timeout(200)
    r=await v.evaluate(JS)
    ok("moving a projector across moves it by 1.5",abs(r[1]-(before[0]+1.5))<1e-6,r)
    ok("and the picture centre still points at the target",r[0]>0.99999,r[0])
    await setv("Projector A: Move up",0.8); await setv("Projector A: Move along",-1.0); await v.wait_for_timeout(200)
    r=await v.evaluate(JS)
    ok("moving up and back keeps it aimed",r[0]>0.99999 and abs(r[2]-(before[1]+0.8))<1e-6 and abs(r[3]-(before[2]-1.0))<1e-6,r)
    await setv("Projector A: Throw ratio",1.2); await v.wait_for_timeout(200)
    ok("changing the zoom keeps it aimed and sets throw",(await v.evaluate(JS))[0]>0.99999 and await v.evaluate("__pv.projs[0].projector.throwRatio")==1.2)
    await setv("Projector A: Lens shift up or down",0.3); await v.wait_for_timeout(200)
    ok("changing lens shift keeps it aimed",(await v.evaluate(JS))[0]>0.99999 and await v.evaluate("__pv.projs[0].projector.shiftY")==0.3)
    await setv("Projector A: Brightness",1500)
    ok("brightness sets lumens",await v.evaluate("__pv.projs[0].projector.lumens")==1500)
    await setv("Projector A: On or off",False)
    ok("off switches it off",await v.evaluate("__pv.projs[0].projector.off")==True)
    ok("beam outline follows the move",await v.evaluate("Math.abs(__pv.projs[0]._ls.geometry.getAttribute('position').array[0]-__pv.projs[0].position[0])<5"))
    ok("projector B was not touched",await v.evaluate("__pv.projs[1].position[0]")==1)
    await v.evaluate("__pv.render&&__pv.render()")
    # ---- layout and number boxes (V064)
    ok("Controls open by default on a wide screen",await v.evaluate("document.getElementById('pvp').style.display==='block'"))
    ok("sections: Room light, Projector A, Projector B, Room and set, Counts",await v.evaluate("Array.from(document.querySelectorAll('#pvp summary')).map(function(s){return s.textContent}).join('|')")=="Room light and stands|Projector A|Projector B|Room and set|Counts",await v.evaluate("Array.from(document.querySelectorAll('#pvp summary')).map(function(s){return s.textContent}).join('|')"))
    ok("every slider has a number box beside it",await v.evaluate("Array.from(document.querySelectorAll('#pvp .pvr')).every(function(r){return !!r.querySelector('input[type=number]')})"))
    i=idx("Projector A: Move across")
    nb="document.querySelectorAll('#pvp .pvc')[%d].querySelector('input[type=number]')"%i
    await v.evaluate("(function(){var n=%s;n.value='2';n.dispatchEvent(new Event('change'))})()"%nb)
    r=await v.evaluate(JS)
    ok("typing 2 in the box moves the projector 2 m and keeps it aimed",abs(r[1]-(before[0]+2))<1e-6 and r[0]>0.99999,r)
    ok("the slider follows the box",await v.evaluate("document.querySelectorAll('#pvp .pvc')[%d].querySelector('input[type=range]').value"%i)=="2")
    await v.evaluate("(function(){var n=%s;n.value='99';n.dispatchEvent(new Event('change'))})()"%nb)
    ok("a value past the end is held at the end",await v.evaluate("%s.value"%nb)=="3.00",await v.evaluate("%s.value"%nb))
    await v.evaluate("(function(){var r=document.querySelectorAll('#pvp .pvc')[%d].querySelector('input[type=range]');r.value='-1';r.dispatchEvent(new Event('input'))})()"%i)
    ok("dragging the slider updates the box",await v.evaluate("%s.value"%nb)=="-1.00")
    ok("toggle rows keep the label and checkbox on one line",await v.evaluate("(function(){var r=document.querySelector('#pvp label.pvc');var a=r.querySelector('span').getBoundingClientRect(),b=r.querySelector('input').getBoundingClientRect();return Math.abs((a.top+a.height/2)-(b.top+b.height/2))<6})()"))
    ok("panel and button bar do not overlap",await v.evaluate("(function(){var p=document.getElementById('pvp').getBoundingClientRect(),b=document.getElementById('pvb').getBoundingClientRect();return p.left>=b.right-1||p.top>=b.bottom-1||p.bottom<=b.top+1})()"))
    ok("every button is on screen",await v.evaluate("Array.from(document.querySelectorAll('#pvb button')).every(function(b){var r=b.getBoundingClientRect();return r.right<=innerWidth+1&&r.left>=-1&&r.bottom<=innerHeight+1})"))
    await v.set_viewport_size({"width":480,"height":800}); await v.wait_for_timeout(400)
    ok("on a phone the panel is a sheet above the buttons",await v.evaluate("(function(){var p=document.getElementById('pvp').getBoundingClientRect(),b=document.getElementById('pvb').getBoundingClientRect();return p.bottom<=b.top+2&&p.width>=innerWidth-24&&Array.from(document.querySelectorAll('#pvb button')).every(function(x){var r=x.getBoundingClientRect();return r.right<=innerWidth+1})})()"))
    ok("walk-around has no errors",not errs,errs[:3])
    ok("no page errors",not t.errs,t.errs[:3])
    return t.finish()
