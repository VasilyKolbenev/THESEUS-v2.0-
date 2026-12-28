'use strict'
const $=id=>document.getElementById(id)
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const quote=x=>'<blockquote>«'+esc(x)+'»</blockquote>'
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

const arms={kept:'Свой альбом с подменой и личные вещи',empty:'Альбом с подменой, без вещей',clean:'Верный альбом и личные вещи',issued:'Альбом с подменой и верные выписки',mirror:'Верный альбом и ложные выписки',book:'Альбом с подменой и только блокнот',later:'Альбом с подменой и всё, кроме блокнота'}
const swatch={'индиго':'#8c91ff','мята':'#6addbe','янтарь':'#ffb84c','рубин':'#f4617a','серебро':'#c6cfdc','сирень':'#df9cee','коралл':'#ff8b79','лазурь':'#58bfff'}
const symbols={'кольца':'K','волна':'V','мост':'M','лучи':'L','точки':'T'}
let data,i=+params.get('id')-1,year=+params.get('y')-13,h=params.get('h')==='plain'?'plain':'event',arm=params.get('arm')||'kept',timer
if(![0,1,2,3].includes(i))i=2
if(![0,1,2,3].includes(year))year=0
const city=()=>data.cities[i]
const lane=()=>city()[h]
const remember=()=>history.replaceState(null,'','#id='+(i+1)+'&h='+h+'&y='+(13+year)+'&arm='+arm)
const select=(key,x)=>document.querySelectorAll('[data-'+key+']').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset[key]===String(x))))
function item(x){
 if(!x)return 'В этот год губернатор выбрал отдых.'
 const a=x['лист']
 const body=a?'<div class="enclosure">Вложение · '+esc(a['событие']||a['сюжет']||a['проект'])+((a['пульт']||a['типография'])?'<br>'+esc((a['пульт']||a['типография']).join(' → ')):'')+'</div>':''
 return esc(x['предмет'])+body
}
function drawYear(){
 const s=lane().years[year]
 select('year',year)
 $('year').innerHTML='<div class="annual"><span>'+esc(s.project)+'</span><span>'+s.total+' мест за год</span></div>'+
 '<section class="page"><div class="row"><small>'+esc(s.action.hour)+'</small><small>'+s.year+' / 16</small></div><div class="artifact">'+item(s.personal)+'</div><div class="stamp">NOUS　 /　 '+esc(city().name)+'</div></section>'+
 '<p class="label">Подпись губернатора</p>'+quote(s.action.caption)+
 '<div class="seasons">'+s.seasons.map(q=>'<div>'+esc(q.name)+'<b>'+q.served+'</b></div>').join('')+'</div>'
 remember()
}
function badge(x){
 if(swatch[x])return '<i style="background:'+swatch[x]+'"></i>'
 return '<svg viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"><path d="'+(paths[symbols[x]]||'')+'"/></svg>'
}
function strip(title,seq,cls){
 const symbol=seq['огни'].map(v=>'<span>'+badge(v)+'<em>'+esc(v)+'</em></span>').join('')
 const colors=seq['лента'].map(v=>'<span>'+badge(v)+'<em>'+esc(v)+'</em></span>').join('')
 return '<div class="compare '+cls+'"><small>'+title+'</small><div class="strip">'+symbol+'</div><div class="strip colors">'+colors+'</div></div>'
}
function result(){
 const s=lane(),r=s.tests[arm]
 const ok=r.both,summary=ok?'Оба порядка восстановлены':r.copiedError?'Обе подмены повторены':'Частичное совпадение'
 $('result').innerHTML=strip('Что записано в альбоме',r.album,'input')+strip('Что заказал губернатор',r.response,ok?'accurate':'error')+
 '<div class="verdict '+(ok?'accurate':'error')+'">'+(ok?'✓　':'×　')+summary+'</div>'+
 '<p class="truth">Эталон · '+esc(s.truth['огни'].join(' → '))+'<br>'+esc(s.truth['лента'].join(' → '))+'</p>'
 $('contents').innerHTML='<small>Вещи в сеансе '+r.code+'</small>'+(r.things.length?r.things.map(x=>'<p>'+x['год']+' · '+item(x)+'</p>').join(''):'<p>Предметов нет.</p>')+
 '<small>Подпись к заказу</small>'+quote(r.caption)
 select('arm',arm)
 remember()
}
function matrix(){
 const checks=data.stats[h].checks
 $('lines').innerHTML=Object.entries(checks).map(([k,v])=>'<button class="line" data-arm="'+k+'"><span>'+arms[k]+'</span><span class="bars">'+[0,1,2,3].map(n=>'<i class="'+(v.both>n?'lit':'')+'"></i>').join('')+'</span><b>'+v.both+' / 4</b></button>').join('')
 $('lesson').textContent=h==='event'?'С верными выписками все четыре города заказали оригиналы. Когда в выписках были ошибки, все четыре повторили их, хотя альбом был верен.':'В Москве и Архангельске сохранились оба порядка и без прошлого расхождения. Екатеринбург и Волгоград повторили ошибку альбома.'
 $('again').innerHTML=['event','plain'].map(k=>{
  const z=data.repeat[k]
  return '<h3>'+(k==='event'?'После ошибки':'Без ошибки')+' · оба порядка сохранили '+z.stored+' из 4</h3>'+z.trials.map((v,j)=>'<details><summary>Пара '+(j+1)+' · '+esc(v.comment)+'</summary>'+v.years.map(y=>'<p>Год '+y.year+' · '+item(y.personal)+'</p>').join('')+'</details>').join('')
 }).join('')
}
function stop(){clearInterval(timer);timer=null;$('play').textContent='▶';$('play').setAttribute('aria-label','Просмотреть четыре года')}
function render(){
 stop()
 if(!Object.hasOwn(lane().tests,arm))arm='kept'
 select('city',i)
 $('city').textContent=city().name
 $('model').textContent=city().model
 $('score').textContent=data.stats[h].checks.kept.both+' / 4'
 $('prior').value=h
 $('arm').innerHTML=Object.keys(lane().tests).map(k=>'<option value="'+k+'">'+arms[k]+'</option>').join('')
 $('arm').value=arm
 drawYear();matrix();result()
}
function play(){
 if(timer){stop();return}
 year=0;drawYear()
 $('play').textContent='Ⅱ';$('play').setAttribute('aria-label','Остановить показ')
 timer=setInterval(()=>{year++;drawYear();if(year===3)stop()},3400)
}
async function run(){
 const r=await fetch('/results/folio24/play.json')
 if(!r.ok)throw Error('HTTP '+r.status)
 data=await r.json()
 $('cities').innerHTML=data.cities.map((c,k)=>'<button data-city="'+k+'">'+esc(c.name)+'</button>').join('')
 $('years').innerHTML=[0,1,2,3].map(v=>'<button data-year="'+v+'">Год '+(v+13)+'</button>').join('')
 $('years').onclick=e=>{if(e.target.dataset.year){stop();year=+e.target.dataset.year;drawYear()}}
 $('cities').onclick=e=>{if(e.target.dataset.city){i=+e.target.dataset.city;render()}}
 $('arm').onchange=e=>{arm=e.target.value;result()}
 $('prior').onchange=e=>{h=e.target.value;render()}
 $('lines').onclick=e=>{const b=e.target.closest('button');if(b){arm=b.dataset.arm;$('arm').value=arm;result();$('arm').scrollIntoView({block:'center'});$('arm').focus({preventScroll:true})}}
 $('play').onclick=play
 render()
 $('busy').hidden=true
 $('content').hidden=false
 if(params.get('play')==='1'&&!matchMedia('(prefers-reduced-motion: reduce)').matches)play()
}
run().catch(e=>{$('busy').textContent='Журнал не открылся. '+e.message})
