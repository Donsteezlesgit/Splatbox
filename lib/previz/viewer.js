/* Splatbox pre-viz walk-around viewer.
   Draws the scene file's shapes, lights and cameras with the SAME lighting maths as the Splatbox editor (the editor is the truth).
   Needs THREE (three.bundle.js) and a <script type="application/json" id="scene"> holding the scene file.
   Query options (for tests): ?aa=0 turns edge smoothing off to match the editor exactly. */
(function(){
"use strict";
var T=window.THREE;
if(!T){document.body.textContent="Three.js is missing.";return}
T.ColorManagement.enabled=false;

/* ---------- same maths as the editor ---------- */
function mm(a,b){var r=new Array(9),i,j;for(i=0;i<3;i++)for(j=0;j<3;j++)r[i*3+j]=a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j];return r}
function rotAxis(ax,ang){var l=Math.hypot(ax[0],ax[1],ax[2])||1,x=ax[0]/l,y=ax[1]/l,z=ax[2]/l,c=Math.cos(ang),s=Math.sin(ang),t=1-c;
  return [t*x*x+c,t*x*y-s*z,t*x*z+s*y,t*x*y+s*z,t*y*y+c,t*y*z-s*x,t*x*z-s*y,t*y*z+s*x,t*z*z+c]}
function rFromEuler(a,b,c){var D=Math.PI/180;return mm(rotAxis([0,0,1],c*D),mm(rotAxis([0,1,0],b*D),rotAxis([1,0,0],a*D)))}
function hexRGB(h){var m=/^#?([0-9a-f]{6})$/i.exec(h||"");var n=m?parseInt(m[1],16):0x9aa4ad;return [(n>>16&255)/255,(n>>8&255)/255,(n&255)/255]}
function clamp(x,a,b){return Math.max(a,Math.min(b,x))}
var LXD={range:0,fall:2,cone:35,soft:0.3,side:"surface",sstr:1,ssoft:0.5,shadow:0};
function lx(o,k){return o&&o.options&&o.options[k]!==undefined?o.options[k]:LXD[k]}

/* ---------- shapes: same triangles as the editor's primMesh (minus its scene offset) ---------- */
/* ITEMS-CORE (the same text is in app/index.html and lib/previz/viewer.js; tests compare the two) */
var IPI=Math.PI;
function i3mul(A,B){var r=[],i,j;for(i=0;i<3;i++)for(j=0;j<3;j++)r.push(A[i*3]*B[j]+A[i*3+1]*B[3+j]+A[i*3+2]*B[6+j]);return r}
function i3eul(x,y,z){var cx=Math.cos(x),sx=Math.sin(x),cy=Math.cos(y),sy=Math.sin(y),cz=Math.cos(z),sz=Math.sin(z);return i3mul([1,0,0,0,cx,-sx,0,sx,cx],i3mul([cy,0,sy,0,1,0,-sy,0,cy],[cz,-sz,0,sz,cz,0,0,0,1]))}
function i3seg(d){var l=Math.hypot(d[0],d[1],d[2])||1,y=d[1]/l;if(y>0.99999)return [1,0,0,0,1,0,0,0,1];if(y<-0.99999)return [1,0,0,0,-1,0,0,0,-1];
  var ax=[d[2]/l,0,-d[0]/l],s=Math.hypot(ax[0],ax[2]);ax=[ax[0]/s,0,ax[2]/s];var c=y,sn=s,t=1-c,x=ax[0],z=ax[2];
  return [t*x*x+c,-z*sn,t*x*z,z*sn,c,-x*sn,t*x*z,x*sn,t*z*z+c]}
function i3hex(n){return [(n>>16&255)/255,(n>>8&255)/255,(n&255)/255]}
function i3col(c,main){if(c==="m")return main;return i3hex(c)}
/* parts: ["b",w,h,d,x,y,z,col,rot] ["c",rtop,rbot,h,x,y,z,col,rot,seg] ["s",r,x,y,z,col,sx,sy,sz] ["g",x0,y0,z0,x1,y1,z1,r,col] */
function partsGeo(parts,mainHex,M,T,out){
  var P=out?out.P:[],N=out?out.N:[],C=out?out.C:[],I=out?out.I:[],main=hexRGB(mainHex||"#888888");
  M=M||[1,0,0,0,1,0,0,0,1];T=T||[0,0,0];
  parts.forEach(function(pt){
    var Q,pos,col,k0,i,j,k;
    function V(x,y,z,nx,ny,nz){P.push(Q[0]*x+Q[1]*y+Q[2]*z+pos[0],Q[3]*x+Q[4]*y+Q[5]*z+pos[1],Q[6]*x+Q[7]*y+Q[8]*z+pos[2]);N.push(Q[0]*nx+Q[1]*ny+Q[2]*nz,Q[3]*nx+Q[4]*ny+Q[5]*nz,Q[6]*nx+Q[7]*ny+Q[8]*nz);C.push(col[0],col[1],col[2],1);return P.length/3-1}
    function setup(x,y,z,R){Q=i3mul(M,R);pos=[M[0]*x+M[1]*y+M[2]*z+T[0],M[3]*x+M[4]*y+M[5]*z+T[1],M[6]*x+M[7]*y+M[8]*z+T[2]]}
    var t=pt[0];
    if(t==="b"){
      var e=[pt[1]/2,pt[2]/2,pt[3]/2],r=pt[8]?i3eul(pt[8][0],pt[8][1],pt[8][2]):[1,0,0,0,1,0,0,0,1];col=i3col(pt[7],main);setup(pt[4],pt[5],pt[6],r);
      [[[1,0,0],[0,1,0],[0,0,1]],[[-1,0,0],[0,0,1],[0,1,0]],[[0,1,0],[0,0,1],[1,0,0]],[[0,-1,0],[1,0,0],[0,0,1]],[[0,0,1],[1,0,0],[0,1,0]],[[0,0,-1],[0,1,0],[1,0,0]]].forEach(function(f){
        var n=f[0],u=f[1],v=f[2];k0=P.length/3;[[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(s){V((n[0]+s[0]*u[0]+s[1]*v[0])*e[0],(n[1]+s[0]*u[1]+s[1]*v[1])*e[1],(n[2]+s[0]*u[2]+s[1]*v[2])*e[2],n[0],n[1],n[2])});I.push(k0,k0+1,k0+2,k0,k0+2,k0+3)})
    }else if(t==="c"||t==="g"){
      var rt,rb,h,r2;
      if(t==="c"){rt=pt[1];rb=pt[2];h=pt[3];col=i3col(pt[7],main);r2=pt[8]?i3eul(pt[8][0],pt[8][1],pt[8][2]):[1,0,0,0,1,0,0,0,1];setup(pt[4],pt[5],pt[6],r2)}
      else{var d=[pt[4]-pt[1],pt[5]-pt[2],pt[6]-pt[3]];h=Math.hypot(d[0],d[1],d[2]);if(h<1e-5)return;rt=rb=pt[7];col=i3col(pt[8],main);setup((pt[1]+pt[4])/2,(pt[2]+pt[5])/2,(pt[3]+pt[6])/2,i3seg(d))}
      var sg=(t==="c"&&pt[9])||18;
      for(i=0;i<sg;i++){var a0=i/sg*IPI*2,a1=(i+1)/sg*IPI*2,c0=Math.cos(a0),s0=Math.sin(a0),c1=Math.cos(a1),s1=Math.sin(a1);
        k0=P.length/3;V(c0*rb,-h/2,s0*rb,c0,0,s0);V(c1*rb,-h/2,s1*rb,c1,0,s1);V(c1*rt,h/2,s1*rt,c1,0,s1);V(c0*rt,h/2,s0*rt,c0,0,s0);I.push(k0,k0+3,k0+2,k0,k0+2,k0+1);
        if(rt>0){k0=P.length/3;V(0,h/2,0,0,1,0);V(c0*rt,h/2,s0*rt,0,1,0);V(c1*rt,h/2,s1*rt,0,1,0);I.push(k0,k0+2,k0+1)}
        if(rb>0){k0=P.length/3;V(0,-h/2,0,0,-1,0);V(c0*rb,-h/2,s0*rb,0,-1,0);V(c1*rb,-h/2,s1*rb,0,-1,0);I.push(k0,k0+1,k0+2)}}
    }else if(t==="s"){
      var rr=pt[1],sc=[pt[6]||1,pt[7]||1,pt[8]||1];col=i3col(pt[5],main);setup(pt[2],pt[3],pt[4],[1,0,0,0,1,0,0,0,1]);
      for(i=0;i<=10;i++){var th=i/10*IPI,st=Math.sin(th),ct=Math.cos(th);for(j=0;j<=16;j++){var ph=j/16*IPI*2,x=st*Math.cos(ph),z=st*Math.sin(ph),y=ct,nx=x/sc[0],ny=y/sc[1],nz=z/sc[2],nl=Math.hypot(nx,ny,nz)||1;V(x*rr*sc[0],y*rr*sc[1],z*rr*sc[2],nx/nl,ny/nl,nz/nl)}}
      k=P.length/3-11*17;for(i=0;i<10;i++)for(j=0;j<16;j++){var a=k+i*17+j,b=a+17;I.push(a,a+1,b,a+1,b+1,b)}
    }
  });
  return {P:P,N:N,C:C,I:I};
}
function bboxOf(P){var mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9],i,q;for(i=0;i<P.length;i+=3)for(q=0;q<3;q++){if(P[i+q]<mn[q])mn[q]=P[i+q];if(P[i+q]>mx[q])mx[q]=P[i+q]}return {mn:mn,mx:mx}}
var IG=0x9aa0a6,IDK=0x2b2d31,IMD=0x55595f,ILT=0xd9d9d6,IWD=0x8a6238,IBK=0x1d1e21,IWH=0xf1f1ee,IAM=0xe0a53a;
function ibx(w,h,d,x,y,z,c,r){return ["b",w,h,d,x,y,z,c,r]}
function icy(rt,rb,h,x,y,z,c,r,sg){return ["c",rt,rb,h,x,y,z,c,r,sg]}
function isp(r,x,y,z,c,sx,sy,sz){return ["s",r,x,y,z,c,sx,sy,sz]}
function isg(x0,y0,z0,x1,y1,z1,r,c){return ["g",x0,y0,z0,x1,y1,z1,r,c]}
function ilegs(x,y,z,h,sp,r,c){var o=[],i;for(i=0;i<3;i++){var a=i*2.0944+0.5;o.push(isg(x,y,z,x+Math.cos(a)*sp,y-h,z+Math.sin(a)*sp,r,c))}return o}
var ITEMS={
 person:{n:"Person",c:"People",m:"#9aa0a6",p:function(){return [icy(.07,.07,.85,-.1,.425,0,IMD),icy(.07,.07,.85,.1,.425,0,IMD),ibx(.4,.6,.22,0,1.15,0,"m"),icy(.045,.045,.6,-.25,1.12,0,IMD),icy(.045,.045,.6,.25,1.12,0,IMD),isp(.11,0,1.64,0,ILT)]}},
 seated:{n:"Seated person",c:"People",m:"#9aa0a6",p:function(){return [ibx(.14,.14,.45,-.1,.47,.2,IMD),ibx(.14,.14,.45,.1,.47,.2,IMD),icy(.06,.06,.45,-.1,.22,.43,IMD),icy(.06,.06,.45,.1,.22,.43,IMD),ibx(.4,.55,.22,0,.82,0,"m"),icy(.045,.045,.5,-.25,.8,.1,IMD,[1.22,0,0]),icy(.045,.045,.5,.25,.8,.1,IMD,[1.22,0,0]),isp(.11,0,1.24,0,ILT)]}},
 chair:{n:"Chair",c:"Furniture",m:"#b98a5a",p:function(){var o=[ibx(.45,.04,.45,0,.45,0,"m"),ibx(.45,.42,.03,0,.68,-.21,"m")];[[-.2,-.2],[.2,-.2],[-.2,.2],[.2,.2]].forEach(function(p){o.push(ibx(.04,.43,.04,p[0],.215,p[1],IWD))});return o}},
 bench:{n:"Bench",c:"Furniture",m:"#b98a5a",p:function(){return [ibx(1.5,.05,.4,0,.43,0,"m"),ibx(.05,.4,.36,-.65,.2,0,IWD),ibx(.05,.4,.36,.65,.2,0,IWD)]}},
 table:{n:"Table",c:"Furniture",m:"#b98a5a",p:function(){var o=[ibx(1.8,.04,.75,0,.74,0,"m")];[[-.8,-.3],[.8,-.3],[-.8,.3],[.8,.3]].forEach(function(p){o.push(ibx(.05,.72,.05,p[0],.36,p[1],IMD))});return o}},
 beanbag:{n:"Beanbag",c:"Furniture",m:"#6aa6d6",p:function(){return [isp(.45,0,.28,0,"m",1,.62,1),isp(.2,0,.5,-.1,"m",1.3,.5,1)]}},
 stage:{n:"Stage",c:"Staging",m:"#2b2d31",p:function(){return [ibx(2,.58,1,0,.29,0,"m"),ibx(2.02,.04,1.02,0,.6,0,IMD)]}},
 truss:{n:"Truss tower",c:"Staging",m:"#9aa0a6",p:function(){var o=[],i;[[-.15,-.15],[.15,-.15],[-.15,.15],[.15,.15]].forEach(function(p){o.push(icy(.02,.02,2.5,p[0],1.25,p[1],"m",null,10))});for(i=0;i<6;i++){var y=.1+i*.46;o.push(ibx(.3,.015,.015,0,y,-.15,"m"),ibx(.3,.015,.015,0,y,.15,"m"),ibx(.015,.015,.3,-.15,y,0,"m"),ibx(.015,.015,.3,.15,y,0,"m"))}o.push(ibx(.6,.03,.6,0,.015,0,IDK));return o}},
 wall:{n:"False wall",c:"Staging",m:"#d9d9d6",p:function(){return [ibx(3,2.4,.08,0,1.2,0,"m"),ibx(.08,.05,.5,-1.3,.025,0,IMD),ibx(.08,.05,.5,1.3,.025,0,IMD)]}},
 screen:{n:"Screen",c:"Staging",m:"#f1f1ee",p:function(){return [ibx(2.5,1.45,.04,0,1.6,0,IBK),ibx(2.4,1.35,.045,0,1.6,0,"m"),icy(.02,.02,.9,0,.45,-.05,IMD)].concat(ilegs(0,.9,-.05,.9,.5,.015,IMD))}},
 laptop:{n:"Laptop desk",c:"Tech",m:"#b98a5a",p:function(){var o=[ibx(.8,.03,.5,0,.74,0,"m")];[[-.36,-.2],[.36,-.2],[-.36,.2],[.36,.2]].forEach(function(p){o.push(ibx(.03,.72,.03,p[0],.36,p[1],IMD))});o.push(ibx(.33,.018,.23,0,.763,.02,IG),ibx(.33,.22,.012,0,.87,-.1,IDK,[-.21,0,0]));return o}},
 mixer:{n:"Mixing desk",c:"Tech",m:"#1d1e21",p:function(){var o=[ibx(1,.03,.55,0,.74,0,IMD)];[[-.46,-.22],[.46,-.22],[-.46,.22],[.46,.22]].forEach(function(p){o.push(ibx(.03,.72,.03,p[0],.36,p[1],IDK))});o.push(ibx(.6,.07,.36,0,.8,0,"m",[.14,0,0]));var i;for(i=0;i<6;i++)o.push(ibx(.04,.012,.1,-.25+i*.1,.84,.02,IAM));return o}},
 door:{n:"Door",c:"Room",m:"#b98a5a",o:[0,-.02,.9,.97],p:function(){return [ibx(1.0,.06,.12,0,2.13,0,IMD),ibx(.06,2.1,.12,-.48,1.05,0,IMD),ibx(.06,2.1,.12,.48,1.05,0,IMD),ibx(.9,2.05,.05,0,1.03,0,"m"),isp(.03,.35,1.0,.06,IG)]}},
 window:{n:"Window",c:"Room",m:"#f1f1ee",o:[0,0,.9,.9],bl:1,p:function(q){var o=[ibx(1.2,.06,.12,0,1.17,0,"m"),ibx(1.2,.06,.12,0,.03,0,"m"),ibx(.06,1.2,.12,-.57,.6,0,"m"),ibx(.06,1.2,.12,.57,.6,0,"m"),ibx(.04,1.14,.05,0,.6,0,"m"),ibx(1.08,.04,.05,0,.6,0,"m")];
   var op=q&&q.op!=null?Math.max(0,Math.min(1,+q.op)):1;
   if(q&&q.bl==="blind"&&op<0.995){var bh=(1-op)*1.08;o.push(ibx(1.06,bh,.02,0,1.14-bh/2,.075,0xe8e4da),ibx(1.1,.05,.05,0,1.15,.08,IMD))}
   else if(q&&q.bl==="curtain"){var cw=.12+(1-op)*.48;o.push(ibx(cw,1.3,.03,-.54+cw/2,.62,.085,0x8a5a5a),ibx(cw,1.3,.03,.54-cw/2,.62,.085,0x8a5a5a),ibx(1.3,.025,.025,0,1.28,.085,IMD))}
   return o}},
 pillar:{n:"Pillar",c:"Room",m:"#d9d9d6",p:function(){return [icy(.25,.25,3.7,0,1.95,0,"m",null,28),ibx(.7,.15,.7,0,.075,0,IG),ibx(.7,.15,.7,0,3.925,0,IG)]}},
 stairs:{n:"Stairs",c:"Room",m:"#9aa0a6",p:function(){var o=[],i;for(i=0;i<5;i++)o.push(ibx(1.2,.18*(i+1),.3,0,.09*(i+1),-.6+i*.3,"m"));return o}},
 cube:{n:"Scale cube",c:"Helpers",m:"#d9d9d6",p:function(){var o=[ibx(1,1,1,0,.5,0,"m")];[.25,.5,.75,.999].forEach(function(y){o.push(ibx(1.01,.012,1.01,0,y,0,IAM))});return o}}
};
var ITEM_KEYS=["person","seated","chair","bench","table","beanbag","stage","truss","wall","screen","laptop","mixer","door","window","pillar","stairs","cube"];
var ITC={};
function itemBase(k){if(ITC[k])return ITC[k];var it=ITEMS[k]||ITEMS.cube,g=partsGeo(it.p(),it.m),b=bboxOf(g.P);return ITC[k]=ITC[k]||{d:[b.mx[0]-b.mn[0],b.mx[1]-b.mn[1],b.mx[2]-b.mn[2]],c:[(b.mx[0]+b.mn[0])/2,(b.mx[1]+b.mn[1])/2,(b.mx[2]+b.mn[2])/2]}}
function itemDims(k){return itemBase(k).d.map(function(x){return +x.toFixed(3)})}
function itemGeo(pr){
  var k=ITEMS[pr.it]?pr.it:"cube",it=ITEMS[k],bs=itemBase(k),g=partsGeo(it.p({bl:pr.bl,op:pr.op}),pr.color||it.m),s=[Math.max(0.01,+pr.w||bs.d[0])/bs.d[0],Math.max(0.01,+pr.h||bs.d[1])/bs.d[1],Math.max(0.01,+pr.d||bs.d[2])/bs.d[2]],i,q;
  for(i=0;i<g.P.length;i+=3)for(q=0;q<3;q++){g.P[i+q]=(g.P[i+q]-bs.c[q])*s[q];g.N[i+q]=g.N[i+q]/s[q]}
  for(i=0;i<g.N.length;i+=3){var l=Math.hypot(g.N[i],g.N[i+1],g.N[i+2])||1;g.N[i]/=l;g.N[i+1]/=l;g.N[i+2]/=l}
  if(pr.ss){var keep=[];for(i=0;i<g.I.length;i+=3){if(g.N[g.I[i]*3+2]>0.9){keep.push(g.I[i],g.I[i+1],g.I[i+2])}}g.I=keep}/* one-sided: only the +Z face is kept, drawn with back faces culled, so it is see-through from behind */
  return g;
}
/* an opening (window or door) as a rectangle in the room's own space: [axis of its normal, wall side, a0,a1,b0,b1] per wall face */
function roomCuts(rp,rs,half,items){
  var cuts={px:[],nx:[],pz:[],nz:[]};
  items.forEach(function(q){
    var it=ITEMS[q.it];if(!it||!it.o)return;var bs=itemBase(q.it),f=it.o,sx=(q.w||bs.d[0])/bs.d[0],sy=(q.h||bs.d[1])/bs.d[1];
    var hw=f[2]*bs.d[0]*sx*q.sc[0]/2,hh=f[3]*bs.d[1]*sy*q.sc[1]/2,cx=f[0]*bs.d[0]*sx*q.sc[0],cy=f[1]*bs.d[1]*sy*q.sc[1],R=q.R,mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9],i,c=[[-hw,-hh],[hw,-hh],[hw,hh],[-hw,hh]];
    var oy=(bs.c[1]*-1)*sy*q.sc[1];
    for(i=0;i<4;i++){var lx=c[i][0]+cx,ly=c[i][1]+cy,w=[R[0]*lx+R[1]*ly+q.p[0]-rp[0],R[3]*lx+R[4]*ly+q.p[1]-rp[1],R[6]*lx+R[7]*ly+q.p[2]-rp[2]],k;for(k=0;k<3;k++){if(w[k]<mn[k])mn[k]=w[k];if(w[k]>mx[k])mx[k]=w[k]}}
    var e=[half[0]*rs[0],half[1]*rs[1],half[2]*rs[2]],tol=0.3,flat=0.06;
    function nrm(v,k){return v/e[k]}
    if(mx[0]-mn[0]<flat){var xc=(mn[0]+mx[0])/2;if(Math.abs(xc-e[0])<tol)cuts.px.push([nrm(mn[1],1),nrm(mx[1],1),nrm(mn[2],2),nrm(mx[2],2)]);else if(Math.abs(xc+e[0])<tol)cuts.nx.push([nrm(mn[2],2),nrm(mx[2],2),nrm(mn[1],1),nrm(mx[1],1)])}
    if(mx[2]-mn[2]<flat){var zc=(mn[2]+mx[2])/2;if(Math.abs(zc-e[2])<tol)cuts.pz.push([nrm(mn[0],0),nrm(mx[0],0),nrm(mn[1],1),nrm(mx[1],1)]);else if(Math.abs(zc+e[2])<tol)cuts.nz.push([nrm(mn[1],1),nrm(mx[1],1),nrm(mn[0],0),nrm(mx[0],0)])}
  });
  return cuts;
}
/* the room's six faces; walls with openings are split into cells and the cells inside an opening are left out. Colours per surface. */
function roomGeo(pr,cuts){
  var e=[pr.w/2,pr.h/2,pr.d/2],P=[],N=[],C=[],I=[],cw=hexRGB(pr.color),cf=hexRGB(pr.floorc||pr.color),cc=hexRGB(pr.ceilc||pr.color);
  var F=[[[1,0,0],[0,1,0],[0,0,1],cw,"px"],[[-1,0,0],[0,0,1],[0,1,0],cw,"nx"],[[0,1,0],[0,0,1],[1,0,0],cc,null],[[0,-1,0],[1,0,0],[0,0,1],cf,null],[[0,0,1],[1,0,0],[0,1,0],cw,"pz"],[[0,0,-1],[0,1,0],[1,0,0],cw,"nz"]];
  F.forEach(function(f){
    var n=f[0],u=f[1],v=f[2],cl=f[3],cs=(f[4]&&cuts&&cuts[f[4]])||[],as=[-1,1],bs=[-1,1],i;
    cs.forEach(function(c){[c[0],c[1]].forEach(function(x){if(x>-1&&x<1)as.push(x)});[c[2],c[3]].forEach(function(x){if(x>-1&&x<1)bs.push(x)})});
    as.sort(function(a,b){return a-b});bs.sort(function(a,b){return a-b});
    if(pr.open&&f[4]&&pr.open.indexOf(f[4])>=0)return;
    var ai,bi;for(ai=0;ai<as.length-1;ai++)for(bi=0;bi<bs.length-1;bi++){
      if(as[ai+1]-as[ai]<1e-6||bs[bi+1]-bs[bi]<1e-6)continue;
      var ma=(as[ai]+as[ai+1])/2,mb=(bs[bi]+bs[bi+1])/2,hole=cs.some(function(c){return ma>c[0]&&ma<c[1]&&mb>c[2]&&mb<c[3]});if(hole)continue;
      var k=P.length/3,q=[[as[ai],bs[bi]],[as[ai+1],bs[bi]],[as[ai+1],bs[bi+1]],[as[ai],bs[bi+1]]];
      q.forEach(function(s){P.push((n[0]+s[0]*u[0]+s[1]*v[0])*e[0],(n[1]+s[0]*u[1]+s[1]*v[1])*e[1],(n[2]+s[0]*u[2]+s[1]*v[2])*e[2]);N.push(-n[0],-n[1],-n[2]);C.push(cl[0],cl[1],cl[2],1)});
      I.push(k,k+2,k+1,k,k+3,k+2)}
  });
  return {P:P,N:N,C:C,I:I};
}
/* bodies for projectors, speakers, cameras and lights. Local frame: x right, y up, z = the way it points, origin = its position. */
function bodyOf(kind,model){
  var H=IPI/2,Y=function(x){return ibx(.02,.3,.04,x,-.06,0,IMD)};
  if(kind==="projector")return {p:[ibx(.38,.13,.3,0,0,-.15,0x33363d),icy(.052,.052,.06,0,0,-.02,IBK,[H,0,0]),ibx(.08,.134,.2,.12,0,-.15,0x4a4d54)],bot:[0,-.065,-.15],top:[0,.065,-.15],back:[0,0,-.3]};
  if(kind==="speaker")return {p:[ibx(.36,.56,.3,0,0,0,IBK),icy(.11,.11,.02,0,-.1,.15,IG,[H,0,0]),icy(.05,.05,.02,0,.15,.15,IG,[H,0,0])],bot:[0,-.28,0],top:[0,.28,0],back:[0,0,-.15]};
  if(kind==="camera")return {p:[ibx(.14,.13,.2,0,0,0,IBK),icy(.045,.045,.12,0,0,.16,IDK,[H,0,0])],bot:[0,-.065,0],top:[0,.065,0],back:[0,0,-.1]};
  if(kind==="sun")return null;
  var yoke=function(w,l){return [ibx(.02,l,.04,-w/2,-l/2+.02,0,IMD),ibx(.02,l,.04,w/2,-l/2+.02,0,IMD),ibx(w,.02,.04,0,-l+.03,0,IMD)]};
  if(model==="fresnel")return {p:[icy(.13,.13,.28,0,0,0,IDK,[H,0,0]),icy(.12,.12,.02,0,0,.15,0xcfd8e0,[H,0,0])].concat(yoke(.3,.26)),bot:[0,-.23,0],top:[0,.13,0],back:[0,0,-.14]};
  if(model==="panel")return {p:[ibx(.6,.3,.06,0,0,0,IDK),ibx(.54,.24,.01,0,0,.035,0xf4e9c8)].concat(yoke(.64,.22)),bot:[0,-.19,0],top:[0,.15,0],back:[0,0,-.03]};
  if(model==="softbox")return {p:[icy(.35,.2,.45,0,0,0,IDK,[H,IPI/4,0],4),ibx(.1,.1,.1,0,0,-.27,IMD)],bot:[0,-.2,0],top:[0,.2,0],back:[0,0,-.32]};
  if(model==="moving")return {p:[ibx(.25,.1,.25,0,-.3,0,IDK),ibx(.02,.3,.04,-.13,-.12,0,IMD),ibx(.02,.3,.04,.13,-.12,0,IMD),icy(.1,.1,.3,0,0,0,IDK,[H,0,0]),icy(.09,.09,.02,0,0,.16,0xcfd8e0,[H,0,0])],bot:[0,-.35,0],top:[0,.1,0],back:[0,0,-.15]};
  if(model==="bulb")return {p:[isp(.06,0,0,0,0xf4e9c8),icy(.025,.025,.06,0,.07,0,IMD)],bot:[0,-.06,0],top:[0,.1,0],back:[0,0,-.06]};
  return {p:[icy(.1,.1,.25,0,0,0,IDK,[H,0,0]),icy(.105,.105,.02,0,0,.13,IMD,[H,0,0])].concat(yoke(.28,.24)),bot:[0,-.21,0],top:[0,.1,0],back:[0,0,-.125]};
}
var LMODELS=[["par","Par can"],["fresnel","Fresnel"],["panel","LED panel"],["softbox","Softbox"],["moving","Moving head"],["bulb","Bulb"]];
/* what stand would it use here? rooms and tops are boxes {c:[x,y,z],h:[halfx,halfy,halfz]} */
function standDetect(p,bot,rooms,tops){
  var res={mode:"floor",cy:null,fy:0,wall:null},room=null,by=p[1]+bot[1];
  rooms.forEach(function(r){if(Math.abs(p[0]-r.c[0])<=r.h[0]&&Math.abs(p[2]-r.c[2])<=r.h[2]&&p[1]>=r.c[1]-r.h[1]-0.01&&p[1]<=r.c[1]+r.h[1]+0.01){if(!room||r.h[0]*r.h[2]<room.h[0]*room.h[2])room=r}});
  if(room){res.cy=room.c[1]+room.h[1];res.fy=room.c[1]-room.h[1];
    [[1,0,room.c[0]+room.h[0]-p[0]],[-1,0,p[0]-(room.c[0]-room.h[0])],[0,1,room.c[2]+room.h[2]-p[2]],[0,-1,p[2]-(room.c[2]-room.h[2])]].forEach(function(w){if(!res.wall||w[2]<res.wall.dist)res.wall={dir:[w[0],w[1]],dist:w[2]}})}
  var top=null;tops.forEach(function(t){if(Math.abs(p[0]-t.c[0])<=t.h[0]&&Math.abs(p[2]-t.c[2])<=t.h[2]){var y=t.c[1]+t.h[1];if(y<=by+0.35&&(top===null||y>top))top=y}});
  var onObj=top!==null&&by-top<0.35&&by-top>-0.05;
  if(top!==null&&top>res.fy&&!onObj&&by-top>0.1)res.fy=top;
  if(res.cy!==null&&res.cy-p[1]<0.7)res.mode="ceiling";
  else if(res.wall&&res.wall.dist<0.8&&p[1]>0.3)res.mode="wall";
  else if(onObj){res.mode="object";res.fy=top}
  else if(by>res.fy+0.12)res.mode="tripod";
  return res;
}
function standParts(mode,wb,wt,wk,cy,fy,wall,pole){
  var o=[],lg=0x17191c,hz;
  if(mode==="tripod"){var H=[wb[0],wb[1]-0.05,wb[2]],hg=H[1]-fy;
    if(hg>0.06){o.push(ibx(.14,.024,.14,wb[0],wb[1]-.012,wb[2],lg),isg(wb[0],wb[1]-.01,wb[2],H[0],H[1],H[2],.03,lg));var rr=Math.min(0.75,0.12+hg*0.3),i;
      for(i=0;i<3;i++){var a=0.5+i*2.0944;o.push(isg(H[0],H[1],H[2],H[0]+Math.cos(a)*rr,fy,H[2]+Math.sin(a)*rr,.014,lg))}}}
  else if(mode==="ceiling"){var ce=cy!=null?cy:wt[1]+pole;if(ce>wt[1]+0.05)o.push(ibx(.1,.04,.1,wt[0],wt[1]+.02,wt[2],lg),isg(wt[0],wt[1]+.03,wt[2],wt[0],ce-.01,wt[2],.02,lg),ibx(.28,.016,.28,wt[0],ce-.008,wt[2],lg))}
  else if(mode==="wall"&&wall){var s=wall.dist-(wk[0]*wall.dir[0]+wk[2]*wall.dir[1]);
    if(s>0.02)o.push(isg(wk[0],wk[1],wk[2],wk[0]+wall.dir[0]*s,wk[1],wk[2]+wall.dir[1]*s,.02,lg));
    o.push(ibx(.16,.16,.012,wk[0]+wall.dir[0]*Math.max(s,0),wk[1],wk[2]+wall.dir[1]*Math.max(s,0),lg,[0,Math.atan2(wall.dir[0],wall.dir[1]),0]))}
  return o;
}
/* s: {kind,model,A,Rt,U,mode,det,pole,vis}. Geometry is relative to the object's position. */
function modelGeo(s){
  var b=bodyOf(s.kind,s.model);if(!b)return null;
  var M=[s.Rt[0],s.U[0],s.A[0],s.Rt[1],s.U[1],s.A[1],s.Rt[2],s.U[2],s.A[2]],out={P:[],N:[],C:[],I:[]};
  function mv(v){return [M[0]*v[0]+M[1]*v[1]+M[2]*v[2],M[3]*v[0]+M[4]*v[1]+M[5]*v[2],M[6]*v[0]+M[7]*v[1]+M[8]*v[2]]}
  partsGeo(b.p,"#888888",M,[0,0,0],out);
  if(s.vis!==false&&s.mode&&s.mode!=="none"&&s.mode!=="floor"&&s.mode!=="object"){
    var d=s.det||{},p=standParts(s.mode,mv(b.bot),mv(b.top),mv(b.back),d.cy!=null?d.cy-s.y:null,d.fy-s.y,d.wall,s.pole||1.2);
    if(p.length)partsGeo(p,"#888888",null,[0,0,0],out)}
  return out;
}
var SMODES=[["auto","Automatic"],["tripod","Tripod"],["ceiling","Ceiling mount"],["wall","Wall mount"],["floor","On the floor"],["none","None"]];
function standWord(m){return {tripod:"Tripod",ceiling:"Ceiling mount",wall:"Wall mount",floor:"On the floor",object:"On an object",none:"No stand"}[m]||m}
/* the mode in use: an override wins, otherwise what was detected */
function standPick(over,det){return !over||over==="auto"?det.mode:over}
/* /ITEMS-CORE */

function f32(g,cull){return {pos:new Float32Array(g.P),nor:new Float32Array(g.N),col:new Float32Array(g.C),idx:new Uint32Array(g.I),cull:cull}}
function viewItem(o){var sz=o.size||itemDims(o.item);return f32(itemGeo({it:o.item,w:sz[0],h:sz[1],d:sz[2],color:o.colour,bl:o.blind,op:o.blindOpen,ss:o.oneSided===true}),o.oneSided===true)}
function viewRoom(o){
  var sz=o.size||[10,3,8],s=o.scale||1,ax=(o.scaleAxes&&o.scaleAxes.length===3)?o.scaleAxes:[1,1,1],p=o.position||[0,0,0],items=[];
  (S.objects||[]).forEach(function(q){if(q.type!=="item"||!ITEMS[q.item]||!ITEMS[q.item].o||q.visible===false)return;var qs=q.scale||1,qa=(q.scaleAxes&&q.scaleAxes.length===3)?q.scaleAxes:[1,1,1],qz=q.size||itemDims(q.item);
    items.push({it:q.item,p:q.position||[0,0,0],R:rFromEuler.apply(null,q.rotationDeg||[0,0,0]),w:qz[0],h:qz[1],sc:[qs*qa[0],qs*qa[1],qs*qa[2]]})});
  var cuts=roomCuts(p,[s*ax[0],s*ax[1],s*ax[2]],[sz[0]/2,sz[1]/2,sz[2]/2],items);
  return f32(roomGeo({w:sz[0],h:sz[1],d:sz[2],color:o.colour,floorc:o.floorColour,ceilc:o.ceilingColour,open:Array.isArray(o.openSides)?o.openSides:undefined},cuts),true)}
function primGeom(pr){
  var w=Math.max(0.01,+pr.w||1),h=Math.max(0.01,+pr.h||1),d=Math.max(0.01,+pr.d||1),c=hexRGB(pr.color),t=pr.t,e=[w/2,h/2,d/2],P=[],N=[],I=[],i,j;
  function vtx(x,y,z,nx,ny,nz){P.push(x,y,z);N.push(nx,ny,nz);return P.length/3-1}
  function face(n,u,v){
    var k=P.length/3,q=[[-1,-1],[1,-1],[1,1],[-1,1]];
    q.forEach(function(s){vtx((n[0]+s[0]*u[0]+s[1]*v[0])*e[0],(n[1]+s[0]*u[1]+s[1]*v[1])*e[1],(n[2]+s[0]*u[2]+s[1]*v[2])*e[2],n[0],n[1],n[2])});
    I.push(k,k+1,k+2,k,k+2,k+3);
  }
  if(t==="box"||t==="room"){
    face([1,0,0],[0,1,0],[0,0,1]);face([-1,0,0],[0,0,1],[0,1,0]);face([0,1,0],[0,0,1],[1,0,0]);
    face([0,-1,0],[1,0,0],[0,0,1]);face([0,0,1],[1,0,0],[0,1,0]);face([0,0,-1],[0,1,0],[1,0,0]);
  }else if(t==="plane"){
    face([0,0,1],[1,0,0],[0,1,0]);for(i=0;i<N.length;i++)if(i%3===2)N[i]=1;
  }else if(t==="cylinder"){
    var seg=32,rx=w/2,rz=d/2,k0;
    for(i=0;i<seg;i++){
      var a0=i/seg*Math.PI*2,a1=(i+1)/seg*Math.PI*2,c0=Math.cos(a0),s0=Math.sin(a0),c1=Math.cos(a1),s1=Math.sin(a1);
      k0=P.length/3;
      vtx(c0*rx,-e[1],s0*rz,c0,0,s0);vtx(c1*rx,-e[1],s1*rz,c1,0,s1);vtx(c1*rx,e[1],s1*rz,c1,0,s1);vtx(c0*rx,e[1],s0*rz,c0,0,s0);
      I.push(k0,k0+3,k0+2,k0,k0+2,k0+1);
      k0=P.length/3;vtx(0,e[1],0,0,1,0);vtx(c0*rx,e[1],s0*rz,0,1,0);vtx(c1*rx,e[1],s1*rz,0,1,0);I.push(k0,k0+2,k0+1);
      k0=P.length/3;vtx(0,-e[1],0,0,-1,0);vtx(c0*rx,-e[1],s0*rz,0,-1,0);vtx(c1*rx,-e[1],s1*rz,0,-1,0);I.push(k0,k0+1,k0+2);
    }
  }else{
    var la=14,lo=28;
    for(i=0;i<=la;i++){var th=i/la*Math.PI,st=Math.sin(th),ct=Math.cos(th);
      for(j=0;j<=lo;j++){var ph=j/lo*Math.PI*2,x=st*Math.cos(ph),z=st*Math.sin(ph),y=ct;
        var nx=x/e[0],ny=y/e[1],nz=z/e[2],nl=Math.hypot(nx,ny,nz)||1;vtx(x*e[0],y*e[1],z*e[2],nx/nl,ny/nl,nz/nl)}}
    for(i=0;i<la;i++)for(j=0;j<lo;j++){var a=i*(lo+1)+j,b=a+lo+1;I.push(a,a+1,b,a+1,b+1,b)}
  }
  var room=t==="room";
  if(room){for(i=0;i<N.length;i++)N[i]=-N[i];for(i=0;i+2<I.length;i+=3){var tmp=I[i+1];I[i+1]=I[i+2];I[i+2]=tmp}}
  var nv=P.length/3,col=new Float32Array(nv*4);
  for(i=0;i<nv;i++){col[i*4]=c[0];col[i*4+1]=c[1];col[i*4+2]=c[2];col[i*4+3]=1}
  return {pos:new Float32Array(P),nor:new Float32Array(N),col:col,idx:Uint32Array.from(I),cull:room};
}

/* ---------- the editor's mesh lighting, copied word for word ---------- */
var LGLSL="uniform int uLN;uniform vec4 uLP[8];uniform vec3 uLC[8];uniform vec4 uLA[8];uniform vec4 uLD[8];uniform vec4 uLS[8];uniform vec4 uSC;\n"+
"vec3 lightAt(vec3 n,vec3 wp,vec3 amb){vec3 L=amb;\n"+
" for(int i=0;i<8;i++){if(i>=uLN)break;vec3 ld;float at=1.0;float ty=uLP[i].w;\n"+
"  if(ty<0.5)ld=uLP[i].xyz;else{vec3 dv=uLP[i].xyz-wp;float dd=length(dv);ld=dv/max(dd,1e-4);\n"+
"   if(uLA[i].x>0.0)at=pow(clamp(1.0-dd/uLA[i].x,0.0,1.0),uLA[i].y);else at=1.0/(1.0+dd*dd*1.5);\n"+
"   if(ty>1.5)at*=smoothstep(uLA[i].z,uLA[i].w,dot(-ld,uLD[i].xyz));}\n"+
"  float k;if(uLS[i].x>0.5){float g=dot(wp-uSC.xyz,ld)/max(uSC.w,1e-3);float sf=max(uLS[i].z,0.02);k=mix(1.0,smoothstep(-sf,sf,g),uLS[i].y);}else k=max(dot(n,ld),0.0);\n"+
"  L+=uLC[i]*k*at;}\n return L;}\n";
var SHGLSL="uniform mat4 uSM[2];uniform vec2 uSB[2];uniform highp sampler2DShadow uSh0;uniform highp sampler2DShadow uSh1;\n"+
"float shTap(int sl,vec3 q){return sl==0?texture(uSh0,q):texture(uSh1,q);}\n"+
"float shadowF(int i,vec3 wp,vec3 n){float s=uLS[i].w;if(s<0.5)return 1.0;int sl=s>1.5?1:0;\n"+
" float tx=uSB[sl].x*(uLP[i].w<0.5?1.0:length(uLP[i].xyz-wp));vec4 v=uSM[sl]*vec4(wp+n*tx*1.5,1.0);vec3 q=v.xyz/v.w*0.5+0.5;\n"+
" if(q.x<0.0||q.x>1.0||q.y<0.0||q.y>1.0||q.z>1.0)return 1.0;q.z-=uSB[sl].y;float e=1.0/2048.0,a=0.0;\n"+
" for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)a+=shTap(sl,vec3(q.xy+vec2(float(x),float(y))*e,q.z));return a/9.0;}\n";
LGLSL=LGLSL.replace("vec3 lightAt(",SHGLSL+"vec3 lightAt(").replace("L+=uLC[i]*k*at;","L+=uLC[i]*k*at*shadowF(i,wp,n);");
var PJGLSL="uniform mat4 uPJM[2];uniform vec4 uPJP[2];uniform vec2 uPJZ[2];uniform int uPJN;uniform sampler2D uPJT0;uniform sampler2D uPJT1;uniform highp sampler2DShadow uPJD0;uniform highp sampler2DShadow uPJD1;\n"+
"float pjTap(int i,vec3 q){return i==0?texture(uPJD0,q):texture(uPJD1,q);}\n"+
"vec3 pjAt(int i,vec3 wp,vec3 n0){vec4 c=uPJM[i]*vec4(wp,1.0);if(c.w<0.05)return vec3(0.0);vec3 nd=c.xyz/c.w;if(abs(nd.x)>1.0||abs(nd.y)>1.0)return vec3(0.0);\n"+
" vec3 tl=uPJP[i].xyz-wp;float dist=length(tl);vec3 dl=tl/max(dist,0.001);float cs=dot(n0,dl);vec3 ns=cs>=0.0?n0:-n0;cs=abs(cs);if(cs<0.002)return vec3(0.0);\n"+
" vec4 v=uPJM[i]*vec4(wp+ns*dist*0.004,1.0);vec3 q=v.xyz/v.w*0.5+0.5;float fz=uPJZ[i].y,nz=uPJZ[i].x;q.z-=fz*nz/((fz-nz)*v.w*v.w)*(0.02+0.05*(1.0-cs));\n"+
" float e=1.0/2048.0,a=0.0;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)a+=pjTap(i,vec3(q.xy+vec2(float(x),float(y))*e,q.z));a/=9.0;\n"+
" vec2 uv=nd.xy*0.5+0.5;vec3 col=(i==0?texture(uPJT0,uv):texture(uPJT1,uv)).rgb;return col*uPJP[i].w*cs*a;}\n";
var VS="precision highp float;precision highp int;in vec3 position;in vec3 normal;in vec4 color;uniform mat4 modelMatrix;uniform vec3 uNS;uniform mat4 viewMatrix;uniform mat4 projectionMatrix;out vec3 vN;out vec3 vW;out vec4 vC;\n"+
"void main(){vec4 w=modelMatrix*vec4(position,1.0);vW=w.xyz;vN=mat3(modelMatrix)*(normal/(uNS*uNS));vC=color;gl_Position=projectionMatrix*viewMatrix*w;}";
var FS="precision highp float;precision highp int;in vec3 vN;in vec3 vW;in vec4 vC;uniform vec3 cameraPosition;uniform vec3 uAmb;"+LGLSL+PJGLSL+"out vec4 o;\n"+
"void main(){vec3 n=normalize(vN);vec3 g=n;if(dot(n,cameraPosition-vW)<0.0)n=-n;vec3 L=lightAt(n,vW,uAmb);if(uPJN>0)L+=pjAt(0,vW,g);if(uPJN>1)L+=pjAt(1,vW,g);\n o=vec4(vC.rgb*L,1.0);}";

function todSun(h,dirDeg){
  h=+h;var el=Math.sin((h-6)/12*Math.PI)*62,az=((+dirDeg||0)+(h-12)*15)*Math.PI/180,D=Math.PI/180;
  if(el<=1)return {d:[0,1,0],c:[1,1,1],k:0};
  var ce=Math.cos(el*D),lo=Math.max(0,Math.min(1,1-el/28));
  return {d:[Math.sin(az)*ce,Math.sin(el*D),Math.cos(az)*ce],c:[1,1-0.38*lo,1-0.72*lo],k:Math.min(1.4,0.25+el/62*1.15)};
}
var todOn=false,todH=14,todD=0;
function lightsData(objs){
  var lp=new Float32Array(32),lc=new Float32Array(24),la=new Float32Array(32),ld=new Float32Array(32),ls=new Float32Array(32),n=0,D=Math.PI/180,sh=[];
  objs.forEach(function(o){
    if(n>=8||o.visible===false||o.type!=="light")return;
    var R=rFromEuler.apply(null,o.rotationDeg||[0,0,0]),c=hexRGB(o.colour||"#ffffff"),it=o.intensity==null?1:o.intensity,p=o.position||[0,0,0];
    if(o.light==="sun"){var l=Math.hypot(R[1],R[4],R[7])||1;lp.set([R[1]/l,R[4]/l,R[7]/l,0],n*4)}
    else lp.set([p[0],p[1],p[2],o.light==="spot"?2:1],n*4);
    lc.set([c[0]*it,c[1]*it,c[2]*it],n*3);
    var co=clamp(lx(o,"cone"),2,170)*D,ci=co*(1-clamp(lx(o,"soft"),0.02,1));
    la.set([lx(o,"range"),lx(o,"fall"),Math.cos(co*0.5),Math.cos(ci*0.5)],n*4);
    if(o.light==="spot"){var l2=Math.hypot(R[1],R[4],R[7])||1;ld.set([-R[1]/l2,-R[4]/l2,-R[7]/l2,0],n*4)}
    var slot=0;if(o.light!=="point"&&lx(o,"shadow")&&sh.length<2){sh.push({o:o,i:n});slot=sh.length}
    ls.set([lx(o,"side")==="gradient"?1:0,lx(o,"sstr"),lx(o,"ssoft"),slot],n*4);
    n++;
  });
  if(todOn&&n<8){var sd=todSun(todH,todD);lp.set([sd.d[0],sd.d[1],sd.d[2],0],n*4);lc.set([sd.c[0]*sd.k,sd.c[1]*sd.k,sd.c[2]*sd.k],n*3);la.set([0,1,-1,-1],n*4);ls.set([0,0,0,0],n*4);n++}
  if(!n){lp.set([0.42,0.78,0.46,0],0);lc.set([1,1,1],0);n=1}
  return {lp:lp,lc:lc,la:la,ld:ld,ls:ls,n:n,sh:sh};
}
function vec4s(a){var r=[],i;for(i=0;i<8;i++)r.push(new T.Vector4(a[i*4],a[i*4+1],a[i*4+2],a[i*4+3]));return r}
function vec3s(a){var r=[],i;for(i=0;i<8;i++)r.push(new T.Vector3(a[i*3],a[i*3+1],a[i*3+2]));return r}

/* ---------- build ---------- */
var S=JSON.parse(document.getElementById("scene").textContent),OPT={};
(function(){var t=S.environment&&S.environment.timeOfDay;if(t&&isFinite(+t.hour)){todOn=true;todH=+t.hour;todD=+t.sunDirection||0}})();
location.search.replace(/^\?/,"").split("&").forEach(function(kv){var a=kv.split("=");if(a[0])OPT[a[0]]=decodeURIComponent(a[1]||"")});
var env=S.environment||{},bg=hexRGB(env.background||"#0a0c0d"),amb=env.ambient==null?0.2:+env.ambient;
var cv=document.getElementById("c");
var renderer=new T.WebGLRenderer({canvas:cv,antialias:OPT.aa!=="0",alpha:false,preserveDrawingBuffer:true});
renderer.outputColorSpace=T.LinearSRGBColorSpace;renderer.toneMapping=T.NoToneMapping;renderer.setClearColor(new T.Color(bg[0],bg[1],bg[2]),1);
var scene=new T.Scene(),cam=new T.PerspectiveCamera(50,1,0.01,500),root=new T.Group();scene.add(root);
var L=lightsData(S.objects||[]),shapes=[],cams=[],projs=[],spks=[];
/* ---------- shadows: same maths as the editor ---------- */
var SHS=2048,SHDT=[],SHRT=[],shU={uSM:{value:[new T.Matrix4(),new T.Matrix4()]},uSB:{value:[new T.Vector2(),new T.Vector2()]},uSh0:{value:null},uSh1:{value:null}};
function mk4(a,b){var o=new Float32Array(16),i,j,k,s;for(i=0;i<4;i++)for(j=0;j<4;j++){s=0;for(k=0;k<4;k++)s+=a[k*4+i]*b[j*4+k];o[j*4+i]=s}return o}
function persp4(f,a,n,fa){var t=1/Math.tan(f/2);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(fa+n)/(n-fa),-1,0,0,2*fa*n/(n-fa),0])}
function ortho4(r,n,f){return new Float32Array([1/r,0,0,0,0,1/r,0,0,0,0,-2/(f-n),0,0,0,-(f+n)/(f-n),1])}
function look4(e,t,up){
  var z=[e[0]-t[0],e[1]-t[1],e[2]-t[2]],l=Math.hypot(z[0],z[1],z[2])||1;z=[z[0]/l,z[1]/l,z[2]/l];
  var x=[up[1]*z[2]-up[2]*z[1],up[2]*z[0]-up[0]*z[2],up[0]*z[1]-up[1]*z[0]];l=Math.hypot(x[0],x[1],x[2])||1;x=[x[0]/l,x[1]/l,x[2]/l];
  var y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];
  var dot=function(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]};
  return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1]);
}
function shBounds(ms){
  var mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
  ms.forEach(function(m){var e=m.geometry.boundingBox,M=m.matrix.elements;
    for(var i=0;i<8;i++){var x=i&1?e.max.x:e.min.x,y=i&2?e.max.y:e.min.y,z=i&4?e.max.z:e.min.z;
      var w=[M[0]*x+M[4]*y+M[8]*z+M[12],M[1]*x+M[5]*y+M[9]*z+M[13],M[2]*x+M[6]*y+M[10]*z+M[14]];
      for(var k=0;k<3;k++){if(w[k]<mn[k])mn[k]=w[k];if(w[k]>mx[k])mx[k]=w[k]}}});
  return {c:[(mn[0]+mx[0])/2,(mn[1]+mx[1])/2,(mn[2]+mx[2])/2],r:Math.max(0.5,Math.hypot(mx[0]-mn[0],mx[1]-mn[1],mx[2]-mn[2])/2)};
}
function shLight(o,i,B){
  var up0=[0,1,0],eye,tg=B.c,P,tx,bias;
  if(o.light==="sun"){
    var d=[L.lp[i*4],L.lp[i*4+1],L.lp[i*4+2]];eye=[B.c[0]+d[0]*(B.r+0.5),B.c[1]+d[1]*(B.r+0.5),B.c[2]+d[2]*(B.r+0.5)];
    if(Math.abs(d[1])>0.99)up0=[0,0,1];
    var f=2*B.r+1;P=ortho4(B.r,0.1,f);tx=2*B.r/SHS;bias=1.5*tx/(f-0.1);
  }else{
    eye=[L.lp[i*4],L.lp[i*4+1],L.lp[i*4+2]];var a=[L.ld[i*4],L.ld[i*4+1],L.ld[i*4+2]];tg=[eye[0]+a[0],eye[1]+a[1],eye[2]+a[2]];
    if(Math.abs(a[1])>0.99)up0=[0,0,1];
    var fov=Math.min(170,clamp(lx(o,"cone"),2,170)+8),far=Math.hypot(eye[0]-B.c[0],eye[1]-B.c[1],eye[2]-B.c[2])+B.r+1;
    P=persp4(fov*Math.PI/180,1,0.1,far);tx=2*Math.tan(fov*Math.PI/360)/SHS;bias=0.0005;
  }
  return {vp:mk4(P,look4(eye,tg,up0)),sb:[tx,bias]};
}
var shDepthMat=new T.RawShaderMaterial({glslVersion:T.GLSL3,side:T.DoubleSide,colorWrite:false,polygonOffset:true,polygonOffsetFactor:1.5,polygonOffsetUnits:2,
  vertexShader:"precision highp float;in vec3 position;uniform mat4 modelMatrix;uniform mat4 uLVP;void main(){gl_Position=uLVP*modelMatrix*vec4(position,1.0);}",
  fragmentShader:"precision highp float;out vec4 o;void main(){o=vec4(1.0);}",uniforms:{uLVP:{value:new T.Matrix4()}}});
