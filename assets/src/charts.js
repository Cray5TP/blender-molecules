// tiny SVG helpers shared by the figure pages
const NS='http://www.w3.org/2000/svg';
function el(p,t,a,txt){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(txt!==undefined)e.textContent=txt;p.appendChild(e);return e}
const C={text:'#efefef',sec:'#9c9c9c',line:'#2c2c2c',a:'#338ced',b:'#e76624',c:'#00a888',d:'#d28e05'};
function T(p,x,y,s,txt,fill,anchor,w){return el(p,'text',{x,y,fill:fill||C.sec,'font-size':s,'font-family':'JetBrains Mono, monospace','text-anchor':anchor||'start','font-weight':w||400},txt)}
