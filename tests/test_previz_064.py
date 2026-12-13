"""V064: the Pre-viz rail and panels in working order, grouped and searchable Objects list."""
import json, os, tempfile
from harness import *
from test_previz_063 import scene

async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1300,"height":820}); pg=await ctx.new_page()
    t=T(pg,"previz-064"); ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    sp=os.path.join(tempfile.mkdtemp(),"t064.previz.json"); json.dump(scene(),open(sp,"w"))
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(400)
    await pg.set_input_files("#sceneIn",sp); await t.wait(2500)
    G=json.loads(await t.ev("JSON.stringify(GROUPS.map(function(g){return [g[1],g[2]]}))"))
    names=[g[0] for g in G]
    ok("six rail buttons in working order",names==["Build","Projectors","Notes","Sliders","View","Export"] and await t.ev("rail.children.length")==6,names)
    want={"Build":["additem","addshape","addlight","addcam"],"Projectors":["pvproj","pvkit","measure"],"Notes":["notes","pvjob"],"Sliders":["sliders"],"View":["freeview","pvroom","pvlabels","helpers"],"Export":["pvexport","file","capture","hist"]}
    ok("each group holds the right sections",all(dict(G)[k]==v for k,v in want.items()),G)
    # every section of every group opens and has content
    bad=[]
    for g,secs in want.items():
        for sct in secs:
            n=await t.ev("(function(){closeTool();var ok=openTool('%s');return ok?$('popB').textContent.length:-1})()"%sct)
            if n<20: bad.append((sct,n))
    ok("every section opens with content",not bad,bad)
    ok("Shapes now only holds shapes",await t.ev("(function(){openTool('addshape');var x=$('popB').textContent;return /Add box/.test(x)&&!/Scene file/.test(x)&&!/Kit list/.test(x)&&!/Job folder/.test(x)})()"))
    ok("Add projector and speaker are under Projectors",await t.ev("(function(){openTool('pvproj');return !!$('popB').querySelector('[data-act=oAddProj]')&&!!$('popB').querySelector('[data-act=oAddSpk]')})()"))
    ok("Lights no longer carry the projector buttons",await t.ev("(function(){openTool('addlight');return !$('popB').querySelector('[data-act=oAddProj]')&&!!$('popB').querySelector('[data-act=oAddSun]')})()"))
    ok("Export section has the four export buttons",await t.ev("(function(){openTool('pvexport');return ['pSave','pWalk','pGlb','pRec','updPick'].every(function(a){return !!$('popB').querySelector('[data-act='+a+']')})})()"))
    ok("Labels toggle lives under View",await t.ev("(function(){openTool('pvlabels');return !!$('popB').querySelector('[data-act=lblToggle]')})()"))
    l0=await t.ev("LBLON")
    await pg.click("#popB [data-act=lblToggle]"); await t.wait(200)
    ok("and it switches labels",await t.ev("LBLON")==(not l0))
    # rail click opens first section
    await t.ev("closeTool();0"); await pg.click("#rail [data-tool=pvk]"); await t.wait(300)
    ok("clicking Projectors opens it",await t.ev("curGroup")=="pvk" and "Projectors" in await t.ev("$('popT').textContent"))
    # objects list
    await t.ev("closeTool();0")
    ok("5 chairs fold into one row",await t.ev("document.querySelectorAll('#outlB .ogh').length")==1 and await t.ev("document.querySelectorAll('#outlB .orw').length")==6,await t.ev("document.querySelectorAll('#outlB .orw').length"))
    ok("the folded row says Chairs (5)",await t.ev("/Chairs/.test(document.querySelector('#outlB .ogh').textContent)&&/\\(5\\)/.test(document.querySelector('#outlB .ogh').textContent)"))
    await pg.click("#outlB .ogt"); await t.wait(200)
    ok("clicking it opens the five chairs",await t.ev("document.querySelectorAll('#outlB .orw').length")==11)
    await pg.click("#outlB .ogt"); await t.wait(200)
    await pg.click("#outlB [data-ogv]"); await t.wait(200)
    ok("its eye hides all five",await t.ev("OBJS.filter(function(o){return /^Chair/.test(o.name)}).every(function(o){return !o.vis})"))
    await pg.click("#outlB [data-ogv]"); await t.wait(200)
    ok("and shows them again",await t.ev("OBJS.filter(function(o){return /^Chair/.test(o.name)}).every(function(o){return o.vis})"))
    await pg.fill("#outlQ","proj"); await t.wait(300)
    ok("search shows only matching rows",await t.ev("document.querySelectorAll('#outlB .orw').length")==2 and await t.ev("document.querySelectorAll('#outlB .ogh').length")==0)
    await pg.fill("#outlQ","zzz"); await t.wait(300)
    ok("no match says so",await t.ev("/Nothing matches/.test($('outlB').textContent)"))
    await pg.fill("#outlQ",""); await t.wait(300)
    ok("clearing brings the list back",await t.ev("document.querySelectorAll('#outlB .orw').length")==6)
    # selecting a chair opens its group
    await t.ev("SEL=OBJS.filter(function(o){return o.name==='Chair 3'})[0];renderOutl(true);0"); await t.wait(300)
    ok("picking a chair in the view opens its group",await t.ev("document.querySelectorAll('#outlB .orw').length")>=11)
    # Splats mode keeps the plain list and old rail
    await t.ev("setAppMode('splats');0"); await t.wait(300)
    ok("Splats mode: old rail and plain list",await t.ev("GROUPS.map(function(g){return g[1]}).join()")=="Add,Look,Scene,File" and await t.ev("document.querySelectorAll('#outlB .ogh').length")==0 and await t.ev("$('outlQ').hidden"))
    await t.ev("setAppMode('previz');0")
    sw=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","app","sw.js")).read()
    ok("service worker asks the network first for the walk-around files",("lib\\/previz" in sw) and "no-cache" in sw)
    ok("no page errors",not t.errs,t.errs[:3])
    return t.finish()