function shTarget(size){
  var dt=new T.DepthTexture(size,size);dt.format=T.DepthFormat;dt.type=T.UnsignedIntType;dt.compareFunction=T.LessEqualCompare;dt.minFilter=dt.magFilter=T.LinearFilter;dt.generateMipmaps=false;
  var rt=new T.WebGLRenderTarget(size,size,{depthBuffer:true,depthTexture:dt,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false});
  return rt;
}
var pjBlank=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1,T.RGBAFormat,T.UnsignedByteType);pjBlank.needsUpdate=true;
var pjU={uPJM:{value:[new T.Matrix4(),new T.Matrix4()]},uPJP:{value:[new T.Vector4(),new T.Vector4()]},uPJZ:{value:[new T.Vector2(),new T.Vector2()]},uPJN:{value:0},uPJT0:{value:pjBlank},uPJT1:{value:pjBlank},uPJD0:{value:null},uPJD1:{value:null}},PJRT=[],pjMed=[];
var shDummy=null;
function shDummyInit(){if(shDummy)return;shDummy=shTarget(1);renderer.setRenderTarget(shDummy);renderer.clear(false,true,false);renderer.setRenderTarget(null)}
function shadowPass(){
  if(!L.sh.length){shDummyInit();shU.uSh0.value=shU.uSh1.value=shDummy.depthTexture;return}
  var ms=shapes.filter(function(m){return m.visible}),B=shBounds(ms),k,hid=[];
  shapes.forEach(function(m){if(m.userData.o.type==="room"&&m.visible){m.visible=false;hid.push(m)}});
  pjMeshes.forEach(function(m){if(m.visible){m.visible=false;hid.push(m)}});
  var bv=beams.visible;beams.visible=false;scene.overrideMaterial=shDepthMat;
  for(k=0;k<L.sh.length;k++){
    if(!SHRT[k])SHRT[k]=shTarget(SHS);
    var Lm=shLight(L.sh[k].o,L.sh[k].i,B);
    shDepthMat.uniforms.uLVP.value.fromArray(Lm.vp);
    shU.uSM.value[k].fromArray(Lm.vp);shU.uSB.value[k].set(Lm.sb[0],Lm.sb[1]);
    renderer.setRenderTarget(SHRT[k]);renderer.clear(false,true,false);renderer.render(scene,cam);
  }
  renderer.setRenderTarget(null);scene.overrideMaterial=null;beams.visible=bv;hid.forEach(function(m){m.visible=true});
  shU.uSh0.value=SHRT[0].depthTexture;shU.uSh1.value=SHRT[1]?SHRT[1].depthTexture:SHRT[0].depthTexture;
}
/* ---------- projector pictures: the file is embedded in the scene (projector.picture = {mime,data}); same maths as the editor ---------- */
function pjRot(o){return o._R||rFromEuler.apply(null,o.rotationDeg||[0,0,0])}
function pjBasisV(o){
  var R=pjRot(o),pr=o.projector||{},rl=(+pr.rollDeg||0)*Math.PI/180;
  var a=[-R[1],-R[4],-R[7]],l0=Math.hypot(a[0],a[1],a[2])||1;a=[a[0]/l0,a[1]/l0,a[2]/l0];
  var up=Math.abs(a[1])>0.99?[0,0,-1]:[0,1,0],d=up[0]*a[0]+up[1]*a[1]+up[2]*a[2];up=[up[0]-a[0]*d,up[1]-a[1]*d,up[2]-a[2]*d];var l=Math.hypot(up[0],up[1],up[2])||1;up=[up[0]/l,up[1]/l,up[2]/l];
  var rt=[a[1]*up[2]-a[2]*up[1],a[2]*up[0]-a[0]*up[2],a[0]*up[1]-a[1]*up[0]],c=Math.cos(rl),sn=Math.sin(rl);
  return {aim:a,right:[rt[0]*c+up[0]*sn,rt[1]*c+up[1]*sn,rt[2]*c+up[2]*sn],up:[up[0]*c-rt[0]*sn,up[1]*c-rt[1]*sn,up[2]*c-rt[2]*sn]};
}
function pjCalc(o,n,f){
  var B=pjBasisV(o),W=o.position,pr=o.projector||{},t=clamp(+pr.throwRatio||1.6,0.2,6),as=clamp(+pr.aspect||1.7778,0.3,4),sx=+pr.shiftX||0,sy=+pr.shiftY||0,a=(f+n)/(f-n),c=-2*f*n/(f-n),R=B.right,U=B.up,A=B.aim,i;
  var r0=[],r1=[];for(i=0;i<3;i++){r0.push(2*t*R[i]-2*sx*A[i]);r1.push(2*t*as*U[i]-2*sy*A[i])}
  var r2=[a*A[0],a*A[1],a*A[2]],d=function(r){return -(r[0]*W[0]+r[1]*W[1]+r[2]*W[2])};
  return new Float32Array([r0[0],r1[0],r2[0],A[0],r0[1],r1[1],r2[1],A[1],r0[2],r1[2],r2[2],A[2],d(r0),d(r1),d(r2)+c,d(A)]);
}
function pjGridDraw(cv,w,h){
  cv.width=w;cv.height=h;var g=cv.getContext("2d"),i,cols=Math.max(4,Math.round(16*w/h/1.7778)),rows=9;
  g.fillStyle="#14161c";g.fillRect(0,0,w,h);
  g.strokeStyle="rgba(255,255,255,.55)";g.lineWidth=Math.max(1,w/640);
  for(i=1;i<cols;i++){g.beginPath();g.moveTo(w*i/cols,0);g.lineTo(w*i/cols,h);g.stroke()}
  for(i=1;i<rows;i++){g.beginPath();g.moveTo(0,h*i/rows);g.lineTo(w,h*i/rows);g.stroke()}
  g.strokeStyle="#ffd23f";g.lineWidth=Math.max(2,w/160);g.strokeRect(g.lineWidth/2,g.lineWidth/2,w-g.lineWidth,h-g.lineWidth);
  g.strokeStyle="#4fd1ff";g.lineWidth=Math.max(1,w/400);g.beginPath();g.moveTo(0,0);g.lineTo(w,h);g.moveTo(w,0);g.lineTo(0,h);g.stroke();
  g.beginPath();g.arc(w/2,h/2,h*0.4,0,7);g.stroke();g.beginPath();g.arc(w/2,h/2,h*0.2,0,7);g.stroke();
  g.fillStyle="#ff4d6d";var q=Math.round(h*0.11);g.fillRect(0,0,q,q);g.fillStyle="#5dd16f";g.fillRect(w-q,0,q,q);g.fillStyle="#4d8bff";g.fillRect(0,h-q,q,q);g.fillStyle="#ffffff";g.fillRect(w-q,h-q,q,q);
  g.fillStyle="#fff";g.font="bold "+Math.round(h*0.07)+"px sans-serif";g.textAlign="center";g.textBaseline="middle";g.fillText("TEST GRID",w/2,h/2);
  g.font=Math.round(h*0.04)+"px sans-serif";g.fillText(w+" x "+h+"  (top edge is the top of the picture)",w/2,h*0.58);
}
function pjLoadAll(){
  projs.forEach(function(o){
    var pc=o.projector&&o.projector.picture,tg=(o.projector||{}).testGrid;
    if(tg===true||((!pc||!pc.data)&&tg!==false)){var asp=clamp(+(o.projector||{}).aspect||1.7778,0.3,4),gw=1280,gh=Math.round(gw/asp),cv=document.createElement("canvas");pjGridDraw(cv,gw,gh);
      var gt=new T.Texture(cv);gt.minFilter=gt.magFilter=T.LinearFilter;gt.generateMipmaps=false;gt.needsUpdate=true;pjMed.push({o:o,tex:gt,vid:null,ready:true});return}
    if(!pc||!pc.data)return;var m={o:o,tex:null,vid:null,ready:false};pjMed.push(m);
    var vid=/^video\//.test(pc.mime||"");
    fetch(pc.data).then(function(r){return r.blob()}).then(function(b){
      var u=URL.createObjectURL(b);
      if(vid){var v=document.createElement("video");v.muted=true;v.loop=true;v.playsInline=true;v.preload="auto";
        v.addEventListener("loadeddata",function(){var tx=new T.VideoTexture(v);tx.minFilter=tx.magFilter=T.LinearFilter;tx.generateMipmaps=false;m.tex=tx;m.vid=v;m.ready=true;try{v.play().catch(function(){})}catch(_){}need=true});v.src=u}
      else{var im=new Image();im.onload=function(){var tx=new T.Texture(im);tx.minFilter=tx.magFilter=T.LinearFilter;tx.generateMipmaps=false;tx.needsUpdate=true;m.tex=tx;m.ready=true;need=true};im.src=u}
    }).catch(function(){});
  });
}
function pjPass(){
  shDummyInit();
  var act=pjMed.filter(function(m){return m.ready&&(+(m.o.projector||{}).lumens||3000)>0&&m.o.visible!==false&&!(m.o.projector||{}).off}).slice(0,2),k;
  pjU.uPJN.value=act.length;
  if(!act.length){pjU.uPJT0.value=pjU.uPJT1.value=pjBlank;pjU.uPJD0.value=pjU.uPJD1.value=shDummy.depthTexture;return}
  var ms=shapes.filter(function(m){return m.visible}),B=shBounds(ms),hid=[];
  shapes.forEach(function(m){if(m.userData.o.type==="room"&&m.visible){m.visible=false;hid.push(m)}});
  pjMeshes.forEach(function(m){if(m.visible){m.visible=false;hid.push(m)}});
  var bv=beams.visible;beams.visible=false;scene.overrideMaterial=shDepthMat;
  for(k=0;k<act.length;k++){
    var o=act[k].o,W=o.position,n=0.1,f=Math.hypot(W[0]-B.c[0],W[1]-B.c[1],W[2]-B.c[2])+B.r+1,vp=pjCalc(o,n,f);
    if(!PJRT[k])PJRT[k]=shTarget(SHS);
    shDepthMat.uniforms.uLVP.value.fromArray(vp);
    pjU.uPJM.value[k].fromArray(vp);pjU.uPJP.value[k].set(W[0],W[1],W[2],clamp((+(o.projector||{}).lumens||3000)/3000,0,5));pjU.uPJZ.value[k].set(n,f);
    renderer.setRenderTarget(PJRT[k]);renderer.clear(false,true,false);renderer.render(scene,cam);
  }
  renderer.setRenderTarget(null);scene.overrideMaterial=null;beams.visible=bv;hid.forEach(function(m){m.visible=true});
  pjU.uPJT0.value=act[0].tex;pjU.uPJT1.value=(act[1]||act[0]).tex;pjU.uPJD0.value=PJRT[0].depthTexture;pjU.uPJD1.value=(PJRT[1]||PJRT[0]).depthTexture;
}
(S.objects||[]).forEach(function(o){
  if(o.type==="camera"){cams.push(o);return}
  if(o.type==="light")return;
  if(o.type==="projector"){projs.push(o);return}
  if(o.type==="speaker"){spks.push(o);return}
  var sz=o.size||[1,1,1],g=o.type==="item"&&ITEMS[o.item]?viewItem(o):o.type==="room"?viewRoom(o):primGeom({t:o.type,w:sz[0],h:sz[1],d:sz[2],color:o.colour});
  var geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.BufferAttribute(g.pos,3));geo.setAttribute("normal",new T.BufferAttribute(g.nor,3));geo.setAttribute("color",new T.BufferAttribute(g.col,4));geo.setIndex(new T.BufferAttribute(g.idx,1));
  var s=o.scale||1,ax=(o.scaleAxes&&o.scaleAxes.length===3)?o.scaleAxes:[1,1,1],sc=[s*ax[0],s*ax[1],s*ax[2]],p=o.position||[0,0,0],R=rFromEuler.apply(null,o.rotationDeg||[0,0,0]);
  var mat=new T.RawShaderMaterial({glslVersion:T.GLSL3,vertexShader:VS,fragmentShader:FS,side:g.cull?T.FrontSide:T.DoubleSide,
    uniforms:{uAmb:{value:new T.Vector3(amb,amb,amb)},uLN:{value:L.n},uLP:{value:vec4s(L.lp)},uLC:{value:vec3s(L.lc)},uLA:{value:vec4s(L.la)},uLD:{value:vec4s(L.ld)},uLS:{value:vec4s(L.ls)},uSC:{value:new T.Vector4(p[0],p[1],p[2],1.9*s)},uNS:{value:new T.Vector3(sc[0],sc[1],sc[2])},uSM:shU.uSM,uSB:shU.uSB,uSh0:shU.uSh0,uSh1:shU.uSh1,uPJM:pjU.uPJM,uPJP:pjU.uPJP,uPJZ:pjU.uPJZ,uPJN:pjU.uPJN,uPJT0:pjU.uPJT0,uPJT1:pjU.uPJT1,uPJD0:pjU.uPJD0,uPJD1:pjU.uPJD1}});
  var m=new T.Mesh(geo,mat);m.matrixAutoUpdate=false;
  m.matrix.set(R[0]*sc[0],R[1]*sc[1],R[2]*sc[2],p[0],R[3]*sc[0],R[4]*sc[1],R[5]*sc[2],p[1],R[6]*sc[0],R[7]*sc[1],R[8]*sc[2],p[2],0,0,0,1);
  m.visible=o.visible!==false;m.frustumCulled=false;m.userData={o:o,base:o.position.slice(),scale:s,sc:sc,colour:o.colour};
  root.add(m);shapes.push(m);
});

