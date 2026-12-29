"""Render a portable, standalone HTML viewer for synthetic patrols."""
import json
from pathlib import Path
from .routes import patrol

CASES = ('clear','boxes','closure','crossing','sealed')
PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Go2 inspection lab | Route explorer</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f8;color:#132f42;font:16px/1.55 system-ui,sans-serif}
main{max-width:1060px;margin:auto;padding:4%}h1{font-size:clamp(27px,4vw,44px);letter-spacing:-.04em;margin:.1em 0}
small{color:#007969;font-weight:750;letter-spacing:.14em}nav,footer{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
button,select{background:white;border:1px solid #bfd3d8;border-radius:9px;color:#143248;padding:9px 14px;font:inherit;cursor:pointer}
button[aria-pressed=true],#play{background:#065d57;color:white}article{background:white;padding:20px;border-radius:18px;margin:22px 0;border:1px solid #d8e3e6}
svg{width:100%;display:block;background:#0d2534;border-radius:12px;margin:15px 0}
input{flex:1;min-width:80px;accent-color:#007969}b{color:#06655b}output{font-variant-numeric:tabular-nums}
#head{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}p{max-width:80ch}
</style>
<main><small>GO2 &nbsp; / &nbsp; OFFLINE SIMULATION</small><h1>Inspection route explorer</h1>
<p>Follow two inspection stops and a return to H. Drag the time control to see where the aisle changes, or compare the candidates for a single leg.</p>
<nav id="tabs"></nav><article><div id="head"><b id="status"></b><span id="stats"></span></div>
<svg viewBox="0 0 800 500" role="img" aria-label="Route over a metric occupancy grid"></svg>
<footer><button id="play">Play</button><input type="range" min="0" value="0" aria-label="Route step"><output></output><select aria-label="Candidate leg"></select></footer>
<p id="note"></p></article><small>0.4 M PER CELL &nbsp; / &nbsp; PLANAR DISK PROXY</small></main>
<script>
const runs=DATA;
const el=s=>document.querySelector(s), svg=el('svg'), slider=el('input'), leg=el('select');
let run, timer;
const X=x=>25*x+12.5,Y=y=>487.5-25*y;
function line(path,c,w,dash=''){return '<polyline fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+dash+'" stroke-linecap="round" stroke-linejoin="round" points="'+path.map(([x,y])=>X(x)+','+Y(y)).join(' ')+'"/>'}
function draw(){
 const t=+slider.value, pos=run.trail[t], k=+leg.value;
 let a='<defs><pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25 0H0V25" stroke="#254255" fill="none"/></pattern></defs><rect width="800" height="500" fill="url(#grid)"/>';
 for(const [x,y] of run.obstacles){
   const cart=run.case==='crossing'&&x===14&&y>=10;
   if(cart&&t<5)continue;
   a+='<rect x="'+(X(x)-12)+'" y="'+(Y(y)-12)+'" width="24" height="24" rx="3" fill="'+(cart||y===10||y===9?'#ffac60':'#527389')+'"/>';
 }
 let text='The green line shows progress. The halo marks the modeled body radius.';
 if(k<0){a+=line(run.trail,'#9db5c4',3,'6 8')+line(run.trail.slice(0,t+1),'#50e5c2',6)}
 else{
   const d=run.decisions[k];
   d.paths.forEach((path,i)=>{if(i!==d.selected)a+=line(path,'#eab16f',4,'6 6')});
   a+=line(d.paths[d.selected],'#50e5c2',5);
   text=d.paths.length+' checked route(s). Green marks the selected path. Planned margin '+(100*d.rows[d.selected][1]).toFixed(1)+' cm.';
 }
 for(const [x,y,s] of [[3,10,'H'],[27,10,'1'],[27,4,'2']]){
   a+='<circle cx="'+X(x)+'" cy="'+Y(y)+'" r="14" fill="#edf8fc"/><text x="'+X(x)+'" y="'+(Y(y)+6)+'" font-size="16" font-weight="700" text-anchor="middle" fill="#102d42">'+s+'</text>';
 }
 a+='<circle cx="'+X(pos[0])+'" cy="'+Y(pos[1])+'" r="30" fill="#54e3c031" stroke="#59edd0" stroke-width="2"/>';
 svg.innerHTML=a;
 el('#note').textContent=run.pending.length?'Station 1 is closed. All stops remain pending.':text;
 el('#stats').textContent='Total distance '+run.meters.toFixed(2)+' m';
 el('#status').textContent=run.pending.length?'Stopped at home':t===run.trail.length-1?'Returned home':'Inspection in progress';
 el('output').textContent=t+' / '+slider.max;
}
function stop(){clearInterval(timer);timer=null;el('#play').textContent='Play'}
function select(key){
 stop();run=runs[key];slider.max=run.trail.length-1;slider.value=slider.max;slider.disabled=el('#play').disabled=!+slider.max;
 leg.innerHTML='<option value="-1">Whole mission</option>'+run.decisions.map((_,i)=>'<option value="'+i+'">Plan '+(i+1)+'</option>').join('');
 document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',String(b.value===key)));draw();
}
for(const k in runs){const b=document.createElement('button');b.value=k;b.textContent=k[0].toUpperCase()+k.slice(1);b.onclick=()=>select(k);el('nav').appendChild(b)}
slider.oninput=()=>{stop();leg.value=-1;draw()};leg.onchange=()=>{stop();if(leg.value>=0)slider.value=run.trail.findIndex(p=>String(p)===String(run.decisions[leg.value].paths[0][0]));draw()};
el('#play').onclick=()=>{if(timer)return stop();leg.value=-1;if(slider.value===slider.max)slider.value=0;el('#play').textContent='Pause';draw();timer=setInterval(()=>{slider.stepUp();draw();if(slider.value===slider.max)stop()},130)};
select('boxes');
</script></html>"""


def render():
    return PAGE.replace('DATA',json.dumps({name:patrol(name) for name in CASES}))


if __name__ == '__main__':
    Path('inspection.html').write_text(render(),encoding='utf-8')
