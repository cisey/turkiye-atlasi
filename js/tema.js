(() => {const key='tema',root=document.documentElement,valid=t=>t==='light'||t==='dark';
let choice=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
try{choice=[localStorage.getItem(key),localStorage.getItem('turkiye-atlasi-tema'),localStorage.getItem('turkiye-atlasi:tema')].find(valid)||choice;localStorage.setItem(key,choice)}catch{}
function paint(){root.dataset.theme=choice;const b=document.getElementById('tema');if(b){b.setAttribute('aria-pressed',String(choice==='dark'));b.title=choice==='dark'?'Açık temaya geç':'Koyu temaya geç';b.setAttribute('aria-label',b.title);b.textContent=choice==='dark'?'☀':'☾'}}
function sync(){try{const v=localStorage.getItem(key);if(valid(v))choice=v}catch{}paint()}
paint();document.addEventListener('DOMContentLoaded',()=>{sync();document.getElementById('tema')?.addEventListener('click',()=>{choice=choice==='dark'?'light':'dark';try{localStorage.setItem(key,choice)}catch{}paint()})});
window.addEventListener('pageshow',sync);window.addEventListener('storage',e=>{if(e.key===key)sync()})})();