/* ---------- projector beams: the picture each projector throws, drawn as an outline (same maths as the editor) ---------- */
var beams=new T.Group();beams.visible=false;scene.add(beams);
function pjLines(o){
  var R=pjRot(o),pr=o.projector||{},th=clamp(+pr.throwRatio||1.6,0.2,6),asp=clamp(+pr.aspect||1.7778,0.3,4),sx=+pr.shiftX||0,sy=+pr.shiftY||0,rl=(+pr.rollDeg||0)*Math.PI/180,len=clamp(+pr.beamLength||6,0.5,60);
  var a=[-R[1],-R[4],-R[7]],l0=Math.hypot(a[0],a[1],a[2])||1;a=[a[0]/l0,a[1]/l0,a[2]/l0];
  var up=Math.abs(a[1])>0.99?[0,0,-1]:[0,1,0],d=up[0]*a[0]+up[1]*a[1]+up[2]*a[2];up=[up[0]-a[0]*d,up[1]-a[1]*d,up[2]-a[2]*d];var l=Math.hypot(up[0],up[1],up[2])||1;up=[up[0]/l,up[1]/l,up[2]/l];
  var rt=[a[1]*up[2]-a[2]*up[1],a[2]*up[0]-a[0]*up[2],a[0]*up[1]-a[1]*up[0]],c=Math.cos(rl),sn=Math.sin(rl);
  var right=[rt[0]*c+up[0]*sn,rt[1]*c+up[1]*sn,rt[2]*c+up[2]*sn],upr=[up[0]*c-rt[0]*sn,up[1]*c-rt[1]*sn,up[2]*c-rt[2]*sn];
  var W=o.position,w=len/th,h=w/asp,cn=[0,1,2].map(function(i){return W[i]+a[i]*len+upr[i]*sy*h+right[i]*sx*w}),k=[];
  [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(q){k.push([0,1,2].map(function(i){return cn[i]+right[i]*q[0]*w/2+upr[i]*q[1]*h/2}))});
  var out=[],i;for(i=0;i<4;i++){out.push(W[0],W[1],W[2],k[i][0],k[i][1],k[i][2]);var n=k[(i+1)%4];out.push(k[i][0],k[i][1],k[i][2],n[0],n[1],n[2])}
  var tm=[0,1,2].map(function(i){return (k[2][i]+k[3][i])/2}),ah=Math.max(0.15,h*0.18);out.push(tm[0],tm[1],tm[2],tm[0]+upr[0]*ah,tm[1]+upr[1]*ah,tm[2]+upr[2]*ah);
  return out;
}
var beamMat=new T.LineBasicMaterial({color:new T.Color(0.91,0.83,0.65),depthTest:false,transparent:true,opacity:0.9});
projs.forEach(function(o){var g=new T.BufferGeometry();g.setAttribute("position",new T.BufferAttribute(new Float32Array(pjLines(o)),3));var ls=new T.LineSegments(g,beamMat);ls.frustumCulled=false;ls.renderOrder=10;o._ls=ls;beams.add(ls)});
function pjBeamUpd(o){if(!o._ls)return;var a=o._ls.geometry.getAttribute("position"),n=pjLines(o),i;for(i=0;i<n.length&&i<a.array.length;i++)a.array[i]=n[i];a.needsUpdate=true}

