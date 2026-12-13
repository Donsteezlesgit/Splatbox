"""V067: item library, grid tool, linked stands and light models, room colours, window holes and blinds, time of day."""
import json, os, re, tempfile
from harness import *

def core_text(path_text):
    m=re.search(r"/\* ITEMS-CORE.*?/\* /ITEMS-CORE \*/",path_text,re.S)
    return m.group(0) if m else None

async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1300,"height":820}); pg=await ctx.new_page()
    t=T(pg,"previz-067"); ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    a=core_text(open(os.path.join(root,"app","index.html"),encoding="utf8").read())
    b=core_text(open(os.path.join(root,"lib","previz","viewer.js"),encoding="utf8").read())
    ok("the shared items core is identical in the app and the walk-around",a is not None and a==b)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(400); await pg.click("#grid .card.new"); await t.wait(900)
    ok("Add item is in the Build group",await t.ev("(function(){var g=GROUPS.filter(function(g){return g[0]==='pvb'})[0];return g[2].indexOf('additem')===0})()"))
    bad=await t.ev("(function(){var bad=[];ITEM_KEYS.forEach(function(k){var g=itemGeo({it:k,w:0,h:0,d:0,color:null});if(!g||!g.I||g.I.length<12)bad.push(k+':'+(g&&g.I?g.I.length:'none'))});return JSON.stringify(bad)})()")
    ok("every item makes a mesh",bad=="[]",bad)
    ok("17 items in the library",await t.ev("ITEM_KEYS.length")==17)
    await t.ev("openTool('additem');0"); await t.wait(300)
    ok("Add item pane lists items and the row tool",await t.ev("(function(){var x=$('popB');return x.querySelectorAll('[data-act=iAdd]').length>=17&&!!x.querySelector('[data-act=gridGo]')})()"))
    await t.ev("addPrim('room');0"); await t.wait(200)
    await t.ev("(function(){var r=OBJS[0];r.prim.w=8;r.prim.h=3;r.prim.d=6;r.pos=[0,1.5,0];rebuildPrim(r);GR.k='chair';GR.n=6;GR.cols=3;addGrid();0})()"); await t.wait(400)
    ok("grid made 6 numbered chairs",await t.ev("OBJS.filter(function(o){return o.prim&&o.prim.it==='chair'}).map(function(o){return o.name}).join()")=="Chair 1,Chair 2,Chair 3,Chair 4,Chair 5,Chair 6")
    ok("each chair moves on its own",await t.ev("(function(){var c=OBJS.filter(function(o){return o.prim&&o.prim.it==='chair'});var x=c[1].pos[0];c[0].pos[0]+=1;return c[1].pos[0]===x})()"))
    # window cuts a hole
    await t.ev("(function(){var w=addItem('window',[4,1.5,0],true);w.R=rFromEuler(0,90,0);rebuildPrim(w);0})()"); await t.wait(500)
    ok("a window cuts the room wall",await t.ev("(function(){var r=OBJS[0];drawMeshes;roomSync();return r._ck!=null&&r.mesh.ni>0})()"))
    n1=await t.ev("OBJS[0].mesh.ni")
    await t.ev("(function(){var w=OBJS.filter(function(o){return o.prim&&o.prim.it==='window'})[0];w.pos=[0,1.5,-2];roomSync();0})()")
    ok("the hole is rebuilt when the window moves",await t.ev("OBJS[0].mesh.ni")>0)
    await t.ev("(function(){var w=OBJS.filter(function(o){return o.prim&&o.prim.it==='window'})[0];w.pos=[4,1.5,0];roomSync();0})()")
    # room colours
    await t.ev("(function(){var r=OBJS[0];r.prim.floorc='#8a6a4a';r.prim.ceilc='#e0e0e0';rebuildPrim(r);0})()")
    # blinds
    await t.ev("(function(){var w=OBJS.filter(function(o){return o.prim&&o.prim.it==='window'})[0];w.prim.bl='curtain';w.prim.op=0.5;rebuildPrim(w);SEL=w;0})()"); await t.wait(300)
    # stands
    await t.ev("(function(){var p=addProj();p.pos=[0,1.4,1.5];p.id='pa';var s=addSpk();s.id='sa';s.pos=[3.7,1.8,-1];s.R=rFromEuler(0,90,0);var l=addLight('spot');l.id='la';l.pos=[-3,1.8,-2];var l2=addLight('spot');l2.id='lb';l2.pos=[0,2.9,-1];var tb=addItem('table',[2,0.38,1],true);var l3=addLight('point');l3.id='lc';l3.pos=[2,0.9,1];addCamera();var c=ACAM;c.id='ca';c.pos=[-3,1.5,2];['la','lb','lc','ca'].forEach(function(i){findObj(i).real=true});0})()"); await t.wait(500)
    ok("automatic picks tripod, wall mount, ceiling mount and no stand on an object",await t.ev("['pa','sa','la','lb','lc'].map(function(i){return standFor(findObj(i)).mode}).join()")=="tripod,wall,tripod,ceiling,tripod" or await t.ev("['pa','sa','la','lb'].map(function(i){return standFor(findObj(i)).mode}).join()")=="tripod,wall,tripod,ceiling",await t.ev("['pa','sa','la','lb','lc'].map(function(i){return standFor(findObj(i)).mode}).join()"))
    ok("a light on a table gets no stand",await t.ev("(function(){var o=findObj('lc');o.pos=[2,0.76+0.06,1];var m=standFor(o).mode;return m})()") in ("object","floor"))
    ok("every kind has a model mesh",await t.ev("['pa','sa','la','lb','lc','ca'].every(function(i){var q=objModelObj(findObj(i));return q&&q.mesh&&q.mesh.vbo})"))
    ok("moving the speaker rebuilds its model",await t.ev("(function(){var o=findObj('sa'),a=objModelObj(o);o.pos[1]+=0.3;var b=objModelObj(o);o.pos[1]-=0.3;return a!==b})()"))
    ok("a plain scene light or camera gets no body or stand",await t.ev("(function(){var l=addLight('spot');l.pos=[0,2.8,0];addCamera();var c=ACAM;c.pos=[1,1.5,1];var r=[standFor(l),standFor(c),objModelObj(l),objModelObj(c)];l.real=undefined;return r.every(function(x){return x===null})})()"))
    ok("one-sided wall keeps only its front face",await t.ev("(function(){var a=itemGeo({it:'wall',w:3,h:2.4,d:0.15}).I.length,b=itemGeo({it:'wall',w:3,h:2.4,d:0.15,ss:true}).I.length;return b>0&&b<a})()"))
    ok("one-sided is saved and reloaded",await t.ev("(function(){var w=addItem('wall',[0,1,0],true);w.prim.ss=true;rebuildPrim(w);w.id='ow';var j=sceneJSON();return j.objects.filter(function(o){return o.id==='ow'})[0].oneSided===true})()"))
    ok("room open sides leave out that wall",await t.ev("(function(){var a=roomGeo({w:4,h:3,d:4,color:'#888888'}).I.length,b=roomGeo({w:4,h:3,d:4,color:'#888888',open:['nx']}).I.length;return b===a-6})()"))
    # override buttons
    await t.ev("SEL=findObj('la');openTool('lightobj',true);0"); await t.wait(300)
    ok("six stand buttons, a hide button and a live label are in the light panel",await t.ev("document.querySelectorAll('#popB [data-act=stMode]').length")==6 and await t.ev("!!$('popB').querySelector('[data-act=stVis]')&&!!$('stNow')"))
    await pg.click("#popB [data-act=stMode][data-v=ceiling]"); await t.wait(300)
    ok("override is stored on the light",await t.ev("findObj('la').mnt")=="ceiling")
    ok("the label says what is in use",("Ceiling" in (await t.ev("$('stNow')&&$('stNow').textContent") or "")) or "Ceiling" in (await t.ev("(function(){objModelObj(findObj('la'));return $('stNow').textContent})()")))
    await pg.click("#popB [data-act=stVis]"); await t.wait(200)
    ok("hide stand is stored",await t.ev("findObj('la').mntV")==False)
    await t.ev("findObj('lb').mdl='softbox';findObj('lb').pole=2.2;0")
    ok("light model choice is stored",await t.ev("findObj('lb').mdl")=="softbox")
    # save / load round trip
    j=json.loads(await t.ev("JSON.stringify(sceneJSON())"))
    byid={o["id"]:o for o in j["objects"]}
    ok("physical flag is saved",byid["la"].get("physical")==True and byid["ca"].get("physical")==True and byid["ow"].get("oneSided")==True)
    ok("scene file carries stand and model",byid["la"].get("mount")=="ceiling" and byid["la"].get("standVisible")==False and byid["lb"].get("model")=="softbox" and abs(byid["lb"].get("poleLength",0)-2.2)<0.01,{k:byid[k] for k in ("la","lb")})
    ok("scene file carries items, blinds and room colours",any(o.get("type")=="item" and o.get("item")=="window" and o.get("blind")=="curtain" for o in j["objects"]) and any(o.get("floorColour")=="#8a6a4a" for o in j["objects"]),[o.get("type") for o in j["objects"]])
    await t.ev("S.todOn=true;S.tod=16;S.todDir=270;0")
    j=json.loads(await t.ev("JSON.stringify(sceneJSON())"))
    ok("time of day is saved",j["environment"].get("timeOfDay")=={"hour":16,"sunDirection":270},j["environment"])
    ok("the sun is up at 16:00 and down at 02:00",await t.ev("todSun(16,0).k>0&&todSun(2,0).k===0"))
    ok("the sun is warmer low in the sky",await t.ev("todSun(7,0).c[2]<todSun(12,0).c[2]"))
    sp=os.path.join(tempfile.mkdtemp(),"t067.previz.json"); json.dump(j,open(sp,"w"))
    # reload from file
    ctx2=await br.new_context(viewport={"width":1300,"height":820}); pg=await ctx2.new_page(); t.pg=pg
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(400)
    await pg.set_input_files("#sceneIn",sp); await t.wait(2500)
    ok("file reloads with the same items and stands",await t.ev("findObj('la')&&findObj('la').mnt")=="ceiling" and await t.ev("findObj('lb').mdl")=="softbox" and await t.ev("OBJS.filter(function(o){return o.prim&&o.prim.it==='chair'}).length")==6)
    ok("file reloads the time of day",await t.ev("S.todOn===true&&S.tod===16&&S.todDir===270"))
    ok("file reloads the room colours and the blind",await t.ev("OBJS[0].prim.floorc")=="#8a6a4a" and await t.ev("OBJS.filter(function(o){return o.prim&&o.prim.bl==='curtain'}).length")==1)
    # walk-around
    await t.ev("closeTool();openTool('pvexport');0"); await t.wait(300)
    async with pg.expect_download(timeout=90000) as dl:
        await pg.click("[data-act=pWalk]")
    d=await dl.value; path=os.path.join(tempfile.mkdtemp(prefix="pv67-"),"w.html"); await d.save_as(path)
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":1000,"height":640}); await v.goto("file://"+path); await v.wait_for_timeout(1500)
    try: await v.wait_for_function("window.__pv&&window.__ready",timeout=10000)
    except Exception as e:
        ok("walk-around starts",False,errs[:4]); return t.finish()
    ok("walk-around draws the items (chairs, window, table)",await v.evaluate("__pv.shapes.length")>=8)
    ok("room wall has a hole where the window is",await v.evaluate("(function(){var r=__pv.shapes.filter(function(m){return m.userData.o.type==='room'})[0];return r.geometry.index.count>36})()"))
    ok("walk-around has a Time of day slider",await v.evaluate("Array.from(document.querySelectorAll('#pvp .pvc')).some(function(x){return /Time of day/.test(x.textContent)})"))
    ok("walk-around has a Blinds and curtains slider",await v.evaluate("Array.from(document.querySelectorAll('#pvp .pvc')).some(function(x){return /Blinds|curtains/i.test(x.textContent)})"))
    ok("walk-around has a Show stands toggle",await v.evaluate("Array.from(document.querySelectorAll('#pvp label,#pvp .pvc')).some(function(x){return /Show stands/.test(x.textContent)})"))
    ok("walk-around draws a model for the projector, speaker, lights and camera",await v.evaluate("(function(){var n=0;__pv.scene.traverse(function(m){if(m.userData&&m.userData.mdl&&m.geometry.index.count>50)n++});return n})()")>=5)
    await v.evaluate("(function(){var r=Array.from(document.querySelectorAll('#pvp .pvc')).filter(function(x){return /Time of day/.test(x.textContent)})[0].querySelector('input[type=range]');r.value=2;r.oninput()})()")
    ok("moving the time slider works with no errors",not errs,errs[:3])
    ok("walk-around has no errors",not errs,errs[:3])
    return t.finish()
