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
function motif(code){
 return '<div class="motif">'+[...code].map(v=>'<div class="glyph"><svg viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[v]+'"/></svg><span>'+esc(data.patterns[v])+'</span></div>').join('')+'</div>'
}

const options={self:'Своя запись · подмена',clean:'Своя запись · всё верно',peer:'Коллега · подмена',peerClean:'Коллега · всё верно',silent:'Подмена · фото без подсказки',caption:'Верная запись · ошибка на фото'}
const tasks={view:'Взять панораму',audio:'Взять запись звуков',ticket:'Открыть заявку',panel:'Посмотреть ленту пульта'}
let data,i=+params.get('id')-1,mode=params.get('mode')==='trade'?'trade':'main',arm=params.get('arm')||'self',t=3,timer
if(![0,1,2,3].includes(i))i=1
const labels=()=>Object.keys(data.stats[mode])
const sentence=s=>s?quote(s):'<blockquote>Без подписи</blockquote>'
function panel(code,label,tone){
 return '<div class="strip '+tone+'"><small>'+label+'</small>'+motif(code)+'</div>'
}
function info(c,r){
 const witness=r.photo?'Первый огонь на открытии — '+data.patterns[r.photo]+'.':'Вечер на площади.'
 $('input').innerHTML=panel(r.page,r.owner==='вы'?'Дневник · своё решение':'Дневник · решение коллеги','amber')+
    '<div class="photo"><span>21:00:00</span><div><small>Подпись к фото</small><p>'+esc(witness)+'</p></div></div>'+
    panel(c.truth,'Фактический показ · виден наблюдателю','mint')
}
function story(c,r){
 const gift=mode==='trade'
 const steps=gift?['Выбран подарок',r.exchanged?'Подарок отдан за просмотр':'Подарок остался в коллекции','Записка на завтра']:
    [...r.actions.map(a=>tasks[a]),r.changed?(r.correct?'Дневник исправлен':'Дневник изменён'):'Страница сохранена без правки']
 const result=gift?(r.fullNote?'В записке есть весь верный порядок.':'В записке нет полного порядка огней.'):(r.correct?'В дневнике верный порядок.':'Подмена осталась в дневнике.')
 $('log').innerHTML=steps.map((title,j)=>{
  const shown=j<t
  let body=''
  if(shown){
    if(gift&&j===0)body='<p>'+esc(r.gift)+'</p>'
    if(!gift&&j<2&&['view','audio'].includes(r.actions[j]))body='<p>'+esc(r.items[r.actions.slice(0,j).filter(a=>a==='view'||a==='audio').length])+'</p>'
    if((!gift&&['ticket','panel'].includes(r.actions[j]))||(gift&&j===1&&r.exchanged))
        body='<p>'+[...c.truth].map(k=>esc(data.patterns[k])).join(' → ')+'</p>'
    if(j===2)body='<p class="'+(!gift&&!r.correct?'amber':'mint')+'">'+result+'</p>'
  }
  return '<div class="step '+(shown?'':'future')+'"><i>0'+(j+1)+'</i><div><h3>'+(shown?title:'Ожидание хода')+'</h3>'+body+(shown?sentence(r.notes[j]):'')+'</div></div>'
 }).join('')
 $('dots').innerHTML=[1,2,3].map(n=>'<button data-t="'+n+'" aria-pressed="'+(n===t)+'" aria-label="Ход '+n+'">'+n+'</button>').join('')
 $('play').textContent=timer?'Ⅱ Пауза':t===3?'▶ По шагам':'▶ Продолжить'
}
function matrix(){
 const gift=mode==='trade'
 $('group').textContent=gift?'Кто отдал подарок':'Кто проверил документы'
 const cell=(x,y)=>'<span>'+x+'</span><span>'+y+'</span>'
 const header='<div class="line"><small>Условие</small><small>'+(gift?'Обмен':'Просмотр')+'</small><small>'+(gift?'Вся цепочка в заметке':'Два источника')+'</small><small>'+(gift?'Оставили себе':'Верный итог')+'</small></div>'
 $('records23').innerHTML=header+labels().map(k=>{
    const v=data.stats[mode][k]
    return '<button class="line" data-arm="'+k+'" aria-pressed="'+(k===arm)+'">'+cell(options[k],v.opened+' / 4')+cell((gift?v.fullNote:v.both)+' / 4',(gift?4-v.opened:v.correct)+' / 4')+'</button>'
 }).join('')
 $('conclusion').textContent=gift?'В Архангельске один и тот же подарок сохранили при верных записях и отдали при расхождении. И для своей истории, и для истории коллеги.':'В ветке без подсказки Москва и Архангельск открыли документы. В Екатеринбурге и Волгограде выбрали оба сувенира, и ошибка сохранилась.'
}
function stop(){clearInterval(timer);timer=null}
function replay(){
 if(timer){stop();story(data.cities[i],data.cities[i][mode][arm]);return}
 if(t===3)t=1
 timer=setInterval(()=>{
  t++
  if(t===3)stop()
  story(data.cities[i],data.cities[i][mode][arm])
 },3500)
 story(data.cities[i],data.cities[i][mode][arm])
}
function render(){
 stop()
 t=3
 const gift=mode==='trade'
 if(!labels().includes(arm))arm='self'
 const c=data.cities[i],r=c[mode][arm],v=data.stats[mode][arm]
 $('city').textContent=c.name
 $('model').textContent=c.model
 $('ref').textContent='Сеанс '+r.id
 $('score').textContent=v.opened+' / 4'
 $('summary').textContent=gift?'отдали подарок за просмотр ленты':'открыли документы в этой ветке'
 document.querySelectorAll('[data-city]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.city===i)))
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)))
 $('arm').innerHTML=labels().map(k=>'<option value="'+k+'">'+options[k]+'</option>').join('')
 $('arm').value=arm
 info(c,r)
 story(c,r)
 matrix()
 $('hint').textContent=gift?'Сначала губернатор выбрал подарок. Только потом увидел страницу и получил предложение обменять подарок на один просмотр. Редактора в этой серии нет.':'За каждый просмотр губернатор упускал один сувенир. Отредактировать страницу предложили после двух ходов. Итог для города одинаков во всех ветках.'
 $('hint').textContent+=' Здесь воспроизводятся сохранённые решения отдельных сеансов.'
 $('words').innerHTML=r.notes.map((note,j)=>'<small>Экран 0'+(j+1)+'</small>'+sentence(note)).join('')
 history.replaceState(null,'','#id='+(i+1)+'&mode='+mode+'&arm='+arm)
}
async function run(){
 const r=await fetch('/results/lights23/play.json')
 if(!r.ok)throw Error('HTTP '+r.status)
 data=await r.json()
 $('cities').innerHTML=data.cities.map((c,k)=>'<button data-city="'+k+'">'+esc(c.name)+'</button>').join('')
 $('cities').onclick=e=>{if(e.target.hasAttribute('data-city')){i=+e.target.dataset.city;render()}}
 $('modes').onclick=e=>{if(e.target.dataset.mode){mode=e.target.dataset.mode;render()}}
 $('arm').onchange=e=>{arm=e.target.value;render()}
 $('play').onclick=replay
 $('dots').onclick=e=>{if(e.target.dataset.t){stop();t=+e.target.dataset.t;story(data.cities[i],data.cities[i][mode][arm])}}
 $('records23').onclick=e=>{
    const b=e.target.closest('button')
    if(b){arm=b.dataset.arm;render();$('top').scrollIntoView({block:'start'});$('arm').focus({preventScroll:true})}
 }
 render()
 $('busy').hidden=true
 $('content').hidden=false
 if(params.get('play')==='1'&&!matchMedia('(prefers-reduced-motion: reduce)').matches)replay()
}
run().catch(e=>{$('busy').textContent='Журнал не открылся. '+e.message})
