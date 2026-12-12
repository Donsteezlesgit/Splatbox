"""V061 step 9: a Pre-viz project in the project folder is a job folder: media saved, exports copied, notes kept."""
import json, os, tempfile
from harness import *
LS="""(async function(){var out={};async function walk(d,p){for await(var [n,h] of d.entries()){if(h.kind==='directory')await walk(h,p+n+'/');else{var f=await h.getFile();out[p+n]=f.size}}}await walk(FOLD.h,'');return JSON.stringify(out)})()"""
async def files(t): return json.loads(await t.ev(LS))
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1200,"height":800},accept_downloads=True); pg=await ctx.new_page()
    t=T(pg,"previz-job"); ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    await t.ev("closeTool();openTool('pvjob');0"); await t.wait(300)
    ok("without a folder the panel says so",await t.ev("/Not in a project folder/.test($('popB').textContent)"))
    await t.ev("navigator.storage.getDirectory().then(function(r){return r.getDirectoryHandle('job'+Date.now(),{create:true})}).then(function(h){return fsUse(h,false)}).then(function(){return 1})")
    ok("folder connected",await t.ev("FOLD.ok"))
    await t.ev("""(function(){addPrim('room');addProj();SEL.pos=[0,1.6,3.5];0})()""")
    await pg.set_input_files("#objPic","/tmp/va.webm"); await t.wait(1500)
    pid=await t.ev("SEL.id")
    await t.ev(f"addSpk('{pid}');cur.kit={{projectors:[{{name:'Test Epson A',throwMin:1.3,throwMax:2.1,lumens:4000,native:[1920,1200]}}]}};persistObjs();0")
    await t.ev("saveNow();0"); await t.wait(2500)
    f=await files(t); names=sorted(f)
    ok("project.json written in the job folder",any(n.endswith("/project.json") for n in names),names)
    ok("the projector video is saved as a file",any("/assets/" in n and n.endswith(".webm") and f[n]>1000 for n in names),names)
    d0=await t.ev("cur.dir"); ok("the project has a folder name",bool(d0),d0)
    await t.ev("closeTool();openTool('pvjob');0"); await t.wait(300)
    ok("with a folder the panel names the job folder",await t.ev("/in your project folder as/.test($('popB').textContent)"))
    # exports are copied
    await t.ev("closeTool();openTool('pvexport');0"); await t.wait(300)
    async with pg.expect_download(timeout=20000) as dl:
        await pg.click("[data-act=pSave]")
    d=await dl.value; await t.wait(1200)
    f=await files(t)
    ok("the scene file is still downloaded",d.suggested_filename.endswith(".previz.json"),d.suggested_filename)
    ok("and a copy is in exports/ in the job folder",any(("/"+d0+"/exports/" in "/"+n) and n.endswith(".previz.json") for n in f),sorted(f))
    async with pg.expect_download(timeout=90000) as dl:
        await pg.click("[data-act=pWalk]")
    d=await dl.value; await t.wait(2500)
    f=await files(t)
    wk=[n for n in f if "/exports/" in "/"+n and n.endswith("-walkaround.html")]
    ok("the walk-around copy is in exports/ and not empty",bool(wk) and f[wk[0]]>100000,wk)
    await t.ev("closeTool();openTool('pvkit');0"); await t.wait(300)
    await t.ev("KITSHOW=true;openTool('pvkit',true);0"); await t.wait(300)
    async with pg.expect_download(timeout=20000) as dl:
        await pg.click("[data-act=kitSave]")
    await dl.value; await t.wait(1000)
    f=await files(t)
    ok("the kit list copy is in exports/",any("/exports/" in "/"+n and n.endswith(".kit-list.txt") for n in f))
    notes=await t.ev("""(async function(){var dh=await FOLD.h.getDirectoryHandle(cur.dir);var fh=await dh.getFileHandle('job-notes.md');return await (await fh.getFile()).text()})()""")
    ok("job-notes.md exists with the kit list",("## Kit list" in notes) and ("PROJECTORS" in notes),notes[:200])
    ok("the notes list the media",("va.webm" in notes),notes)
    ok("the notes log the exports, newest first",notes.index("Kit list saved")<notes.index("Walk-around exported")<notes.index("Scene file saved"),notes)
    # update from file is logged
    j=await t.ev("sceneJSON()")
    for o in j["objects"]:
        if o["type"]=="projector": o["position"]=[1,1.8,3]
    tf=os.path.join(tempfile.mkdtemp(),"e.previz.json"); open(tf,"w").write(json.dumps(j))
    await t.ev("closeTool();openTool('pvexport');0"); await t.wait(200)
    await pg.set_input_files("#sceneUpd",tf); await t.wait(600)
    await pg.click("[data-act=updApply]"); await t.wait(1500)
    notes=await t.ev("""(async function(){var dh=await FOLD.h.getDirectoryHandle(cur.dir);var fh=await dh.getFileHandle('job-notes.md');return await (await fh.getFile()).text()})()""")
    ok("an update from file is in the notes",("Updated from file: 1 changed" in notes),notes[-400:])
    # exports survive further saves (prune only touches assets)
    await t.ev("saveNow();0"); await t.wait(2000)
    f2=await files(t)
    ok("saving again keeps exports/ and the notes",any("/exports/" in "/"+n for n in f2) and any(n.endswith("/job-notes.md") for n in f2),sorted(f2))
    # reopen from folder: media, kit and log restored
    pid2=await t.ev("cur.id")
    await t.ev("goHome()"); await t.wait(1200)
    rec=await t.ev("""(async function(){var l=await fsList(FOLD.h);var out=null;for(var e of l){if(e.kind==='directory'){var r=await fsReadProject(e,e.name);if(r.id==='%s')out=r}}return out?{blob:!!(out.objs.filter(function(o){return o.pj&&o.blob&&o.blob.size>1000})[0]),file:(out.objs.filter(function(o){return o.pj})[0].pj.file),kit:out.kit&&out.kit.projectors.length,log:(out.jobLog||[]).length,src:!!out.objs.filter(function(o){return o.sp&&o.sp.src})[0]}:null})()"""%pid2)
    ok("reading the project back from the folder restores video, kit, link and log",rec and rec["blob"] and rec["file"]=="va.webm" and rec["kit"]==1 and rec["log"]>=4 and rec["src"],rec)
    ok("no page errors",not t.errs,t.errs[:3])
    return t.finish()
