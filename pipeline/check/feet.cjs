// Walk, run, sprint and every way of letting go of the keys, stepped by hand: how far the planted foot slides, and which stop is played.
const {open}=require('./play.cjs');(async()=>{const p=await open();await p.evaluate(()=>dbg.hold(true));
const r=await p.evaluate(()=>{const P=dbg.player,out={},K=dbg.keys,b=P.ch.bones,names=Object.keys(b).filter(n=>/foot|toe|ankle/i.test(n));out.bones=names.join(' ');
const W=n=>{const e=b[n].matrixWorld.elements;return [e[12],e[13],e[14]]};
const reset=()=>{K.clear();for(let i=0;i<150;i++)dbg.step(1/60);P.pos.set(0,0,-20);P.act=null;P.battle=0;P.stamina=1;P.tired=false};
const L=names.find(n=>/foot|ankle/i.test(n)&&/l$|_l|left|\.l/i.test(n)),R=names.find(n=>/foot|ankle/i.test(n)&&n!==L&&/r$|_r|right|\.r/i.test(n));out.use=[L,R];
const slide=(n,near=.35)=>{const T=n=>W(n.replace('foot','toe')),hist=[];for(let i=0;i<n;i++){dbg.step(1/60);hist.push([T(L),T(R),W(L),W(R)])}const lo=Math.min(...hist.map(h=>Math.min(h[0][1],h[1][1])));let c=0,s=0,mx=0,fly=0;for(let i=1;i<n;i++){let g=0;for(const k of [0,1]){const a=hist[i-1][k],b=hist[i][k];if(a[1]<lo+near&&b[1]<lo+near){const v=Math.hypot(b[0]-a[0],b[2]-a[2])*60;c++;s+=v;mx=Math.max(mx,v);g=1}}fly+=!g}return {planted:c,slideMean:+(s/Math.max(1,c)).toFixed(1),slideMax:+mx.toFixed(0),air:fly,speed:+P.speed.toFixed(1)};};
const X=()=>{dispatchEvent(new KeyboardEvent('keydown',{code:'KeyX'}));K.delete('KeyX')};reset();X();K.add('KeyW');for(let i=0;i<60;i++)dbg.step(1/60);out.walk=slide(120,.12);X();
reset();K.add('KeyW');for(let i=0;i<60;i++)dbg.step(1/60);out.run=slide(60);
reset();K.add('KeyW');K.add('ShiftLeft');for(let i=0;i<60;i++)dbg.step(1/60);out.sprint=slide(60);
const stop=(gap,first)=>{reset();K.add('KeyW');K.add('ShiftLeft');for(let i=0;i<72;i++)dbg.step(1/60);K.delete(first);for(let i=0;i<gap;i++)dbg.step(1/60);K.clear();let a=null,t=0,x=P.pos.clone();for(let i=0;i<90;i++){dbg.step(1/60);if(P.act)a=P.act.name;if(P.speed>1)t=i}return [a,'dist '+P.pos.distanceTo(x).toFixed(1),'t '+(t/60).toFixed(2)].join(' ')};
out.stop_same=stop(0,'KeyW');out.stop_W_first=stop(3,'KeyW');for(const g of [1,2,4,6,9,14])out['stop_Shift_'+Math.round(g*16.7)+'ms_first']=stop(g,'ShiftLeft');
reset();K.add('KeyW');for(let i=0;i<60;i++)dbg.step(1/60);K.clear();out.run_stop=slide(40);
return out});for(const k in r)console.log(k,JSON.stringify(r[k]));const lady=process.env.WHO==='lady',ok=(n,v)=>lady||console.log(v?'PASS':'FAIL',n);ok('standing foot holds in a walk '+r.walk.slideMax,r.walk.slideMax<2);ok('brakes whichever key goes first',[17,33,67,100,150].every(g=>/^Stop/.test(r['stop_Shift_'+g+'ms_first'])));ok('no brake long after a sprint',!/Stop/.test(r.stop_Shift_234ms_first));console.log('errors',p.errs.length);await p.context().browser().close()})()