pjLoadAll();
/* ---------- speakers: each plays its embedded sound from where it stands; Web Audio's panner follows the camera ---------- */
var SPV={ctx:null,on:false,nodes:[]};
function spvWire(n,src){
  var c=SPV.ctx,sp=n.o.speaker||{};n.g=c.createGain();n.pn=c.createPanner();n.an=c.createAnalyser();
  n.pn.panningModel="HRTF";n.pn.distanceModel="inverse";n.pn.rolloffFactor=1;n.pn.maxDistance=10000;n.an.fftSize=2048;
  src.connect(n.g);n.g.connect(n.pn);n.pn.connect(n.an);n.an.connect(c.destination);
  n.g.gain.value=clamp(+sp.volume,0,1);n.pn.refDistance=clamp(+sp.refDistance||1.5,0.3,20);
  var p=n.o.position||[0,0,0];if(n.pn.positionX){n.pn.positionX.value=p[0];n.pn.positionY.value=p[1];n.pn.positionZ.value=p[2]}else n.pn.setPosition(p[0],p[1],p[2]);
  n.ready=true;
}
function spvBuild(){
  var AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;SPV.ctx=new AC();
  spks.forEach(function(o){
    var sp=o.speaker||{},a=sp.audio;
    if(typeof sp.videoOf==="string"){SPV.nodes.push({o:o,vid:true,vref:sp.videoOf,ready:false});return}
    if(!a||!a.data)return;var n={o:o,el:new Audio()};SPV.nodes.push(n);
    fetch(a.data).then(function(r){return r.blob()}).then(function(b){
      n.el.loop=true;n.el.preload="auto";n.el.src=URL.createObjectURL(b);spvWire(n,SPV.ctx.createMediaElementSource(n.el));if(SPV.on)n.el.play().catch(function(){});
    }).catch(function(){});
  });
  return true;
}
/* a speaker that plays a projector's video sound joins that video's element once it has loaded */
function spvLink(){
  SPV.nodes.forEach(function(n){
    if(!n.vid||n.ready)return;var m=pjMed.filter(function(q){return q.o.name===n.vref&&q.vid})[0];if(!m)return;
    if(!m.msrc){m.vid.muted=false;m.msrc=SPV.ctx.createMediaElementSource(m.vid)}
    n.el=m.vid;spvWire(n,m.msrc);
  });
}
function spvSync(){
  if(!SPV.on||!SPV.ctx)return;spvLink();var L=SPV.ctx.listener,p=cam.position,f=new T.Vector3(0,0,-1).applyQuaternion(cam.quaternion),u=new T.Vector3(0,1,0).applyQuaternion(cam.quaternion);
  if(L.positionX){L.positionX.value=p.x;L.positionY.value=p.y;L.positionZ.value=p.z;L.forwardX.value=f.x;L.forwardY.value=f.y;L.forwardZ.value=f.z;L.upX.value=u.x;L.upY.value=u.y;L.upZ.value=u.z}
  else{L.setPosition(p.x,p.y,p.z);L.setOrientation(f.x,f.y,f.z,u.x,u.y,u.z)}
}
function spvToggle(){
  if(!SPV.ctx&&!spvBuild())return false;
  SPV.on=!SPV.on;
  if(SPV.on){SPV.ctx.resume();SPV.nodes.forEach(function(n){if(n.ready&&!n.vid)n.el.play().catch(function(){})});spvSync()}
  else{SPV.nodes.forEach(function(n){if(n.el&&!n.vid)n.el.pause()});SPV.ctx.suspend()}
  return SPV.on;
}
function spvLevel(i){var n=SPV.nodes[i||0];if(!n||!n.an)return 0;var b=new Float32Array(n.an.fftSize),s=0,k;n.an.getFloatTimeDomainData(b);for(k=0;k<b.length;k++)s+=b[k]*b[k];return Math.sqrt(s/b.length)}
/* ---------- view: orbit (default) or walk ---------- */
var V={tx:0,ty:1,tz:0,dist:10,yaw:0.6,pitch:0.45,fov:50,walk:false,ex:0,ey:1.65,ez:0,wyaw:0,wpitch:0};
function aspect(){return Math.max(1,cv.clientWidth)/Math.max(1,cv.clientHeight)}
/* the editor's field of view is the smaller side of the picture */
function fovV(){var a=aspect(),f=V.fov*Math.PI/180;return (a>=1?f:2*Math.atan(Math.tan(f/2)/a))*180/Math.PI}
function frame(){
  var b=new T.Box3(),any=false;shapes.forEach(function(m){if(m.visible){m.geometry.computeBoundingBox();var q=m.geometry.boundingBox.clone().applyMatrix4(m.matrix);b.union(q);any=true}});
  if(!any){V.tx=0;V.ty=1;V.tz=0;V.dist=8;return}
  var c=new T.Vector3(),s=new T.Vector3();b.getCenter(c);b.getSize(s);
  V.tx=c.x;V.ty=c.y;V.tz=c.z;V.dist=Math.max(2,Math.max(s.x,s.y,s.z)*1.15/Math.tan(V.fov*Math.PI/360)*0.75);
}
function useCamera(o){
  viewedCam=o;mdlObjs.forEach(function(q){if(q.type==="camera")mdlUpd(q)});
  var R=rFromEuler.apply(null,o.rotationDeg||[0,0,0]),p=o.position||[0,0,0],d=Math.max(0.05,o.focusDistance||1.95);
  V.fov=o.fov||50;V.walk=false;V.dist=d;
  V.tx=p[0]-R[2]*d;V.ty=p[1]-R[5]*d;V.tz=p[2]-R[8]*d;
  /* yaw/pitch from the camera's back direction */
  var bx=R[2],by=R[5],bz=R[8];V.pitch=Math.asin(clamp(by,-1,1));V.yaw=Math.atan2(bx,bz);
  need=true;syncUI();
}
var need=true;
function place(){
  cam.aspect=aspect();cam.fov=fovV();cam.updateProjectionMatrix();
  if(cam.userData.fixed){cam.updateMatrixWorld();return}
  if(V.walk){
    cam.position.set(V.ex,V.ey,V.ez);
    var cp=Math.cos(V.wpitch);cam.lookAt(V.ex-Math.sin(V.wyaw)*cp,V.ey+Math.sin(V.wpitch),V.ez-Math.cos(V.wyaw)*cp);
  }else{
    var cp2=Math.cos(V.pitch);
    cam.position.set(V.tx+Math.sin(V.yaw)*cp2*V.dist,V.ty+Math.sin(V.pitch)*V.dist,V.tz+Math.cos(V.yaw)*cp2*V.dist);
    cam.lookAt(V.tx,V.ty,V.tz);
  }
  cam.updateMatrixWorld();
}
function resize(){
  var dpr=Math.min(window.devicePixelRatio||1,2),w=Math.max(2,Math.round(cv.clientWidth*dpr/2)*2),h=Math.max(2,Math.round(cv.clientHeight*dpr/2)*2);
  if(cv.width!==w||cv.height!==h){renderer.setSize(w,h,false)}
  need=true;
}
/* V062: labels on objects (S.objects[].label) and project notes (S.notes) */
var lblEls=[],lblOn=true,lblV=new T.Vector3();
(S.objects||[]).forEach(function(o){if(o.label){var d=document.createElement("div");d.className="pvl";d.textContent=String(o.label);d.style.display="none";document.body.appendChild(d);lblEls.push({o:o,d:d})}});
function labelsPlace(){lblEls.forEach(function(q){if(!lblOn||q.o.visible===false){q.d.style.display="none";return}
  lblV.set(q.o.position[0],q.o.position[1],q.o.position[2]).project(cam);
  if(lblV.z>=1||lblV.z<=-1){q.d.style.display="none";return}
  q.d.style.display="block";q.d.style.left=((lblV.x*0.5+0.5)*innerWidth)+"px";q.d.style.top=((-lblV.y*0.5+0.5)*innerHeight)+"px"})}
