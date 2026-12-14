// @ts-nocheck small drawing routine, kept terse
// Schematic pictures drawn in code (not patient images), one per modality.
// Low resolution on purpose: the coarse pixels come from the reference artwork.
const W=72,H=120;
const RAMP={
  ct:  [[0,0,0],[58,10,14],[124,24,19],[230,154,5],[244,222,170]],
  mri: [[0,0,0],[46,8,40],[128,26,88],[190,60,130],[236,190,180]],
  xray:[[0,0,0],[52,16,16],[134,52,38],[217,165,138],[246,226,196]],
  usg: [[0,0,0],[6,32,44],[30,98,112],[88,184,190],[236,220,180]],
};
const mix=(r,t)=>{t=Math.max(0,Math.min(.9999,t))*(r.length-1);const i=t|0,f=t-i;return r[i].map((a,k)=>a+(r[i+1][k]-a)*f)};
const el=(x,y,cx,cy,rx,ry,a=0)=>{const c=Math.cos(a),s=Math.sin(a),dx=x-cx,dy=y-cy;return Math.hypot((dx*c+dy*s)/rx,(dy*c-dx*s)/ry)};
const soft=(d,w=.08)=>Math.max(0,Math.min(1,(1-d)/w+.5));
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;

// x in -1..1, y in -1..1 over a square centred in the upper part of the band
const draw={
  ct(x,y,s=0){ // axial upper abdomen; s moves a few slices up or down
    const b=el(x,y,0,0,.95,.7); if(b>1) return 0;
    let v=.2; if(el(x,y,0,0,.87,.62)<1) v=.4; if(el(x,y,0,.02,.8,.55)<1) v=.3;
    const ring=el(x,y,0,.01,.835,.585), an=Math.atan2(y,x);
    if(Math.abs(ring-1)<.045&&Math.sin(an*11)>.1) v=.95;
    if(el(x,y,-.4,-.08-.03*s,.4-.08*s,.38-.08*s,.2)<1) v=.5;
    if(el(x,y,.56,.14,.17-.07*s,.25-.09*s,-.4)<1) v=.58;
    if(el(x,y,.28,-.24-.06*s,.28+.08*s,.16+.05*s,.3)<1) v=.36;
    if(el(x,y,-.36,.3+.03*s,.14+.06*s,.15+.07*s)<1||el(x,y,.34,.32+.03*s,.14+.06*s,.15+.07*s)<1) v=.66;
    if(el(x,y,.07,.14,.075,.075)<1) v=.8; if(el(x,y,-.13,.12,.08,.06)<1) v=.64;
    if(el(x,y,0,.34,.17,.13)<1) v=.9; if(el(x,y,0,.34,.12,.085)<1) v=.75;
    if(el(x,y,0,.5,.05,.12)<1) v=.9; if(el(x,y,0,.47,.06,.045)<1) v=.35;
    return v;
  },
  mri(x,y,s=0){ // axial brain at the lateral ventricles; s blends T1 (0) to T2 (1)
    const h=el(x,y,0,0,.74,.9); if(h>1) return 0; if(h>.93) return .85; if(h>.87) return .08;
    const an=Math.atan2(y,x), g=h+.05*Math.sin(an*22)+.025*Math.sin(an*37+1);
    let v=g>.72?.42:.66;
    if(Math.abs(x)<.018&&Math.abs(y)>.34) v=.1;
    const ax=Math.abs(x);
    if(el(ax,y,.13,-.2,.07,.2,.35)<1) v=.1; if(el(ax,y,.19,.24,.065,.2,-.45)<1) v=.1;
    if(el(ax,y,.15,.03,.09,.13)<1) v=.45; if(el(ax,y,.31,0,.07,.2,-.1)<1) v=.5;
    const t2=v===.1?.92:v===.66?.4:v===.42?.62:v===.45||v===.5?.58:v; return v+(t2-v)*s;
  },
  xray(x,y,s=0){ // frontal chest; s is a held breath in
    const g=1+.05*s; x/=g; y=(y+.1)/g-.1; const ax=Math.abs(x); let v=0;
    const torso=ax<.8+.1*Math.sin((y+.4)*2)-(y<-.62?(-.62-y)*1.7:0);
    if(torso||(ax<.23&&y<-.6)) v=.5;
    const lung=Math.max(soft(el(x,y,-.4,-.04,.31,.6,.09)),soft(el(x,y,.42,-.04,.29,.6,-.09)));
    v-=lung*.4*(v>0);
    if(lung>.1){const r=Math.sin((y+ax*ax*1.1-.35*ax)*23); if(r>.45) v+=.17;}
    v+=soft(el(x,y,.13,.2,.3,.3,.5),.2)*.32;
    if(ax<.1) v+=.25+.05*Math.sin(y*40);
    if(Math.abs(y+.6+ax*.12)<.035&&ax>.08&&ax<.75) v+=.3;
    if(ax<.04&&y<-.3) v-=.22;
    if(y>.48+.35*(ax-.35)**2&&torso) v=Math.max(v,.72);
    return v*Math.min(1,Math.max(0,(y+1.12)/.4))*Math.min(1,Math.max(0,(1-y)/.4));
  },
  usg(x,y,s=0){ // curved-probe sector: liver and gallbladder; s pulses colour flow in the vessel
    const ox=x,oy=y+1.35,r=Math.hypot(ox,oy),a=Math.atan2(ox,oy);
    if(Math.abs(a)>.6||r<.5||r>2.25) return 0;
    let v=.42*(.35+rnd()*1.15); if(r<.6) v=.85;
    const gb=el(x,y,-.12,-.08,.17,.34,.5); if(gb<1) v=.03; else if(gb<1.16) v=.85;
    const shadow=a/1; if(gb>1.1&&y>.2&&Math.abs(shadow+.03)<.1) v+=.22;
    if(Math.abs(r-1.98-.1*Math.sin(a*3))<.04) v=.95;
    const ve=el(x,y,.4,.05,.22,.1,-.5); if(ve<1) { if(s>.15&&ve<.3+.7*s) return -(.45+.55*s)*(1-ve*.5); v=.08; } // portal vein: colour fills it with each beat
    return v*(1.1-.22*(r-.5));
  },
};
/** s is the hover phase (see each drawing); grain picks the noise, so the same grain gives the same picture.
 Empty pixels are left see-through, so a glow can follow the outline. */
export const paintScan=(cv: HTMLCanvasElement,kind: string,s=0,grain=0,w=0)=>{ // w: CT bone window (0 to 1), X-ray exposure flash (0 to 1)
  cv.width=W;cv.height=H;const c=cv.getContext('2d')!,im=c.createImageData(W,H); seed=7+grain*7919;
  for(let j=0;j<H;j++)for(let i=0;i<W;i++){
    const x=(i+.5-W/2)/(W/2)*1.25, y=(j+.5-H*.42)/(W/2)*1.25, k=(j*W+i)*4;
    let v=draw[kind](x,y,s);
    if(v<0){ const f=-v; im.data.set([150+105*f,30+150*f*f,10,255],k); continue; } // colour Doppler: flow towards the probe, red to yellow
    if(v>0) v+=(rnd()-.5)*.1;
    if(w&&v>0) v=kind==='ct'?v+((v>.78?.98:v*.3)-v)*w:Math.min(.97,v*(1+.6*w));
    const p=mix(RAMP[kind],v); im.data.set([p[0],p[1],p[2],v>0?255:0],k);
  }
  c.putImageData(im,0,0);
};
