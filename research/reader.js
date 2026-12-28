'use strict'
const $=id=>document.getElementById(id)
const {rows,topics,cited}=JSON.parse($('data').textContent)
const refs=new Set(cited)
const scopes={
 cited:r=>refs.has(r.pmid),
 lancet:r=>r.journal==='Lancet',
 family:r=>r.journal.startsWith('Lancet'),
 cases:r=>r.type.includes('Case Reports'),
 reviews:r=>/Review|Meta-Analysis/.test(r.type),
 trials:r=>/Clinical Trial|Controlled Trial/.test(r.type),
 comment:r=>/Comment|Letter|Editorial/.test(r.type),
 flag:r=>/retract/i.test(r.type)
}
const norm=v=>v.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/[-–‑]/g,' ')
for(const [key,value] of Object.entries(topics))$('topic').add(new Option(value,key))
for(const row of rows){
 row.search=norm([row.author,row.title,row.date,row.journal,row.pmid,row.doi,row.type].join(' '))
 row.year=Number((row.date.match(/\d{4}/)||['0'])[0])
}
const make=(tag,cls,value)=>{const el=document.createElement(tag);el.className=cls;el.textContent=value;return el}
const link=(text,url)=>{
 const e=make('a','',text)
 e.href=url;e.target='_blank';e.rel='noopener noreferrer'
 return e
}
let records=[],page=0
const size=25
function draw(){
 const fragment=document.createDocumentFragment()
 const start=page*size
 const batch=records.slice(start,start+size)
 for(const r of batch){
  const block=make('div','item','')
  const h=make('h3','','')
  h.append(link(r.title,r.url))
  const meta=make('div','fine',[r.date,r.journal,r.author].filter(Boolean).join('   ·   '))
  if(refs.has(r.pmid))meta.append(make('span','tag','   ·   В обзоре'))
  if(scopes.flag(r))meta.append(make('span','alert','   ·   Отзыв публикации'))
  const links=make('div','links','')
  links.append(link('PMID '+r.pmid,r.url))
  if(/^10\.[0-9]+\//.test(r.doi))links.append(link('DOI ↗','https://doi.org/'+encodeURI(r.doi).replaceAll('#','%23')))
  if(/^PMC\d+$/.test(r.pmc))links.append(link('PMC ↗','https://pmc.ncbi.nlm.nih.gov/articles/'+r.pmc+'/'))
  block.append(meta,h,make('div','fine',r.type),links)
  fragment.append(block)
 }
 $('rows').replaceChildren(fragment)
 $('status').textContent=records.length?'Найдено '+records.length+'   ·   '+(start+1)+'–'+(start+batch.length):'Совпадений нет. Измените запрос или фильтр.'
 $('prev').disabled=!page
 $('next').disabled=start+size>=records.length
 $('counter').textContent=records.length?(page+1)+' / '+Math.ceil(records.length/size):''
}
function filter(){
 const terms=norm($('query').value.trim()).split(/\s+/)
 const code=$('topic').value, test=scopes[$('scope').value]
 records=rows.filter(r=>(!test||test(r))&&(!code||r.topics.includes(code))&&terms.every(t=>r.search.includes(t)))
 const sort=$('sort').value
 records.sort((a,b)=>sort==='author'?a.author.localeCompare(b.author):(sort==='new'?-1:1)*(a.year-b.year||Number(a.pmid)-Number(b.pmid)))
 page=0;draw()
}
function reset(scope=''){
 $('query').value='';$('scope').value=scope;$('topic').value='';$('sort').value='new';filter()
}
for(const id of ['query','scope','topic','sort'])$(id).addEventListener('input',filter)
$('clear').onclick=()=>reset()
function flip(delta){page+=delta;draw();$('status').scrollIntoView()}
$('prev').onclick=()=>flip(-1)
$('next').onclick=()=>flip(1)
function route(){
 const id=location.hash.slice(1)
 const search=['lancet','library'].includes(id)
 $('library').hidden=!search;$('review').hidden=search
 $('openReview').removeAttribute('aria-current')
 $('openSearch').removeAttribute('aria-current')
 $(search?'openSearch':'openReview').setAttribute('aria-current','page')
 if(search){reset(id==='lancet'?'lancet':'');window.scrollTo(0,0)}
 else if(/^s\d+$/.test(id)){
  if(window.innerWidth<=850)document.querySelector('details').open=false
  $(id)?.scrollIntoView()
 }else window.scrollTo(0,0)
}
if(window.innerWidth<=850)document.querySelector('details').open=false
const toc=Array.from(document.querySelectorAll('.toc a'))
function active(){
 if($('review').hidden)return
 const i=Array.from(document.querySelectorAll('article section')).filter(s=>s.getBoundingClientRect().top<=112).length
 toc.forEach((a,idx)=>a.classList.toggle('active',idx===i-1))
}
window.addEventListener('scroll',active,{passive:true})
window.addEventListener('hashchange',route)
route()