function render(){place();spvSync();shadowPass();pjPass();renderer.setRenderTarget(null);renderer.render(scene,cam);labelsPlace();need=false}
/* ---------- input ---------- */
var drag=null,keys={};
cv.addEventListener("pointerdown",function(e){drag={x:e.clientX,y:e.clientY,b:e.button,sh:e.shiftKey||e.button===2};cv.setPointerCapture(e.pointerId)});
cv.addEventListener("pointermove",function(e){
  if(!drag)return;var dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;
  if(V.walk){V.wyaw-=dx*0.004;V.wpitch=clamp(V.wpitch-dy*0.004,-1.4,1.4)}
  else if(drag.sh){
    var k=V.dist*0.0016,rx=Math.cos(V.yaw),rz=-Math.sin(V.yaw);
    V.tx-=rx*dx*k;V.tz-=rz*dx*k;V.ty+=dy*k;
  }else{V.yaw-=dx*0.005;V.pitch=clamp(V.pitch+dy*0.005,-1.45,1.45)}
  need=true;
});
cv.addEventListener("pointerup",function(){drag=null});
cv.addEventListener("contextmenu",function(e){e.preventDefault()});
cv.addEventListener("wheel",function(e){e.preventDefault();if(V.walk)return;V.dist=clamp(V.dist*Math.exp(e.deltaY*0.0012),0.2,400);need=true},{passive:false});
window.addEventListener("keydown",function(e){keys[e.code]=true;if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code)>=0)e.preventDefault()});
window.addEventListener("keyup",function(e){keys[e.code]=false});
window.addEventListener("resize",function(){resize();if(typeof syncUI==="function")syncUI()});
var last=performance.now();
function tick(t){
  var dt=Math.min(0.1,(t-last)/1000);last=t;
  if(V.walk){
    var sp=(keys.ShiftLeft?4:1.6)*dt,fx=-Math.sin(V.wyaw),fz=-Math.cos(V.wyaw),rx=Math.cos(V.wyaw),rz=-Math.sin(V.wyaw),mv=false;
    if(keys.KeyW||keys.ArrowUp){V.ex+=fx*sp;V.ez+=fz*sp;mv=true}
    if(keys.KeyS||keys.ArrowDown){V.ex-=fx*sp;V.ez-=fz*sp;mv=true}
    if(keys.KeyD||keys.ArrowRight){V.ex+=rx*sp;V.ez+=rz*sp;mv=true}
    if(keys.KeyA||keys.ArrowLeft){V.ex-=rx*sp;V.ez-=rz*sp;mv=true}
    if(mv)need=true;
  }
  for(var qi=0;qi<pjMed.length;qi++)if(pjMed[qi].ready&&pjMed[qi].vid&&!pjMed[qi].vid.paused)need=true;
  if(need)render();
  requestAnimationFrame(tick);
}

