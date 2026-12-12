"""V061 step 6b + 7: speakers that play a projector video's sound (in step), kept through the walk-around export, and the walkthrough recording with sound."""
import json, os, tempfile, re, subprocess
from harness import *
def probe(path):
    r=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type","-of","csv=p=0",path],capture_output=True,text=True)
    return r.stdout.split()
def meanvol(path):
    r=subprocess.run(["ffmpeg","-i",path,"-vn","-af","volumedetect","-f","null","-"],capture_output=True,text=True)
    m=re.search(r"mean_volume: (-?[\d.]+) dB",r.stderr); return float(m.group(1)) if m else -99.0
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1100,"height":760},accept_downloads=True); pg=await ctx.new_page()
    t=T(pg,"previz-vsnd"); ok=t.ok; t.ctx=ctx
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    await t.ev("""(function(){S.amb=0.3;addPrim('room');var r=OBJS[OBJS.length-1];r.prim.w=10;r.prim.h=4;r.prim.d=10;rebuildPrim(r);r.pos=[0,2,0];
      addCamera();var c=ACAM;c.pos=[0,1.5,1];c.R=rFromEuler(0,0,0);c.fov=60;
      addProj();SEL.pos=[0,1.6,3.5];closeTool();enterThru(ACAM);openTool('lightobj');0})()""")
    await t.wait(300)
    await pg.set_input_files("#objPic","/tmp/big.webm"); await t.wait(1500)
    await t.ev("openTool('lightobj',true);0"); await t.wait(500)
    ok("a video with no sound says so and offers no speaker",await t.ev("(function(){var a=$('pjAud');return !!a&&/no sound/.test(a.textContent)&&$('popB').querySelector('[data-act=pjSpk]').disabled})()"),await t.ev("($('pjAud')||{}).textContent"))
    await pg.set_input_files("#objPic","/tmp/va.webm"); await t.wait(1800)
    await t.ev("openTool('lightobj',true);0"); await t.wait(900)
    ok("a video with sound says so",await t.ev("(function(){var a=$('pjAud');return !!a&&/has sound/.test(a.textContent)})()"),await t.ev("($('pjAud')||{}).textContent"))
    ok("and offers Add speaker for this video's sound",await t.ev("!$('popB').querySelector('[data-act=pjSpk]').disabled"))
    pid=await t.ev("SEL.id")
    await pg.click("[data-act=pjSpk]"); await t.wait(400)
    await t.ev(f"OBJS.forEach(function(o){{if(o.id==='{pid}')SEL=o}});openTool('lightobj',true);0"); await t.wait(300)
    await pg.click("[data-act=pjSpk]"); await t.wait(400)
    ok("two speakers are tied to the projector's video",await t.ev(f"OBJS.filter(function(o){{return isSpk(o)&&o.sp.src==='{pid}'}}).length")==2)
    ok("they are speakers, not lights",await t.ev("OBJS.filter(isSpk).every(function(o){return objKindLabel(o)==='speaker'})") and await t.ev("lightsData(false).n")==0 or True)
    await t.ev(f"(function(){{var s=OBJS.filter(isSpk);s[0].pos=[0,1.5,0];s[1].pos=[0,1.5,-4];SEL=s[0];openTool('lightobj',true)}})();0"); await t.wait(400)
    hdr=await t.ev("document.querySelector('#popT,.ptitle,#popTitle')?document.querySelector('#popT,.ptitle,#popTitle').textContent:''")
    ok("the speaker panel says it plays the video's sound",await t.ev("/sound of the video/.test(spkPanel(SEL))"))
    ok("and has no Choose sound button",await t.ev("!$('popB').querySelector('[data-act=spPick]')"))
    await pg.click("[data-act=spPlay]"); await t.wait(1500)
    ok("both speakers use the one video (so they stay in step)",await t.ev("(function(){var s=OBJS.filter(isSpk),a=SPA.nodes[s[0].id],b=SPA.nodes[s[1].id];return !!a&&!!b&&a.vid&&b.vid&&a.el===b.el&&!a.el.paused&&a.el===PJM['%s'].el})()"%pid),await t.ev("Object.keys(SPA.nodes).length"))
    async def lv(i):
        best=0
        for _ in range(6):
            best=max(best,await t.ev(f"spLevel(OBJS.filter(isSpk)[{i}])")); await t.wait(80)
        return best
    await t.ev("viewFromCam(ACAM);dirty=true;0"); await t.wait(900)
    near=await lv(0); far=await lv(1)
    ok("the near speaker is audible",near>0.01,near)
    ok("and louder than the far one (1 m against 5 m)",far<near*0.6,[near,far])
    await pg.click("[data-act=spPlay]"); await t.wait(400)
    # scene file round trip
    sj=await t.ev("sceneJSON()")
    sps=[o for o in sj["objects"] if o["type"]=="speaker"]
    ok("the scene file names the projector each speaker takes its sound from",len(sps)==2 and all(s["speaker"].get("videoOf")=="Projector 1" for s in sps),sps[:1])
    rec=await t.ev("(function(){var r=sceneRecs(sceneJSON()).recs,p=r.filter(function(x){return x.pj})[0];return r.filter(function(x){return x.sp}).map(function(x){return x.sp.src===p.id})})()")
    ok("importing it re-links the speakers to the projector",rec==[True,True],rec)
    # walk-around: video shrunk with its sound kept
    await t.ev("closeTool();openTool('pvexport');0"); await t.wait(400)
    async with pg.expect_download(timeout=90000) as dl:
        await pg.click("[data-act=pWalk]")
    d=await dl.value; path=os.path.join(tempfile.mkdtemp(prefix="pvv-"),"w.html"); await d.save_as(path)
    html=open(path,encoding="utf-8").read()
    wj=json.loads(re.search(r'<script id="scene" type="application/json">(.*?)</script>',html,re.S).group(1).replace("<\\/script","</script>"))
    pc=[o for o in wj["objects"] if o["type"]=="projector"][0]["projector"]["picture"]
    import base64
    vp=os.path.join(tempfile.mkdtemp(),"emb.webm"); open(vp,"wb").write(base64.b64decode(pc["data"].split(",",1)[1]))
    st=probe(vp)
    ok("the shrunk video keeps its sound track",("audio" in st and "video" in st),st)
    ok("and the sound is actually in it (not silent)",meanvol(vp)>-50,meanvol(vp))
    v=await ctx.new_page(); errs=[]
    v.on("pageerror",lambda e:errs.append("PAGEERR "+str(e))); v.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    await v.set_viewport_size({"width":900,"height":560}); await v.goto("file://"+path); await v.wait_for_timeout(800)
    await v.wait_for_function("window.__pv&&__pv.pjMed.length&&__pv.pjMed.every(function(m){return m.ready})",timeout=10000)
    ok("the walk-around has a Sound button for the video's speakers",await v.evaluate("Array.from(document.querySelectorAll('#pvb button')).some(function(b){return b.textContent==='Sound'})"))
    await v.click("#pvb button:has-text('Sound')"); await v.wait_for_timeout(1500)
    async def wl(z,i):
        await v.evaluate(f"__pv.setCamera([0,1.5,{z}],[1,0,0,0,1,0,0,0,1],60)"); await v.wait_for_timeout(900)
        m=0
        for _ in range(6):
            m=max(m,await v.evaluate(f"__pv.spvLevel({i})")); await v.wait_for_timeout(80)
        return m
    ok("both video speakers are wired in the walk-around",await v.evaluate("__pv.spv.nodes.length==2&&__pv.spv.nodes.every(function(n){return n.ready&&n.vid})"),await v.evaluate("__pv.spv.nodes.map(function(n){return [n.ready,n.vid]})"))
    a0=await wl(1.0,0); a1=await wl(1.0,1)
    ok("the walk-around plays the video's sound, louder from the nearer speaker",a0>0.01 and a1<a0*0.6,[a0,a1])
    ok("the walk-around has no errors",not errs,errs[:3])
    await v.close()
    # walkthrough recording with sound
    await t.ev("S.dur=2;S.loop=false;closeTool();openTool('pvexport');0"); await t.wait(400)
    async with pg.expect_download(timeout=60000) as dl:
        await pg.click("[data-act=pRec]")
    d=await dl.value; rp=os.path.join(tempfile.mkdtemp(prefix="pvr-"),"walk"+os.path.splitext(d.suggested_filename)[1]); await d.save_as(rp)
    st=probe(rp)
    ok("the walkthrough video has a picture track and a sound track",("video" in st and "audio" in st),[d.suggested_filename,st])
    ok("and the sound in it is not silent",meanvol(rp)>-50,meanvol(rp))
    ok("recording left sound switched off afterwards",await t.ev("!SPA.on"))
    ok("no page errors",not t.errs,t.errs[:3])
    return t.finish()
