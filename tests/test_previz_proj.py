"""V061: projector object. A spot-kind object with o.pj: throws a picture (outline only so far), does not light the scene."""
import json, os, tempfile, math
from harness import *
async def run(br,site,fx):
    ctx=await br.new_context(viewport={"width":1200,"height":800},accept_downloads=True); pg=await ctx.new_page()
    t=T(pg,"previz-proj"); ok=t.ok; t.ctx=ctx
    pg.on("pageerror",lambda e:t.errs.append("PAGEERR "+str(e)))
    pg.on("console",lambda m: t.errs.append(m.text) if m.type=="error" else None)
    await pg.goto(site.url+"index.html"); await t.wait(900)
    await pg.click("#launchPreviz"); await t.wait(500)
    await pg.click("#grid .card.new >> nth=0"); await t.wait(900)
    await t.ev("addLight('sun');closeTool();openTool('addlight');0"); await t.wait(300)
    ok("Add has an Add projector button",await t.ev("!!$('popB').querySelector('[data-act=oAddProj]')"))
    await pg.click("[data-act=oAddProj]"); await t.wait(400)
    ok("a projector is added and selected",await t.ev("!!SEL&&isProj(SEL)&&SEL.name==='Projector 1'"))
    ok("it is listed as a projector",await t.ev("objKindLabel(SEL)==='projector'"))
    ok("it does not count as a light (the sun is still the only one)",await t.ev("lightsData(false).n")==1)
    ok("the projector panel opens with its own controls",await t.ev("openTool('lightobj');!!$('popB').querySelector('[data-o=pj_throw]')&&!$('popB').querySelector('[data-o=lx_cone]')"))
    ok("sliders show the defaults",await t.ev("$('popB').querySelector('[data-o=pj_throw]').value")=="1.6")
    await t.ev("(function(){var el=$('popB').querySelector('[data-o=pj_throw]');el.value='2';objField(el)})();0")
    ok("changing throw ratio is stored",await t.ev("SEL.pj.throw")==2)
    await t.ev("(function(){var el=$('popB').querySelector('[data-o=pj_throw]');el.value='99';objField(el)})();0")
    ok("too big a value is held to the slider range",await t.ev("SEL.pj.throw")==4)
    await t.ev("oPut('pj_throw',99);0")
    ok("and a typed number past the limit is clamped to the safe maximum",await t.ev("SEL.pj.throw")==6)
    await t.ev("SEL.pj.throw=1.6;0")
    await pg.click("[data-act=pjAsp][data-v='1.6']"); await t.wait(300)
    ok("picture shape buttons change the aspect",abs(await t.ev("SEL.pj.asp")-1.6)<1e-6 and await t.ev("$('popB').querySelector('[data-act=pjAsp][data-v=\"1.6\"]').getAttribute('aria-pressed')")=="true")
    await t.ev("SEL.pj.asp=16/9;SEL.pj.len=6;0")
    # beam geometry at 6 m with throw 1.6, 16:9: picture 3.75 x 2.109 m, upright, in front of the projector
    g=await t.ev("""(function(){var P=pjRect(SEL,6),d=function(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])};
      return {w:d(P.k[0],P.k[1]),h:d(P.k[0],P.k[3]),top:(P.k[2][1]+P.k[3][1])/2,bot:(P.k[0][1]+P.k[1][1])/2,cx:P.c[0],cz:P.c[2]-ZC,right:P.right,pos:SEL.pos.slice()}})()""")
    ok("picture is 3.75 x 2.11 m at 6 m",abs(g["w"]-3.75)<0.01 and abs(g["h"]-2.109)<0.01,g)
    ok("it is upright (top above bottom)",g["top"]>g["bot"]+1.5,g)
    ok("it lands in front of the projector (toward -z)",abs(g["cz"]-(g["pos"][2]-6))<1e-3,g)
    g2=await t.ev("""(function(){SEL.pj.roll=180;var P=pjRect(SEL,6);var r={top:(P.k[2][1]+P.k[3][1])/2,bot:(P.k[0][1]+P.k[1][1])/2};SEL.pj.roll=0;SEL.pj.shy=0.5;P=pjRect(SEL,6);r.cy=P.c[1];SEL.pj.shy=0;r.cy0=pjRect(SEL,6).c[1];return r})()""")
    ok("roll 180 turns the picture upside down",g2["top"]<g2["bot"]-1.5,g2)
    ok("lens shift raises the picture by half its height",abs((g2["cy"]-g2["cy0"])-0.5*2.109)<0.01,g2)
    # straight up/down projector does not break the maths
    g3=await t.ev("(function(){var o=SEL,R0=o.R.slice();o.R=rotFromTo([0,1,0],[0,-1,0]);var P=pjRect(o,4);o.R=R0;return P.k.every(function(k){return k.every(isFinite)})})()")
    ok("a projector aimed straight up or down still works",g3)
    # persistence + copy
    await t.ev("SEL.pj.throw=1.2;SEL.pj.lum=5000;persistObjs();dupObj(SEL,{quiet:true});0"); await t.wait(500)
    ok("a copy keeps the projector settings",await t.ev("OBJS.filter(isProj).length")==2 and await t.ev("OBJS.filter(isProj).every(function(o){return o.pj.throw===1.2&&o.pj.lum===5000})"))
    await t.ev("saveNow().then(function(){return idbAll()}).then(function(a){var r=a.filter(function(x){return x.id===cur.id})[0];window.__pjs=r.objs.filter(function(o){return o.pj}).map(function(o){return o.pj.throw})});0"); await t.wait(600)
    ok("projectors are saved with the project",await t.ev("window.__pjs.join()")=="1.2,1.2")
    # scene file
    sj=await t.ev("sceneJSON()")
    pj=[o for o in sj["objects"] if o["type"]=="projector"]
    ok("scene file holds projectors as their own type",len(pj)==2 and abs(pj[0]["projector"]["throwRatio"]-1.2)<1e-6 and pj[0]["projector"]["lumens"]==5000,pj[:1])
    ok("and they are not listed as lights",not [o for o in sj["objects"] if o["type"]=="light" and o.get("light")=="spot"])
    rr=await t.ev("(function(){var r=sceneRecs(sceneJSON());return r.recs.filter(function(x){return x.pj}).map(function(x){return [x.kind,x.pj.throw,x.inten]})})()")
    ok("they come back as projectors that do not light",rr==[["spot",1.2,0],["spot",1.2,0]],rr)
    bad=await t.ev("(function(){var j=sceneJSON();j.objects.forEach(function(o){if(o.type==='projector')o.projector={throwRatio:-5,aspect:'x',shiftX:1e9,lumens:null,junk:1}});var r=sceneRecs(j);return r.recs.filter(function(x){return x.pj}).map(function(x){return x.pj})})()")
    ok("bad projector numbers are clamped or dropped",all(0.2<=b.get("throw",1)<=6 and b.get("shx",0)<=2 and "asp" not in b and "lum" not in b for b in bad),bad)
    # glb: projector becomes a camera with its numbers kept
    async with pg.expect_download() as dl:
        await t.ev("exportGLB();0")
    d=await dl.value; p=os.path.join(tempfile.mkdtemp(prefix="pvp-"),"p.glb"); await d.save_as(p)
    raw=open(p,"rb").read(); jl=int.from_bytes(raw[12:16],"little"); gj=json.loads(raw[20:20+jl])
    pn=[n for n in gj["nodes"] if n["name"].startswith("Projector")]
    ok("GLB has the projectors as cameras with extras",len(pn)==2 and pn[0]["extras"]["projector"]["throwRatio"]==1.2 and "camera" in pn[0],pn[:1])
    cam=gj["cameras"][pn[0]["camera"]]["perspective"]
    ok("their field of view matches the throw ratio",abs(cam["yfov"]-2*math.atan(0.5/(1.2*16/9)))<1e-4,cam)
    # walk-around beams
    async with pg.expect_download() as dl2:
        await t.ev("exportWalkaround();0")
    d2=await dl2.value; p2=os.path.join(tempfile.mkdtemp(prefix="pvq-"),"w.html"); await d2.save_as(p2)
    v=await ctx.new_page(); e=[]; v.on("pageerror",lambda x:e.append(str(x)[:200])); v.on("console",lambda m: e.append(m.text[:200]) if m.type=="error" else None)
    await v.set_viewport_size({"width":640,"height":400}); await v.goto("file://"+p2); await v.wait_for_timeout(1000)
    ok("the walk-around has a Beams button",await v.evaluate("Array.prototype.some.call(document.querySelectorAll('#pvb button'),function(b){return b.textContent==='Beams'})"))
    ok("beams start hidden",await v.evaluate("__pv.beams.visible===false"))
    await v.evaluate("Array.prototype.filter.call(document.querySelectorAll('#pvb button'),function(b){return b.textContent==='Beams'})[0].click()"); await v.wait_for_timeout(300)
    ok("clicking it shows 2 beams of 18 lines each",await v.evaluate("__pv.beams.visible&&__pv.beams.children.length===2&&__pv.beams.children.every(function(c){return c.geometry.getAttribute('position').count===18})"))
    ok("the walk-around has no errors",not e,e[:2])
    await v.close()
    ok("no GL error",await t.ev("gl.getError()")==0)
    return t.finish()