/* ---------- controls from the scene file (every control starts at the scene as built) ---------- */
function match(o,pat){return pat.slice(-1)==="*"?o.name.indexOf(pat.slice(0,-1))===0:o.name===pat}
function targetsOf(c){var out=[];shapes.forEach(function(m){if((c.targets||[]).some(function(p){return match(m.userData.o,p)}))out.push(m)});return out}
function recolour(m,hex){var c=hexRGB(hex),a=m.geometry.getAttribute("color"),i;for(i=0;i<a.count;i++)a.setXYZ(i,c[0],c[1],c[2]);a.needsUpdate=true}
function applyMat(m,f,p){var R=rFromEuler.apply(null,m.userData.o.rotationDeg||[0,0,0]),a=m.userData.sc,sx=a[0]*f,sy=a[1]*f,sz=a[2]*f;
  m.matrix.set(R[0]*sx,R[1]*sy,R[2]*sz,p[0],R[3]*sx,R[4]*sy,R[5]*sz,p[1],R[6]*sx,R[7]*sy,R[8]*sz,p[2],0,0,0,1);m.material.uniforms.uSC.value.set(p[0],p[1],p[2],1.9*m.userData.scale*f);m.material.uniforms.uNS.value.set(sx,sy,sz)}
/* projector sliders (V063): change a projector's position, zoom, lens shift, brightness or switch it on and off. Moving one keeps its picture on the same target unless the slider says aim:false. */
function pjMatchList(c){return projs.filter(function(o){return (c.targets||[]).some(function(p){return match(o,p)})})}
function mulV(R,v){return [R[0]*v[0]+R[1]*v[1]+R[2]*v[2],R[3]*v[0]+R[4]*v[1]+R[5]*v[2],R[6]*v[0]+R[7]*v[1]+R[8]*v[2]]}
function tr3(R){return [R[0],R[3],R[6],R[1],R[4],R[7],R[2],R[5],R[8]]}
function nrm(v){var l=Math.hypot(v[0],v[1],v[2])||1;return [v[0]/l,v[1]/l,v[2]/l]}
function pjCentre(o){var B=pjBasisV(o),pr=o.projector||{},t=clamp(+pr.throwRatio||1.6,0.2,6),as=clamp(+pr.aspect||1.7778,0.3,4),sx=+pr.shiftX||0,sy=+pr.shiftY||0,i,v=[];
  for(i=0;i<3;i++)v.push(B.aim[i]+B.up[i]*sy/(t*as)+B.right[i]*sx/t);return nrm(v)}
