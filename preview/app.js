const app=document.getElementById('app');
const landing=()=>`<header><span class="brand">ReadRoom</span></header>
<nav class="bands" aria-label="Modalities">${Object.entries(MODALITIES).map(([k,m])=>
 `<a class="band" href="#/${k}" style="--c:${m.color}"><canvas data-scan="${k}" aria-hidden="true"></canvas><span class="name">${m.name}</span><span class="full">${m.full}</span></a>`).join('')}</nav>`;
const modality=(k,r)=>{const m=MODALITIES[k];return `<div style="--c:${m.color};display:contents">
<header><a class="brand" href="#/">ReadRoom</a><nav aria-label="Modalities">${Object.entries(MODALITIES).map(([j,x])=>
 `<a href="#/${j}/${r}" style="--c:${x.color}"${j===k?' aria-current="page"':''}>${x.name}</a>`).join('')}</nav></header>
<div class="split"><nav aria-label="Regions"><ul class="regions">${Object.entries(REGIONS).map(([j,n])=>
 `<li><a href="#/${k}/${j}"${j===r?' aria-current="page"':''}>${n}</a></li>`).join('')}</ul></nav>
<section class="cases"><h1>${m.name} ${REGIONS[r].toLowerCase()}</h1>
<div class="normal"><h2>Normal case</h2><p>Start here. Scroll the study, learn the tools, and name the anatomy at each key slice. This case has not been added yet.</p></div>
<h2>Pathology planned for this region</h2><ul class="path">${PATHOLOGY[k][r].map(p=>`<li>${p}</li>`).join('')}</ul></section></div></div>`};
function render(){
  const [,k,r]=location.hash.split('/');
  app.innerHTML=MODALITIES[k]?modality(k,REGIONS[r]?r:'brain'):landing();
  document.title=MODALITIES[k]?`${MODALITIES[k].name} | ReadRoom`:'ReadRoom';
  app.querySelectorAll('[data-scan]').forEach(c=>paintScan(c,c.dataset.scan));
}
addEventListener('hashchange',()=>{render();scrollTo(0,0)});render();
