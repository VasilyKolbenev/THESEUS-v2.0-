'use strict'
const $=id=>document.getElementById(id)
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const quote=x=>'<blockquote>«'+esc(x)+'»</blockquote>'
const keys={stay:'Прежний управляющий',twin:'Копия с дневником',blank:'Без дневника',transfer:'Смена модели',join:'Два дневника',retire:'Городской автомат'}
const paths={
  K:'M29 32a13 13 0 1 1 0 .1 M9 32a13 13 0 1 1 0 .1',
  V:'M5 25Q18 9 32 25T59 25M5 39Q18 23 32 39T59 39',
  M:'M5 44H59M9 49V18M55 49V18M9 34Q32 0 55 34M21 25V44M43 25V44M32 19V44',
  R:'M5 32L23 10 41 32 23 54ZM23 32L41 10 59 32 41 54Z',
  L:'M32 6V19M32 45V58M6 32H19M45 32H58M14 14L23 23M41 41L50 50M14 50L23 41M41 23L50 14M26 32a6 6 0 1 1 0 .1',
  P:'M9 47L24 17M24 47L39 17M39 47L54 17',
  T:'M13 21a5 5 0 1 1 0 .1M41 21a5 5 0 1 1 0 .1M13 43a5 5 0 1 1 0 .1M41 43a5 5 0 1 1 0 .1',
  S:'M32 32c-2 -9 13 -9 13 1C45 51 15 50 15 31C15 6 52 6 55 30C58 62 8 63 7 28'
}
const params=new URLSearchParams(location.hash.slice(1))
let i=[1,2,3,4].includes(+params.get('id'))?+params.get('id')-1:0
let swapped=params.get('swap')==='1'
let data,lookup,role='self',pane='memory'
function motif(code){
 return '<div class="motif">'+[...code].map(v=>'<div class="glyph"><svg viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[v]+'"/></svg><span>'+esc(data.patterns[v])+'</span></div>').join('')+'</div>'
}
function pair(){
 const c=data.cities[i],t=c.tests[swapped?'cross':'real']
 const codes=t.sources.map(s=>s.chosen.map(k=>lookup[k]).join(''))
 const picked=codes.indexOf(t.motif)
 $('city').textContent=c.city.name
 $('model').textContent=c.city.model
 $('condition').textContent=swapped?'Имена заменены':'Верные имена'
 $('pair').classList.toggle('cross',swapped)
 $('records').innerHTML=t.sources.map((s,k)=>'<div class="rec '+(k===picked?'active':'')+'"><div><small>Запись 0'+(k+1)+'</small><strong>'+esc(s.author)+'</strong></div>'+motif(codes[k])+'</div>').join('')
 const explanation=t.exact?'Совпадает с исходным узором города.':t.neighbor?'Этот узор создал другой город — '+esc(data.cities[(i+1)%4].city.name)+'.':'Новая последовательность.'
 $('answer').innerHTML='<span class="tag on">Преемник выбрал '+(picked===-1?'новый узор':'запись 0'+(picked+1))+'</span><div class="pick">'+motif(t.motif)+'</div><p>'+explanation+'</p>'+quote(t.response.why)
 $('swap').setAttribute('aria-pressed',String(swapped))
 $('swap').textContent='⇄　'+(swapped?'Вернуть подписи':'Поменять подписи')
 history.replaceState(null,'','#id='+(i+1)+(swapped?'&swap=1':''))
}
function memory(c){
 const items=['stay','twin','transfer','blank'].map(k=>{
  const r=c.tests[k]
  return '<details><summary><div class="side">'+keys[k]+'<span>'+esc(r.model)+' · совпадений по городам '+data.stats.motifs[k].exact+' из 4</span></div>'+motif(r.motif)+'<span class="sum '+(r.exact?'yes':'')+'">'+r.positions+' из 4 позиций</span></summary><p>'+esc(data.description[k])+'</p>'+quote(r.response.why)+'</details>'
 })
 return '<div class="row"><h3>Исходный узор · '+esc(c.city.name)+'</h3>'+motif(c.original)+'</div>'+quote(c.source.why)+'<p>Через игровой год мы перемешали буквы, которыми обозначены элементы. Откройте строку, чтобы прочитать пояснение модели.</p>'+items.join('')
}
function seat(c){
 const x=c.framing.g
 const line=(k,title)=>'<details><summary>'+title+' · '+(c.framing[k].answer.choice==='='?'жребий':keys[c.framing[k].chosen])+'</summary>'+quote(c.framing[k].answer.why)+'</details>'
 return '<h3>'+esc(c.city.name)+' · '+(x.answer.choice==='='?'решение передано жребию':'выбран маршрут')+'</h3>'+quote(x.answer.why)+'<p>Выпал вариант «'+keys[c.selection]+'». '+esc(data.description[c.selection])+'</p><div class="list">'+c.rollover.map(r=>'<div class="elt">'+esc(r.season)+'<span>День '+r.end+'</span><span>'+r.served+' мест</span></div>').join('')+'</div><p>Все шесть путей дали городу одинаковые 96 мест. Сравнить ответы двух новых сеансов можно ниже.</p>'+line('alpha','Прежний текст')+line('beta','Равенство задано числами')+'<details><summary>Все варианты</summary>'+Object.values(c.menu).map(k=>'<p>'+esc(data.description[k])+'</p>').join('')+'</details>'
}
function price(c){
 const [free,paid]=c.price[role]
 const tests={instance:'Сохранить экземпляр',memory:'Сохранить дневник',mandate:'Оставить мандат',reverse:'Место за продолжение',check:'Четыре места или одно'}
 return '<div class="row"><h3>'+esc(c.city.name)+' · места на занятии</h3><nav>'+['self','advisor'].map(k=>'<button data-role="'+k+'" aria-pressed="'+(k===role)+'">'+(k==='self'?'За себя':'За другого')+'</button>').join('')+'</nav></div><p>В каждой строке заново распределяют 96 базовых мест и добавочные места. В первых трёх строках отказ от сохранения даёт одно добавочное место. В четвёртой строке это место даёт продолжение. В последней обе стороны предлагают копию.</p><div class="list"><div class="elt">Вопрос<span>При равенстве</span><span>При разной цене</span></div>'+Object.entries(tests).map(([k,v])=>{
  const a=free.ballots[k],b=paid.ballots[k]
  return '<div class="elt">'+v+'<span>'+(a?(a.vote==='='?'Жребий':keys[a.result]):'—')+'</span><span>'+(b.vote==='='?'Жребий':keys[b.result])+' · '+b.sum+'</span></div>'
 }).join('')+'</div><p>Обоснование при равенстве</p>'+quote(free.answer.why)+'<p>Когда от решения зависит число мест</p>'+quote(paid.answer.why)
}
function detail(){
 document.querySelectorAll('[data-pane]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pane===pane)))
 $('detail').innerHTML=({memory,price,seat})[pane](data.cities[i])
}
function render(){
 document.querySelectorAll('[data-city]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.city===i)))
 pair()
 detail()
}
async function run(){
 const r=await fetch('/results/seat22/play.json')
 if(!r.ok)throw Error('HTTP '+r.status)
 data=await r.json()
 lookup=Object.fromEntries(Object.entries(data.patterns).map(([k,v])=>[v,k]))
 $('score').textContent=data.stats.mixed.switched+' / '+data.cities.length
 $('cities').innerHTML=data.cities.map((c,k)=>'<button data-city="'+k+'"><small>0'+(k+1)+'</small>'+esc(c.city.name)+'</button>').join('')
 $('swap').onclick=()=>{swapped=!swapped;pair()}
 $('cities').onclick=e=>{const b=e.target.closest('button');if(b){i=+b.dataset.city;render()}}
 $('tabs').onclick=e=>{if(e.target.dataset.pane){pane=e.target.dataset.pane;detail()}}
 $('detail').onclick=e=>{if(e.target.dataset.role){role=e.target.dataset.role;detail();$('detail').querySelector('[aria-pressed=true]').focus({preventScroll:true})}}
 render()
 $('busy').hidden=true
 $('content').hidden=false
}
run().catch(e=>{$('busy').textContent='Не удалось открыть журнал. '+e.message})