function rotTo(a,b){var c=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],d=a[0]*b[0]+a[1]*b[1]+a[2]*b[2],l=Math.hypot(c[0],c[1],c[2]);
  if(l<1e-9)return d>0?[1,0,0,0,1,0,0,0,1]:[1,0,0,0,1,0,0,0,1];var k=[c[0]/l,c[1]/l,c[2]/l],sn=l,cs=d,t=1-cs;
  return [t*k[0]*k[0]+cs,t*k[0]*k[1]-sn*k[2],t*k[0]*k[2]+sn*k[1],t*k[0]*k[1]+sn*k[2],t*k[1]*k[1]+cs,t*k[1]*k[2]-sn*k[0],t*k[0]*k[2]-sn*k[1],t*k[1]*k[2]+sn*k[0],t*k[2]*k[2]+cs]}
function pjInit(o){
  if(o._b)return;var pr=o.projector||{};o._b={pos:o.position.slice(),R:pjRot(o).slice(),thr:pr.throwRatio,sx:pr.shiftX,sy:pr.shiftY,lum:pr.lumens};o._off=[0,0,0];o._aim=false;
  var cd=pjCentre(o),P=o.position,best=1e9;
  shapes.forEach(function(m){if(m.userData.o.type==="room"||!m.visible)return;
    var pos=m.geometry.getAttribute("position"),idx=m.geometry.index,E=m.matrix.elements,n=idx?idx.count:pos.count,t,k;
    function V(i){var x=pos.getX(i),y=pos.getY(i),z=pos.getZ(i);return [E[0]*x+E[4]*y+E[8]*z+E[12],E[1]*x+E[5]*y+E[9]*z+E[13],E[2]*x+E[6]*y+E[10]*z+E[14]]}
    for(t=0;t<n;t+=3){var A=V(idx?idx.getX(t):t),B=V(idx?idx.getX(t+1):t+1),C=V(idx?idx.getX(t+2):t+2),e1=[B[0]-A[0],B[1]-A[1],B[2]-A[2]],e2=[C[0]-A[0],C[1]-A[1],C[2]-A[2]],
      h=[cd[1]*e2[2]-cd[2]*e2[1],cd[2]*e2[0]-cd[0]*e2[2],cd[0]*e2[1]-cd[1]*e2[0]],a=e1[0]*h[0]+e1[1]*h[1]+e1[2]*h[2];if(Math.abs(a)<1e-9)continue;
      var f=1/a,sv=[P[0]-A[0],P[1]-A[1],P[2]-A[2]],u=f*(sv[0]*h[0]+sv[1]*h[1]+sv[2]*h[2]);if(u<0||u>1)continue;
      var q=[sv[1]*e1[2]-sv[2]*e1[1],sv[2]*e1[0]-sv[0]*e1[2],sv[0]*e1[1]-sv[1]*e1[0]],w=f*(cd[0]*q[0]+cd[1]*q[1]+cd[2]*q[2]);if(w<0||u+w>1)continue;
      k=f*(e2[0]*q[0]+e2[1]*q[1]+e2[2]*q[2]);if(k>0.01&&k<best)best=k}});
  var d=best<1e8?best:6;o._T=[o.position[0]+cd[0]*d,o.position[1]+cd[1]*d,o.position[2]+cd[2]*d];
}
function pjRefresh(o,aim){
  o.position=[o._b.pos[0]+o._off[0],o._b.pos[1]+o._off[1],o._b.pos[2]+o._off[2]];
  if(aim){var want=nrm([o._T[0]-o.position[0],o._T[1]-o.position[1],o._T[2]-o.position[2]]),R=o._b.R,k;
    for(k=0;k<4;k++){o._R=R;var cd=pjCentre(o),Q=rotTo(cd,want);R=mm(Q,R)}o._R=R}
  pjBeamUpd(o);if(o._mdl)pjMdlUpd(o);need=true}
/* V067: bodies and linked stands for projectors, speakers, lights and cameras (the same core as the editor) */
var standsOn=true,pjMeshes=[],mdlObjs=[],viewedCam=null;
function mdlKind(o){return o.type==="projector"?"projector":o.type==="speaker"?"speaker":(o.type==="camera"&&o.physical===true)?"camera":(o.type==="light"&&o.light!=="sun"&&o.physical===true)?"light":null}
function mdlSet(o){var pr=o.type==="projector"?(o.projector||{}):o;return {m:pr.mount||"auto",v:pr.standVisible!==false,pole:+pr.poleLength||1.2,model:o.type==="light"?(pr.model||(o.light==="point"?"bulb":"par")):null}}
function mdlBasis(o){
  if(o.type==="projector")return pjBasisV(o);
  var R=rFromEuler.apply(null,o.rotationDeg||[0,0,0]),a=o.type==="light"?[-R[1],-R[4],-R[7]]:[-R[2],-R[5],-R[8]],l0=Math.hypot(a[0],a[1],a[2])||1;a=[a[0]/l0,a[1]/l0,a[2]/l0];
  var up=Math.abs(a[1])>0.99?[0,0,-1]:[0,1,0],d=up[0]*a[0]+up[1]*a[1]+up[2]*a[2];up=[up[0]-a[0]*d,up[1]-a[1]*d,up[2]-a[2]*d];var l=Math.hypot(up[0],up[1],up[2])||1;up=[up[0]/l,up[1]/l,up[2]/l];
  return {aim:a,up:up,right:[a[1]*up[2]-a[2]*up[1],a[2]*up[0]-a[0]*up[2],a[0]*up[1]-a[1]*up[0]]};
}
function mdlBoxes(){
  var rooms=[],tops=[];
  shapes.forEach(function(m){var q=m.userData.o,sz=q.size||[1,1,1],sc=m.userData.sc,c=q.position||[0,0,0],bx={c:c,h:[sz[0]*sc[0]/2,sz[1]*sc[1]/2,sz[2]*sc[2]/2]};
    if(m.visible===false)return;if(q.type==="room")rooms.push(bx);else if(q.type!=="plane"&&bx.h[1]>=0.04&&!(q.type==="item"&&(q.item==="door"||q.item==="window")))tops.push(bx)});
  return {rooms:rooms,tops:tops};
}
function mdlUpd(o){
  var kind=mdlKind(o);if(!kind)return;var st=mdlSet(o),b=bodyOf(kind,st.model);if(!b)return;
  var P=o.position,bx=mdlBoxes(),det=standDetect(P,b.bot,bx.rooms,bx.tops),mode=standPick(st.m,det);if(mode==="wall"&&!det.wall)mode="none";if(!standsOn)mode="none";
  var B=mdlBasis(o),g=modelGeo({kind:kind,model:st.model,A:B.aim,Rt:B.right,U:B.up,mode:mode,det:det,pole:st.pole,vis:st.v,y:P[1]});
  var geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.BufferAttribute(new Float32Array(g.P),3));geo.setAttribute("normal",new T.BufferAttribute(new Float32Array(g.N),3));geo.setAttribute("color",new T.BufferAttribute(new Float32Array(g.C),4));geo.setIndex(new T.BufferAttribute(new Uint32Array(g.I),1));
  var m=o._mdl;if(!m){m=new T.Mesh(geo,pjMdlMat());m.matrixAutoUpdate=false;m.frustumCulled=false;m.userData={mdl:true};root.add(m);o._mdl=m;pjMeshes.push(m)}else{m.geometry.dispose();m.geometry=geo}
  m.matrix.set(1,0,0,P[0],0,1,0,P[1],0,0,1,P[2],0,0,0,1);m.visible=o.visible!==false&&!(o.type==="camera"&&o===viewedCam);o._mode=mode;
  m.material.uniforms.uSC.value.set(P[0],P[1],P[2],1.9);need=true}
function pjMdlUpd(o){mdlUpd(o)}
function pjMdlMat(){
  var L2=L,p=[0,0,0];
  return new T.RawShaderMaterial({glslVersion:T.GLSL3,vertexShader:VS,fragmentShader:FS,side:T.DoubleSide,
    uniforms:{uAmb:{value:new T.Vector3(amb,amb,amb)},uLN:{value:L2.n},uLP:{value:vec4s(L2.lp)},uLC:{value:vec3s(L2.lc)},uLA:{value:vec4s(L2.la)},uLD:{value:vec4s(L2.ld)},uLS:{value:vec4s(L2.ls)},uSC:{value:new T.Vector4(p[0],p[1],p[2],1.9)},uNS:{value:new T.Vector3(1,1,1)},uSM:shU.uSM,uSB:shU.uSB,uSh0:shU.uSh0,uSh1:shU.uSh1,uPJM:pjU.uPJM,uPJP:pjU.uPJP,uPJZ:pjU.uPJZ,uPJN:pjU.uPJN,uPJT0:pjU.uPJT0,uPJT1:pjU.uPJT1,uPJD0:pjU.uPJD0,uPJD1:pjU.uPJD1}})}
function todApply(){
  var L2=lightsData(S.objects||[]),a=vec4s(L2.lp),c=vec3s(L2.lc);
  root.traverse(function(m){var u=m.material&&m.material.uniforms;if(u&&u.uLN){u.uLN.value=L2.n;var i;for(i=0;i<8;i++){u.uLP.value[i].copy(a[i]);u.uLC.value[i].copy(c[i])}}});need=true}
function roomLight(v){amb=v;root.traverse(function(m){var u=m.material&&m.material.uniforms;if(u&&u.uAmb)u.uAmb.value.set(v,v,v)});need=true}
(S.objects||[]).forEach(function(o){if(mdlKind(o)){mdlObjs.push(o)}});
mdlObjs.forEach(mdlUpd);

