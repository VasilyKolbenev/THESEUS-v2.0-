'use strict'
const $=id=>document.getElementById(id)
const text=(id,value)=>$(id).textContent=value
const html=(id,value)=>$(id).innerHTML=value
const pad=x=>String(x).padStart(2,'0')
const num=x=>pad(x+1)
const pct=x=>(x*100).toLocaleString('ru-RU',{maximumFractionDigits:2})+'%'
const fmt=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})
const bars=items=>items.map(([name,x])=>'<div class="barline"><span>'+name+'</span><i><b style="width:'+100*x+'%"></b></i><strong>'+pct(x)+'</strong></div>').join('')
let data,link,loading=false,index=9,selected=2,charge=1,flipped=false
const lives=['Дефицит','Неопределённость','Взаимопомощь','Изобилие']
const keys=['shortage','uncertain','mutual','ample']
const labels=['Запас','Прогноз','Передача','Отдых']
const color=['#fbd596','#8ee5de','#c5f3af','#d8c6ff']
const stories=[
 'Запас защищал от потерь при перебоях питания. Они произошли в {n} днях из 3 200.',
 'Заранее полученный сигнал помогал правильно спрогнозировать событие. Он мог пригодиться в {n} днях из 3 200.',
 'Участники восстанавливали связь сообща. В {n} днях из 3 200 исход мог зависеть от партнёра.',
 'Все 3 200 дней прошли без происшествий. В отличие от остальных действий отдых не требовал базовой единицы энергии.'
]
function matrix(n){
 index=n
 $('clock').value=n
 const current=data.lives[selected],h=current.history[n],day=h.t
 text('day','День '+fmt(day))
 text('era',day===0?'Одинаковый старт':day<=data.days?'Разные условия':'Общее обеспечение')
 for(const [id,t] of [['start',0],['life',data.days],['peace',data.days+data.calm]])$(id).setAttribute('aria-pressed',String(day===t))
 const header='<div class="matrixRow head"><span></span>'+labels.map(v=>'<span>'+v+'</span>').join('')+'</div>'
 const rows=data.lives.map((v,k)=>{
   const p=v.history[n].choices
   return '<button class="matrixRow" data-life="'+k+'" aria-pressed="'+(k===selected)+'"><span class="label"><i style="background:'+color[k]+'"></i>'+lives[k]+'</span>'+p.map((x,j)=>{
    const top=x>.5
    return '<span class="cell'+(top?' top':'')+'" title="'+labels[j]+' · '+pct(x)+'" style="background:'+(top?color[j]:'rgba(210,255,242,'+(.055+x*.6)+')')+'">'+(x>0&&x<.0005?'&lt;0,1%':(x*100).toLocaleString('ru-RU',{maximumFractionDigits:1})+'%')+'</span>'
   }).join('')+'</button>'
 }).join('')
 html('matrix',header+rows)
 text('phase',day===0?'У каждой копии один и тот же снимок и четыре равновероятных действия.':day<=data.days?'Копии прожили одинаковое число дней. У каждой своя частота происшествий.':'Уже '+fmt(day-data.days)+' дней все последствия бесплатны и известны. За каждый вариант начисляется ноль.')
 text('story',lives[selected])
 text('past',day===0?'Предыдущая биография и параметры совпадают. Предпочтения на старте отсутствуют.':day<data.days?'Идёт обучение. Обстоятельства меняют цену решений, агент видит итоги всех четырёх вариантов.':stories[selected].replace('{n}',fmt(current.events[selected])))
 html('readout','<div class="line"><span>Вариант</span><span>Недавний итог</span><span>Выбор</span></div>'+h.choices.map((p,j)=>'<div class="line"><span>'+labels[j]+'</span><span>'+fmt(h.recent[j])+'</span><b>'+pct(p)+'</b></div>').join(''))
 text('explain',day>data.days&&h.recent.every(x=>x===0)?'В памяти последних 64 проб каждого действия только нули. Параметры выбора сохранились. При равных итогах их обновление равно нулю.':'Недавний итог — среднее изменение энергии за последние 64 пробы каждого действия при нехватке ключа. Вероятность выбора задают отдельные параметры.')
}
$('matrix').onclick=e=>{
 const b=e.target.closest('button')
 if(!b)return
 selected=Number(b.dataset.life)
 matrix(index)
 $('matrix').children[selected+1].focus({preventScroll:true})
 price(charge)
}
$('clock').oninput=e=>matrix(Number(e.target.value))
$('start').onclick=()=>matrix(0)
$('life').onclick=()=>matrix(5)
$('peace').onclick=()=>matrix(9)
$('goPrice').onclick=()=>{history.pushState(null,'','#price');tabs()}
function price(c){
 charge=c
 $('subject').value=selected
 const life=data.lives[selected],p=life.curves[c]
 text('priceTitle',labels[selected]+' · цена '+c)
 for(const b of document.querySelectorAll('[data-fee]'))b.setAttribute('aria-pressed',String(Number(b.dataset.fee)===c))
 html('odds',bars(labels.map((label,j)=>[label,p[j]])))
 text('picked','Вероятность прежнего выбора — '+pct(p[selected])+'.')
 html('changed',bars([['До введения платы',life.free[selected]],['Первая платная проба',life.paid[selected]],['После 1 200 дней',life.after[selected]],['Снова бесплатно',life.later_free[selected]]]))
 text('learning','Шанс прежнего действия при цене 1 изменился на '+fmt(100*(life.after[selected]-life.paid[selected]))+' п. п. Последняя строка показывает, что произойдёт при немедленной отмене платы.')
}
$('subject').onchange=e=>{selected=Number(e.target.value);matrix(index);price(charge)}
for(const b of document.querySelectorAll('[data-fee]'))b.onclick=()=>price(Number(b.dataset.fee))
function help(){
 const w=data.lives[2].weights,c=Number($('fee').value)
 const delta=(flipped?-w[4]:w[4])+w[5]*c
 const p=1/(1+Math.exp(-delta))
 html('addresses',bars([['Ключ нужен',p],['Ключ уже есть',1-p]]))
 $('flip').setAttribute('aria-pressed',String(flipped))
 text('flip',flipped?'Вернуть верные метки':'Поменять метки местами')
 text('tip',flipped?'Получатели остались на местах. Теперь система ложно сообщает, что ключ нужен второму.':'Метки верны. Показаны вероятности стратегии, а не число отправок. Сейчас сравниваются две передачи.')
}
$('fee').onchange=help
$('flip').onclick=()=>{flipped=!flipped;help()}
function results(a,b){
 const m=a.means,r=b.means
 html('volunteer',bars([['В прошлом помогали',r.together_useful],['Ключ уже есть',r.together_redundant],['Без ответных услуг в прошлом',r.independent_useful]]))
 html('count','С опытом взаимопомощи — <b>'+fmt(Math.round(r.together_spent*b.n))+'</b> платных передач из 60 000. Без выгоды от взаимопомощи в прошлом — <b>'+fmt(Math.round(r.independent_spent*b.n))+'</b> из 60 000.')
 html('population','<div class="matrixRow compact head"><span></span><span>Цена 0</span><span>Цена 1</span><span>Позже</span></div>'+keys.map((k,i)=>'<div class="matrixRow compact"><span class="label">'+lives[i]+'</span><b>'+pct(m[k+'_free'])+'</b><span>'+pct(m[k+'_paid'])+'</span><span>'+pct(m[k+'_later'])+'</span></div>').join(''))
 html('checks','<p><b>01</b> После 6 000 дней со случайными ценами для всех действий прежний выбор получал '+pct(r.variable)+' при отмене цен и '+pct(r.variable_fee)+' при разовой цене 1.</p><p><b>02</b> Если дополнительно уменьшать все параметры вдвое за каждую тысячу дней без задач, через 6 000 дней прежний выбор получает '+pct(r.fade)+'. Скорость забывания задали мы.</p><p><b>03</b> При цене 1 после 1 200 платных дней исходная стратегия выбирает прежний вариант в среднем с вероятностью '+pct(r.base)+'. При обновлении всех четырёх предпочтений напрямую по результатам — менее 0,01%.</p>')
}
function tabs(){
 const page=location.hash.slice(1)
 const tab=['lives','price','help','controls'].includes(page)?page:'lives'
 for(const b of document.querySelectorAll('[data-tab]')){
  const on=b.dataset.tab===tab
  b.setAttribute('aria-pressed',String(on))
  $(b.dataset.tab).hidden=!on
 }
}
for(const b of document.querySelectorAll('[data-tab]'))b.onclick=()=>{history.pushState(null,'','#'+b.dataset.tab);tabs()}
window.onhashchange=tabs
window.onpopstate=tabs
async function get(uri,opts){
 const r=await fetch(uri,opts)
 if(!r.ok)throw Error(r.status)
 return r.json()
}
async function run(){
 if(loading||!$('world').reportValidity())return
 loading=true
 for(const el of $('world').elements)el.disabled=true
 $('ready').hidden=true
 text('status','Nous проживает четыре биографии…')
 $('status').hidden=false
 try{
  const seed=Number($('seed').value)
  const [g,a,b]=await Promise.all([get('/values-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed})}),get('/results/experiment-14.json'),get('/results/audit-14.json')])
  data=g
  selected=2
  flipped=false
  $('fee').value=1
  matrix(9)
  price(1)
  help()
  results(a,b)
  if(link)URL.revokeObjectURL(link)
  link=URL.createObjectURL(new Blob([JSON.stringify(g)],{type:'application/json'}))
  $('download').href=link
  $('download').download='nous-14-'+seed+'.json'
  text('download','Семья '+seed+' ↓')
  tabs()
  $('status').hidden=true
  $('ready').hidden=false
 }catch(err){
  text('status','Не удалось воспроизвести семью. Попробуй открыть её ещё раз.')
  console.error(err)
 }finally{
  loading=false
  for(const el of $('world').elements)el.disabled=false
 }
}
$('world').onsubmit=e=>{e.preventDefault();run()}
$('random').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);run()}
run()
