"""V061 step 6: a speaker plays an embedded sound, louder when the view is close; saved, in the scene file, the .glb and the walk-around."""
import json, os, tempfile, re, struct
from harness import *
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1100,"height":760},accept_downloads=True); pg=await ctx.new_page()
    t=T(pg,"previz-snd"); ok=t.ok; t.ctx=ctx
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    await t.ev("""(function(){addPrim('room');var r=OBJS[OBJS.length-1];r.prim.w=10;r.prim.h=4;r.prim.d=10;rebuildPrim(r);r.pos=[0,2,0];
      addCamera();var c=ACAM;c.pos=[0,1.5,1];c.R=rFromEuler(0,0,0);c.fov=60;closeTool();enterThru(ACAM);openTool('addlight');0})()""")
    await t.wait(300)
    ok("Add has an Add speaker button",await t.ev("!!$('popB').querySelector('[data-act=oAddSpk]')"))
    n0=await t.ev("lightsData(false).n")
    await pg.click("[data-act=oAddSpk]"); await t.wait(400)
    ok("a speaker is added and selected",await t.ev("!!SEL&&isSpk(SEL)&&SEL.name==='Speaker 1'"))
    ok("it is listed as a speaker",await t.ev("objKindLabel(SEL)==='speaker'"))
    ok("it is not a light",await t.ev("lightsData(false).n")==n0)
    await t.ev("SEL.pos=[0,1.5,0];openTool('lightobj');0"); await t.wait(300)
    ok("the speaker panel has volume, reach and a sound picker",await t.ev("!!$('popB').querySelector('[data-o=sp_vol]')&&!!$('popB').querySelector('[data-o=sp_ref]')&&!!$('popB').querySelector('[data-act=spPick]')&&!$('popB').querySelector('[data-o=lx_cone]')"))
    await t.ev("(function(){var el=$('popB').querySelector('[data-o=sp_vol]');el.value='0.8';objField(el)})();0")
    ok("changing volume is stored",abs(await t.ev("SEL.sp.vol")-0.8)<1e-6)
    await t.ev("oPut('sp_ref',99);0")
    ok("reach is held to its limit",await t.ev("SEL.sp.ref")==20)
    await t.ev("SEL.sp.ref=1.5;SEL.sp.vol=1;0")
    await pg.set_input_files("#objSnd","/tmp/tone.wav"); await t.wait(500)
    ok("the sound is stored on the speaker",await t.ev("!!SEL.blob&&SEL.fmt==='wav'&&SEL.sp.file==='tone.wav'"))
    await pg.click("[data-act=spPlay]"); await t.wait(1200)
    ok("Play sound starts it",await t.ev("SPA.on&&!!SPA.nodes[SEL.id]&&!SPA.nodes[SEL.id].el.paused"),await t.ev("[SPA.on,Object.keys(SPA.nodes)]"))
    ok("and the button now says Stop sound",await t.ev("$('popB').querySelector('[data-act=spPlay]').textContent")=="Stop sound")
    async def level(z,vol=None):
        await t.ev(f"ACAM.pos=[0,1.5,{z}];viewFromCam(ACAM);"+(f"SEL.sp.vol={vol};" if vol is not None else "")+"dirty=true;0"); await t.wait(900)
        best=0
        for _ in range(6):
            best=max(best,await t.ev("spLevel(SEL)")); await t.wait(80)
        return best
    near=await level(1.0); far=await level(8.0)
    ok("the sound is audible up close",near>0.02,near)
    ok("and clearly quieter far away (inverse distance)",far<near/3,[near,far])
    half=await level(1.0,0.5)
    ok("halving the volume halves the loudness",0.35<half/near<0.65,[near,half])
    await t.ev("SEL.sp.vol=1;0")
    await pg.click("[data-act=spPlay]"); await t.wait(500)
    ok("Stop sound stops it",await t.ev("!SPA.on&&SPA.nodes[SEL.id].el.paused"))
    # saved with the project
    await t.ev("saveNow().then(function(){return idbAll()}).then(function(a){var r=a.filter(function(x){return x.id===cur.id})[0];var o=r.objs.filter(function(o){return o.sp})[0];window.__sb=o.blob?o.blob.size+':'+o.fmt:'none'});0"); await t.wait(700)
    ok("the sound is saved with the project",str(await t.ev("window.__sb")).endswith(":wav"),await t.ev("window.__sb"))
    # scene file: the speaker is there, the sound is not
    sj=await t.ev("sceneJSON()")
    sp=[o for o in sj["objects"] if o["type"]=="speaker"]
    ok("the scene file holds the speaker without the sound",len(sp)==1 and sp[0]["speaker"]["volume"]==1 and "audio" not in sp[0]["speaker"],sp)
    rec=await t.ev("(function(){var r=sceneRecs(sceneJSON()).recs.filter(function(x){return x.sp})[0];return r?[r.kind,r.sp.vol,r.sp.ref,r.inten]:null})()")
    ok("importing a scene file brings the speaker back",rec==["point",1,1.5,0],rec)
    # glb
    async with pg.expect_download() as dl:
        await t.ev("exportGLB();0")
    d=await dl.value; gp=os.path.join(tempfile.mkdtemp(),"s.glb"); await d.save_as(gp); b=open(gp,"rb").read()
    L=struct.unpack("<I",b[12:16])[0]; gj=json.loads(b[20:20+L])
    nd=[n for n in gj["nodes"] if n.get("name","").startswith("Speaker:")]
    ok("the .glb has the speaker as a named node",len(nd)==1 and nd[0]["extras"]["speaker"]["refDistance"]==1.5,nd)
    # walk-around
    async with pg.expect_download() as dl:
        await t.ev("exportWalkaround();0")
    d=await dl.value; path=os.path.join(tempfile.mkdtemp(prefix="pvs-"),"w.html"); await d.save_as(path)
    html=open(path,encoding="utf-8").read()
    wj=json.loads(re.search(r'<script id="scene" type="application/json">(.*?)</script>',html,re.S).group(1).replace("<\\/script","</script>"))
    au=[o for o in wj["objects"] if o["type"]=="speaker"][0]["speaker"].get("audio",{})
    ok("the sound is embedded in the walk-around",au.get("data","").startswith("data:audio"),list(au.keys()))
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":900,"height":560}); await v.goto("file://"+path); await v.wait_for_timeout(800)
    ok("the walk-around has a Sound button",await v.evaluate("Array.from(document.querySelectorAll('#pvb button')).some(function(b){return b.textContent==='Sound'})"))
    await v.click("#pvb button:has-text('Sound')"); await v.wait_for_timeout(1200)
    ok("pressing it starts the sound",await v.evaluate("__pv.spv.on&&__pv.spv.nodes[0].ready&&!__pv.spv.nodes[0].el.paused"),await v.evaluate("[__pv.spv.on,__pv.spv.nodes[0].ready,__pv.spv.nodes[0].el.paused]"))
    async def wl(z):
        await v.evaluate(f"__pv.setCamera([0,1.5,{z}],[1,0,0,0,1,0,0,0,1],60)"); await v.wait_for_timeout(900)
        m=0
        for _ in range(6):
            m=max(m,await v.evaluate("__pv.spvLevel(0)")); await v.wait_for_timeout(80)
        return m
    wn=await wl(1.0); wf=await wl(8.0)
    ok("the walk-around is audible up close",wn>0.02,wn)
    ok("and quieter far away, like the editor",wf<wn/3,[wn,wf])
    ok("the walk-around has no errors",not errs,errs[:3])
    await v.close()
    ok("no page errors",not t.errs,t.errs[:3])
    return t.finish()