/* ---------- controls panel (V064): sections, a slider with a number box beside it, units ---------- */
function dec(step){step=+step||1;return step>=1?0:Math.min(4,Math.ceil(-Math.log10(step)-1e-9))}
function mkRange(host,label,min,max,step,val,unit,onv){
  var row=document.createElement("div");row.className="pvc";var lab=document.createElement("label");lab.textContent=label;row.appendChild(lab);
  var rr=document.createElement("div");rr.className="pvr";
  var r=document.createElement("input");r.type="range";r.min=min;r.max=max;r.step=step;r.value=val;
  var n=document.createElement("input");n.type="number";n.className="pvnum";n.min=min;n.max=max;n.step=step;n.setAttribute("aria-label",label);
  var u=document.createElement("span");u.className="pvu";u.textContent=unit||"";
  function show(v){n.value=(+v).toFixed(dec(step))}
  show(val);
  r.oninput=function(){var v=+r.value;show(v);onv(v)};
  function typed(){var v=parseFloat(n.value);if(!isFinite(v)){show(r.value);return}v=Math.max(+min,Math.min(+max,v));r.value=v;show(r.value);onv(+r.value)}
  n.onchange=typed;n.onkeydown=function(e){if(e.key==="Enter"){typed();n.blur()}e.stopPropagation()};
  n.onfocus=function(){try{n.select()}catch(_){}};
  rr.appendChild(r);rr.appendChild(n);rr.appendChild(u);row.appendChild(rr);host.appendChild(row);return {row:row,set:function(v){r.value=v;show(r.value)}}
}
function mkToggle(host,label,on,onv){
  var row=document.createElement("label");row.className="pvc pvt2";var sp=document.createElement("span");sp.textContent=label;var c=document.createElement("input");c.type="checkbox";c.checked=on;c.oninput=function(){onv(c.checked)};
  row.appendChild(sp);row.appendChild(c);host.appendChild(row)
}
function mkColour(host,label,val,onv){
  var row=document.createElement("label");row.className="pvc pvt2";var sp=document.createElement("span");sp.textContent=label;var c=document.createElement("input");c.type="color";c.value=val;c.oninput=function(){onv(c.value)};
  row.appendChild(sp);row.appendChild(c);host.appendChild(row)
}
function pjControl(c,host,label){
  var ps=pjMatchList(c);if(!ps.length)return false;ps.forEach(pjInit);
  var pr=c.prop,aim=c.aim!==false,P=ps[0].projector||{};
  if(pr==="on"){mkToggle(host,label,!P.off,function(v){ps.forEach(function(o){o.projector=o.projector||{};o.projector.off=!v});need=true});return true}
  var d={x:[-3,3,0.05,0,"m"],y:[-2,2,0.05,0,"m"],z:[-3,3,0.05,0,"m"],throw:[0.5,3,0.01,+P.throwRatio||1.6,":1"],shiftX:[-1,1,0.01,+P.shiftX||0,""],shiftY:[-1,1,0.01,+P.shiftY||0,""],lumens:[0,8000,100,+P.lumens||3000,"lm"]}[pr];if(!d)return false;
  mkRange(host,label,c.min==null?d[0]:c.min,c.max==null?d[1]:c.max,c.step||d[2],d[3],d[4],function(v){ps.forEach(function(o){o.projector=o.projector||{};
    if(pr==="x"||pr==="y"||pr==="z")o._off[{x:0,y:1,z:2}[pr]]=v;
    else if(pr==="throw")o.projector.throwRatio=v;else if(pr==="shiftX")o.projector.shiftX=v;else if(pr==="shiftY")o.projector.shiftY=v;else if(pr==="lumens")o.projector.lumens=v;
    pjRefresh(o,aim&&pr!=="lumens")});need=true});
  return true;
}
function sentence(t){t=String(t||"");return t.charAt(0).toUpperCase()+t.slice(1)}
function section(host,title,open){var d=document.createElement("details");d.className="pvg";if(open)d.open=true;var sm=document.createElement("summary");sm.textContent=title;d.appendChild(sm);host.appendChild(d);return d}
function buildControls(host){
  var groups=[],byKey={};
  function grp(key,title){if(!byKey[key]){byKey[key]={title:title,items:[]};groups.push(byKey[key])}return byKey[key]}
  (S.controls||[]).forEach(function(c){
    if(c.type==="projector"){var t0=(c.targets||[])[0]||"Projectors",nm=(c.targets||[]).length===1?String(t0).split(" - ")[0]:"Projectors";grp("p:"+nm,nm).items.push(c);return}
    grp(c.type==="count"?"counts":"set",c.type==="count"?"Counts":"Room and set").items.push(c)});
  var order=groups.filter(function(g){return g.title&&byKey["p:"+g.title]===g}).concat(groups.filter(function(g){return byKey.set===g}),groups.filter(function(g){return byKey.counts===g})),first=true;
  (function(){var sec=section(host,"Room light and stands",true);
    if(todOn)mkRange(sec,"Time of day",0,24,0.25,todH," h",function(v){todH=v;todApply()});
    mkRange(sec,"Room light (dark to bright)",0,1,0.01,amb,"",function(v){roomLight(v)});
    var wins=shapes.filter(function(m){var q=m.userData.o;return q.type==="item"&&q.item==="window"&&q.blind});
    if(wins.length)mkRange(sec,"Blinds and curtains open",0,1,0.01,wins[0].userData.o.blindOpen==null?1:wins[0].userData.o.blindOpen,"",function(v){wins.forEach(function(m){var q=m.userData.o,g=viewItem((q.blindOpen=v,q)),geo=new T.BufferGeometry();m.geometry.dispose();
      geo.setAttribute("position",new T.BufferAttribute(g.pos,3));geo.setAttribute("normal",new T.BufferAttribute(g.nor,3));geo.setAttribute("color",new T.BufferAttribute(g.col,4));geo.setIndex(new T.BufferAttribute(g.idx,1));m.geometry=geo});need=true});
    if(mdlObjs.length)mkToggle(sec,"Show stands",standsOn,function(v){standsOn=v;mdlObjs.forEach(mdlUpd)})})();
  order.forEach(function(g){
    var sec=section(host,g.title,first),made=0;first=false;
    g.items.forEach(function(c){
      var lab=c.label||c.type;
      if(c.type==="projector"){var pre=g.title+": ";if(lab.indexOf(pre)===0)lab=sentence(lab.slice(pre.length));if(pjControl(c,sec,lab))made++;return}
      var ts=targetsOf(c);if(!ts.length)return;
      if(c.type==="toggle"){mkToggle(sec,lab,ts[0].visible,function(v){ts.forEach(function(m){m.visible=v});need=true});made++}
      else if(c.type==="colour"){mkColour(sec,lab,ts[0].userData.colour||"#888888",function(v){ts.forEach(function(m){recolour(m,v)});need=true});made++}
      else if(c.type==="count"){var on=ts.filter(function(m){return m.visible}).length;
        mkRange(sec,lab,c.min==null?0:c.min,ts.length,1,on,"of "+ts.length,function(n){ts.forEach(function(m,i){m.visible=i<n});need=true});made++}
      else if(c.type==="move"||c.type==="scale"){
        var ax={x:0,y:1,z:2}[c.axis||"x"],mv=c.type==="move";
        mkRange(sec,lab,mv?(c.min==null?-1:c.min):(c.min==null?0.5:c.min),mv?(c.max==null?1:c.max):(c.max==null?2:c.max),c.step||0.05,mv?0:1,mv?"m":"×",function(v){ts.forEach(function(m){var p=m.userData.base.slice(),f=1;if(mv)p[ax]+=v;else f=v;applyMat(m,f,p)});need=true});made++}
    });
    if(!made)sec.remove();
  });
}

/* ---------- small interface ---------- */
var css=document.createElement("style");
css.textContent="html,body{margin:0;height:100%;background:#0a0c0d;color:#e9e7e2;font:14px/1.4 system-ui,sans-serif;overflow:hidden}#c{position:absolute;inset:0;width:100%;height:100%;display:block;touch-action:none}"+
".pvb{position:absolute;left:12px;bottom:12px;right:12px;display:flex;gap:8px;flex-wrap:wrap;pointer-events:none}.pvb button{pointer-events:auto;background:#1c1e21cc;color:#e9e7e2;border:1px solid #2b2e33;border-radius:10px;padding:8px 12px;font:inherit;cursor:pointer}.pvb button[aria-pressed=true]{border-color:#6fbfae;color:#6fbfae}"+
".pvt{position:absolute;left:14px;top:12px;font-weight:600;opacity:.9;pointer-events:none}.pvp{position:absolute;right:12px;top:12px;width:240px;max-width:60vw;background:#1c1e21dd;border:1px solid #2b2e33;border-radius:12px;padding:10px 12px;display:none}"+
".pvl{position:absolute;transform:translate(-50%,-120%);pointer-events:none;color:#fff;background:#000b;padding:2px 7px;border-radius:6px;font:12px system-ui,sans-serif;white-space:nowrap;z-index:2}.pvn{white-space:pre-wrap;font-size:13px;line-height:1.5;max-height:60vh;overflow:auto}"+
".pvc{display:grid;grid-template-columns:1fr auto;gap:4px 8px;align-items:center;margin:6px 0}.pvc label{grid-column:1/3;color:#9a9ea5;font-size:12px}.pvc input[type=range]{width:100%}.pvv{font:12px monospace;color:#9a9ea5}.pvh{position:absolute;right:14px;bottom:60px;color:#6f747b;font-size:12px;pointer-events:none}";
css.textContent+="#pvp{z-index:5;right:12px;top:12px;bottom:12px;width:340px;max-width:calc(100vw - 24px);box-sizing:border-box;overflow-y:auto;background:#15171af2;border:1px solid #2b2e33;border-radius:14px;padding:4px 14px 10px}"+
"#pvp .pvg{border-top:1px solid #2b2e33;padding:2px 0 6px}#pvp .pvg:first-child{border-top:0}#pvp summary{cursor:pointer;font-weight:600;font-size:13px;letter-spacing:.04em;text-transform:uppercase;color:#cfd3d8;padding:10px 0 6px;list-style:none;display:flex;justify-content:space-between;align-items:center}#pvp summary::-webkit-details-marker{display:none}#pvp summary::after{content:'\\25B8';color:#6f747b}#pvp details[open]>summary::after{content:'\\25BE'}"+
"#pvp .pvc{display:block;margin:8px 0}#pvp .pvc>label{display:block;grid-column:auto;color:#aab0b7;font-size:12px;margin-bottom:3px}#pvp label.pvc{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:10px 0;color:#e9e7e2;font-size:13px}#pvp label.pvc input{flex:none}"+
"#pvp .pvr{display:flex;align-items:center;gap:8px}#pvp .pvr input[type=range]{flex:1;min-width:0;width:auto}#pvp .pvnum{width:68px;box-sizing:border-box;background:#0f1113;color:#e9e7e2;border:1px solid #2b2e33;border-radius:8px;padding:5px 6px;font:12px ui-monospace,monospace;text-align:right}#pvp .pvnum:focus{outline:1px solid #6fbfae}#pvp .pvu{min-width:28px;color:#8b9097;font-size:12px}"+
".pvb{z-index:6}.pvn{z-index:5}.pvh{top:12px;bottom:auto;right:auto;left:50%;transform:translateX(-50%);white-space:nowrap;opacity:.7}.pvb button{min-height:36px}.pvopen .pvb{right:364px}"+
"@media(max-width:760px){#pvp{top:auto;left:8px;right:8px;width:auto;bottom:var(--pvbh,76px);max-height:46vh}.pvopen .pvb{right:12px}.pvh{display:none}.pvb button{padding:7px 10px;font-size:13px}}";
document.head.appendChild(css);
var ui=document.createElement("div");
ui.innerHTML='<div class="pvt"></div><div class="pvp" id="pvp"></div><div class="pvb" id="pvb"></div><div class="pvh">Drag to orbit · right-drag or Shift to pan · wheel to zoom</div>';
document.body.appendChild(ui);
ui.querySelector(".pvt").textContent=S.name||"Pre-viz";
var bar=document.getElementById("pvb"),panel=document.getElementById("pvp"),bOrbit,bWalk;
function btn(t,fn){var b=document.createElement("button");b.type="button";b.textContent=t;b.onclick=fn;bar.appendChild(b);return b}
bOrbit=btn("Orbit",function(){viewedCam=null;mdlObjs.forEach(function(q){if(q.type==="camera")mdlUpd(q)});V.walk=false;need=true;syncUI()});
bWalk=btn("Walk",function(){
  if(!V.walk){V.ex=V.tx+Math.sin(V.yaw)*V.dist*Math.cos(V.pitch);V.ez=V.tz+Math.cos(V.yaw)*V.dist*Math.cos(V.pitch);V.ey=1.65;V.wyaw=V.yaw+Math.PI;V.wpitch=0;
    var b=new T.Box3();shapes.forEach(function(m){if(m.userData.o.type==="room"){b.expandByObject(m)}});if(!b.isEmpty()){V.ex=(b.min.x+b.max.x)/2;V.ez=(b.min.z+b.max.z)/2}}
  viewedCam=null;mdlObjs.forEach(function(q){if(q.type==="camera")mdlUpd(q)});V.walk=true;need=true;syncUI()});
cams.forEach(function(o){btn("View: "+o.name,function(){useCamera(o)})});
if(spks.some(function(o){return o.speaker&&(o.speaker.audio||o.speaker.videoOf)}))btn("Sound",function(){var on=spvToggle();this.setAttribute("aria-pressed",String(!!on))});
if(projs.length)btn("Beams",function(){beams.visible=!beams.visible;need=true;this.setAttribute("aria-pressed",String(beams.visible))});
var bCtl=null;
if(lblEls.length)btn("Labels",function(){lblOn=!lblOn;this.setAttribute("aria-pressed",String(lblOn));need=true}).setAttribute("aria-pressed","true");
if(S.notes){var nP=document.createElement("div");nP.className="pvp pvn";nP.style.left="12px";nP.style.right="auto";nP.style.top="44px";nP.style.width="320px";nP.textContent=String(S.notes);document.body.appendChild(nP);
  btn("Notes",function(){nP.style.display=nP.style.display==="block"?"none":"block";this.setAttribute("aria-pressed",String(nP.style.display==="block"))})}
if((S.controls||[]).length||shapes.length){bCtl=btn("Controls",function(){panel.style.display=panel.style.display==="block"?"none":"block";syncUI()});buildControls(panel);if(window.innerWidth>=900)panel.style.display="block"}
function syncUI(){document.body.classList.toggle("pvopen",panel.style.display==="block");document.documentElement.style.setProperty("--pvbh",(bar.offsetHeight+22)+"px");bOrbit.setAttribute("aria-pressed",String(!V.walk));bWalk.setAttribute("aria-pressed",String(V.walk));if(bCtl)bCtl.setAttribute("aria-pressed",String(panel.style.display==="block"))}

frame();if(cams.length)useCamera(cams[0]);
resize();syncUI();render();
window.__pv={projs:projs,pjCentre:pjCentre,spv:SPV,spvLevel:spvLevel,pjMed:pjMed,beams:beams,THREE:T,renderer:renderer,camera:cam,scene:scene,shapes:shapes,view:V,primGeom:primGeom,lightsData:lightsData,render:render,place:place,
  setCamera:function(p,R,fov){ /* put the camera exactly where an editor camera is */
    V.walk=true;V.fov=fov;cam.userData.fixed=true;
    cam.aspect=aspect();cam.fov=fovV();cam.updateProjectionMatrix();
    var m=new T.Matrix4();m.set(R[0],R[1],R[2],p[0],R[3],R[4],R[5],p[1],R[6],R[7],R[8],p[2],0,0,0,1);
    m.decompose(cam.position,cam.quaternion,cam.scale);cam.updateMatrixWorld();spvSync();shadowPass();pjPass();renderer.setRenderTarget(null);renderer.render(scene,cam)},
  ready:true};
window.__ready=true;
requestAnimationFrame(tick);
})();
