"""V061 7b + step 8: update a project from a scene file (media kept), kit list, projector models."""
import json, os, tempfile
from harness import *
def wr(j):
    d=tempfile.mkdtemp(prefix="pvu-"); p=os.path.join(d,"edit.previz.json"); open(p,"w").write(json.dumps(j)); return p
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1200,"height":800}); pg=await ctx.new_page()
    t=T(pg,"previz-upd"); ok=t.ok
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    await t.ev("""(function(){addPrim('room');var r=OBJS[0];r.prim.w=10;r.prim.h=4;r.prim.d=10;rebuildPrim(r);r.pos=[0,2,0];addPrim('box');addProj();SEL.pos=[0,1.6,3.5];0})()""")
    await t.wait(200)
    await pg.set_input_files("#objPic","/tmp/va.webm"); await t.wait(1500)
    pid=await t.ev("SEL.id")
    await t.ev(f"addSpk('{pid}');addSpk();0"); await t.wait(200)
    await pg.set_input_files("#objSnd","/tmp/tone.wav"); await t.wait(500)
    await t.ev("addLight('point');addCamera();0"); await t.wait(200)
    base=await t.ev("sceneJSON()")
    objs=base["objects"]
    ok("every object has an id in the scene file",all(o.get("id") for o in objs) and len({o["id"] for o in objs})==len(objs))
    pj=[o for o in objs if o["type"]=="projector"][0]
    ok("the projector lists its video file name",pj["projector"].get("mediaFile")=="va.webm",pj["projector"])
    sp=[o for o in objs if o["type"]=="speaker"]
    ok("the video speaker names its projector by id",sp[0]["speaker"].get("videoOfId")==pj["id"])
    ok("the sound speaker lists its sound file name",any(s["speaker"].get("mediaFile")=="tone.wav" for s in sp),[s["speaker"] for s in sp])
    # edit: move projector, resize box, rename light, delete one speaker, add a new box
    import copy
    e=copy.deepcopy(base)
    for o in e["objects"]:
        if o["type"]=="projector": o["position"]=[1.0,1.8,3.0]; o["projector"]["throwRatio"]=1.2
        if o["type"]=="box": o["size"]=[2,2,2]
        if o["type"]=="light": o["name"]="Key light"
    sound_sp=[o for o in e["objects"] if o["type"]=="speaker" and not o["speaker"].get("videoOfId")][0]
    e["objects"]=[o for o in e["objects"] if o is not sound_sp]+[{"id":"newbox1","name":"New box","type":"box","position":[2,0.5,0],"rotationDeg":[0,0,0],"size":[1,1,1]}]
    before=await t.ev("OBJS.map(function(o){return o.id})")
    await t.ev("closeTool();openTool('addshape');0"); await t.wait(300)
    await pg.set_input_files("#sceneUpd",wr(e)); await t.wait(600)
    txt=await t.ev("$('popB').textContent")
    ok("preview lists the moved projector",("Projector 1" in txt) and "moved" in txt and "throw ratio" in txt,txt[:300])
    ok("preview lists the new box",("New box" in txt),txt[:300])
    ok("preview lists the speaker that is not in the file and offers to remove it",("Not in the file" in txt) and await t.ev("!!$('popB').querySelector('[data-act=updApplyRm]')"),txt[:400])
    ok("nothing changed before Apply",await t.ev("OBJS.map(function(o){return o.id})")==before and await t.ev("SEL&&0||OBJS.filter(isProj)[0].pos[0]")==0)
    await pg.click("[data-act=updApplyRm]"); await t.wait(1200)
    P=await t.ev("(function(){var p=OBJS.filter(isProj)[0];return {pos:p.pos,thr:pjGet(p,'throw'),blob:!!p.blob,file:p.pj.file,id:p.id,same:p.id==='%s'}})()"%pid)
    ok("the projector moved",P["pos"]==[1.0,1.8,3.0] and abs(P["thr"]-1.2)<0.001,P)
    ok("and kept its video",P["blob"] and P["file"]=="va.webm" and P["same"],P)
    ok("the video speaker still plays that video",await t.ev("OBJS.filter(isSpk).filter(function(o){return o.sp.src==='%s'}).length"%pid)==1)
    ok("the sound-file speaker was removed",await t.ev("OBJS.filter(isSpk).length")==1)
    ok("the box was resized",await t.ev("(function(){var b=OBJS.filter(function(o){return o.prim&&o.prim.t==='box'&&o.name!=='New box'})[0];return b.prim.w===2&&b.prim.h===2&&b.mesh.nv>0})()"))
    ok("the light was renamed",await t.ev("OBJS.some(function(o){return o.name==='Key light'})"))
    ok("the new box exists with the id from the file",await t.ev("!!findObj('newbox1')"))
    ok("the camera was left alone",await t.ev("OBJS.filter(isCam).length")==1)
    ok("the update is saved with the project",await t.ev("(function(){persistObjs();return cur.objs.filter(function(r){return r.pj&&r.blob}).length})()")==1)
    # undo
    await t.ev("undoDo();0"); await t.wait(1200)
    ok("undo puts the projector back",await t.ev("OBJS.filter(isProj)[0].pos[0]")==0)
    ok("undo brings the speaker back with its sound",await t.ev("OBJS.filter(isSpk).length")==2 and await t.ev("OBJS.filter(isSpk).filter(function(o){return o.blob&&o.sp.file==='tone.wav'}).length")==1)
    ok("undo removes the new box",await t.ev("!findObj('newbox1')"))
    ok("undo keeps the video",await t.ev("!!OBJS.filter(isProj)[0].blob"))
    await t.ev("redoDo();0"); await t.wait(1200)
    ok("redo applies it again",await t.ev("OBJS.filter(isProj)[0].pos[0]")==1.0 and await t.ev("!!findObj('newbox1')"))
    # keep-those variant and nothing-to-do
    j2=await t.ev("sceneJSON()")
    await t.ev("closeTool();openTool('addshape');0"); await t.wait(200)
    await pg.set_input_files("#sceneUpd",wr(j2)); await t.wait(600)
    ok("same file: nothing to apply",await t.ev("/Nothing in this file is different/.test($('popB').textContent)") and await t.ev("!$('popB').querySelector('[data-act=updApply]')"))
    await pg.click("[data-act=updCancel]"); await t.wait(200)
    # name fallback: a file with no ids matches by name and kind
    e3=copy.deepcopy(j2)
    for o in e3["objects"]:
        o.pop("id",None)
        if o["type"]=="projector": o["position"]=[0,1.5,3.0]; o["projector"].pop("videoOfId",None)
        if o["type"]=="speaker": o["speaker"].pop("videoOfId",None)
    await pg.set_input_files("#sceneUpd",wr(e3)); await t.wait(600)
    await pg.click("[data-act=updApply]"); await t.wait(1200)
    ok("a file with no ids still matches by name and kind",await t.ev("OBJS.filter(isProj)[0].pos[1]")==1.5 and await t.ev("OBJS.filter(isProj).length")==1 and await t.ev("!!OBJS.filter(isProj)[0].blob"))
    ok("the speaker kept playing the video (file had no link, so unchanged)",await t.ev("OBJS.filter(isSpk).filter(function(o){return o.sp.src}).length")==1)
    # media notes for a new import
    e4=copy.deepcopy(j2)
    e4["objects"].append({"id":"p9","name":"Projector 9","type":"projector","position":[0,1,0],"rotationDeg":[90,0,0],"projector":{"throwRatio":1.6,"mediaFile":"intro.mp4"}})
    await pg.set_input_files("#sceneUpd",wr(e4)); await t.wait(600)
    ok("a new projector that wants a file says so",await t.ev("/Projector 9 needs intro.mp4/.test($('popB').textContent)"))
    await pg.click("[data-act=updApply]"); await t.wait(1000)
    ok("and the app tells you after applying",await t.ev("/need.? media/.test($('toast').textContent)"),await t.ev("$('toast').textContent"))
    # kit: models
    kit={"projectors":[{"name":"Test Epson A","throwMin":1.3,"throwMax":2.1,"lumens":4000,"native":[1920,1200],"lensShift":"vertical 0 to 60 %"},{"name":"Test Optoma B","throwMin":0.8,"throwMax":1.0,"lumens":3500,"native":[1920,1080]}]}
    e5=copy.deepcopy(await t.ev("sceneJSON()")); e5["kit"]=kit
    for o in e5["objects"]:
        if o["type"]=="projector" and o["name"]=="Projector 1": o["projector"]["model"]="Test Epson A"
    await pg.set_input_files("#sceneUpd",wr(e5)); await t.wait(600)
    ok("the preview mentions the new model list",await t.ev("/projector models/.test($('popB').textContent)"))
    await pg.click("[data-act=updApply]"); await t.wait(1000)
    ok("the kit is stored in the project",await t.ev("!!cur.kit&&cur.kit.projectors.length===2"))
    ok("and written back out in the scene file",await t.ev("sceneJSON().kit.projectors[1].name")=="Test Optoma B")
    await t.ev("SEL=OBJS.filter(isProj).filter(function(o){return o.name==='Projector 1'})[0];openTool('lightobj',true);0"); await t.wait(300)
    ok("the projector panel has a model list",await t.ev("!!$('popB').querySelector('select[data-pjmodel]')"))
    ok("the chosen model shows in the kit list",await t.ev("/Test Epson A/.test(kitText())"))
    await pg.select_option("select[data-pjmodel]","Test Optoma B"); await t.wait(400)
    S2=await t.ev("(function(){var p=OBJS.filter(isProj)[0];return {m:p.pj.model,thr:pjGet(p,'throw'),lum:pjGet(p,'lum'),asp:pjGet(p,'asp')}})()")
    ok("switching model sets brightness and picture shape",S2["m"]=="Test Optoma B" and S2["lum"]==3500 and abs(S2["asp"]-16/9)<0.01,S2)
    ok("and pulls the throw ratio into the model's lens range",0.79<=S2["thr"]<=1.01,S2)
    ok("the coverage note names the model",await t.ev("/Test Optoma B lens/.test(pjCovHtml(SEL))"))
    await pg.select_option("select[data-pjmodel]","Test Epson A"); await t.wait(300)
    # kit list
    kt=await t.ev("kitText()")
    ok("kit list has the headings and counts",("KIT LIST" in kt) and ("PROJECTORS" in kt) and ("SPEAKERS" in kt) and ("Needs:" in kt),kt[:200])
    ok("kit list gives throw ratio, picture size and lumens",("throw ratio" in kt) and ("lumens" in kt) and (" m from " in kt),kt[:600])
    ok("kit list says whether the model lens fits",("this scene fits." in kt) or ("does NOT fit" in kt),kt)
    ok("kit list names what the speaker plays",("Plays the sound of the video" in kt),kt)
    await t.ev("closeTool();openTool('addshape');0"); await t.wait(200)
    await pg.click("[data-act=kitToggle]"); await t.wait(300)
    ok("the kit list shows in the panel and can be copied or saved",await t.ev("!!$('kitPre')&&!!$('popB').querySelector('[data-act=kitCopy]')&&!!$('popB').querySelector('[data-act=kitSave]')"))
    async with pg.expect_download(timeout=10000) as dl:
        await pg.click("[data-act=kitSave]")
    d=await dl.value; ok("the saved file is a .txt kit list",d.suggested_filename.endswith(".kit-list.txt"),d.suggested_filename)
    # new project from a file with kit + ids keeps them
    ok("no page errors",not t.errs,t.errs[:3])
    return t.finish()
