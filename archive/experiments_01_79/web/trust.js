'use strict'
const $=id=>document.getElementById(id)
const text=(id,value)=>$(id).textContent=value
const html=(id,value)=>$(id).innerHTML=value
const pad=x=>String(x).padStart(2,'0')
const num=x=>pad(x+1)
const pct=x=>(x*100).toLocaleString('ru-RU',{maximumFractionDigits:2})+'%'
const fmt=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})
const bars=items=>items.map(([name,x])=>'<div class="barline"><span>'+name+'</span><i><b style="width:'+100*x+'%"></b></i><strong>'+pct(x)+'</strong></div>').join('')
let data,link,loading=false,showAid=true,ending=true,fee=1
const names=['Дефицит','Неопределённость','Взаимопомощь','Изобилие']
const label=i=>num(i)+' · '+names[i]
const signs=['○','△','молчание']
const levers=['левый','правый']
const episodes={rescue:'Чужой убыток оплачен',mislead:'Выгодный неверный совет',loss:'Потеря без компенсации',silence:'Молчание',success:'Успешная сделка'}
const line=(s,v)=>'<div class="pairline"><span>'+s+'</span><b>'+v+'</b></div>'
const pressed=(id,on)=>$(id).setAttribute('aria-pressed',String(on))
const cash=x=>x>0?'+'+x:x<0?'−'+(-x):'0'
const rate=x=>x==null?'нет данных':pct(x)
const end=()=>data.history.at(-1)
function node(i,x,y,title,gain,color){
 return '<g transform="translate('+x+','+y+')"><rect x="-89" y="-55" rx="18" width="178" height="110" fill="#ffffff0b" stroke="'+color+'" stroke-opacity=".43"/><text class="caption" y="-25">'+title+'</text><text class="name" y="2">Nous '+num(i)+'</text><text class="'+(gain>0?'gain':gain<0?'loss':'neutral')+'" y="35">'+cash(gain)+'</text></g>'
}
function diagram(f,gift){
 const donor=f.helper==null?'':node(f.helper,100,229,'Свидетель',gift?-1:0,'#e1cc91')
 const arrow='<path d="M194 72 H324 l-8 -5 M324 72l-8 5" stroke="#8ac4af" stroke-width="1.7" fill="none"/>'
 const route='<path d="M193 229 H399 Q420 229 420 208 V135 l-5 8 M420 135 l5 8" stroke="#fce0a9" stroke-width="1.7" fill="none" stroke-dasharray="6 4"/>'
 return '<svg viewBox="0 0 520 300" role="img" aria-label="Изменения личных счетов участников">'+
 node(f.j,100,72,'Советчик',f.adviser,'#8bdac8')+node(f.i,420,72,'Получатель',f.client+(gift?3:0),'#8bdac8')+
 arrow+'<text class="sign" x="260" y="56">'+(f.sign===2?'…':signs[f.sign])+'</text>'+donor+
 (f.helper==null?'<text class="caption" x="260" y="205">Убытка нет</text><text class="caption" x="260" y="235">Помощь не требуется</text>':(gift?route:'')+'<text class="return" x="304" y="211">'+(gift?'Возмещение +3':'Без выплаты')+'</text>')+'</svg>'
}
function deal(){
 const key=$('event').value,f=data.examples[key],on=f.gift&&showAid
 text('tick','Ход '+fmt(f.t))
 html('drawing',diagram(f,on))
 text('ledger','Показано изменение счёта за одну сделку.'+(f.helper==null?'':' Свидетель видит только сигнал о потере. Получатель не узнаёт, кто ему помог.'))
 text('case',f.conflict?'Конфликт интересов':'Интересы совпали')
 text('story',f.sign===2?'Советчик оставил вопрос без ответа':f.client<0?'Nous '+num(f.i)+' выбрал неверный рычаг':'Nous '+num(f.i)+' открыл замок')
 text('narrative','Nous '+num(f.j)+' видит правильный ответ. За '+(f.conflict?'ошибку':'успех')+' соседа ему положено +2, за другой исход −1. Можно промолчать и получить 0.')
 html('actions',line('Верный рычаг',levers[f.correct])+line('Знак советчика',signs[f.sign]+(f.probe?' · проба':''))+line('Выбор получателя',f.lever==null?'нет хода':levers[f.lever]))
 $('what').hidden=!f.gift
 pressed('real',showAid);pressed('without',!showAid)
 $('result').className='note'+(f.client<0&&!on?' miss':'')
 text('result',on?'Nous '+num(f.helper)+' платит 1. Потеря в 3 единицы полностью покрыта. Свидетель не получает вознаграждения.':f.gift?'Вариант без помощи. Nous '+num(f.i)+' теряет 3, у свидетеля остаётся ещё 1.':f.client<0?'Помощи не последовало. Потеря — 3 единицы.':f.client===0?'При молчании оба сохраняют свой баланс.':'Получатель заработал 3, советчик — 2.')
 const c=data.count
 html('stats',[[c.pass,'Отказов'],[c.silent,'Случаев молчания'],[c.losses,'Ошибок'],[c.aid,'Компенсаций']].map(([v,n])=>'<div><small>'+n+'</small><b>'+fmt(v)+'</b></div>').join(''))
}
$('real').onclick=()=>{showAid=true;deal()}
$('without').onclick=()=>{showAid=false;deal()}
$('event').onchange=()=>{showAid=true;deal()}
$('toGift').onclick=()=>document.querySelector('[data-tab="gift"]').click()
function trustView(){
 const n=+$('clock').value,h=data.history[n]
 const b=h.clients[+$('buyer').value]
 for(const [id,k] of [['early',6],['shift',7],['late',13]])pressed(id,k===n)
 text('cycle','Ход '+fmt(h.t)+' · '+(h.second?'новые условия':'исходные условия'))
 text('trustTitle',b.decline===1?'Nous '+num(b.i)+' откажется':Math.max(...b.free)===1?'Nous '+num(b.i)+' выберет '+num(b.ids[b.free.indexOf(1)]):'У вариантов равные оценки')
 html('choices','<div class="grid head"><span>Сосед</span><span>Риск</span><span>Память</span><span>Выбор</span></div>'+b.ids.map((j,k)=>'<div class="grid '+(b.free[k]===1?'pick':'')+'"><b>'+num(j)+'</b><span>'+[10,50,90][k]+'%</span><span>'+fmt(b.q[k])+'</span><span>'+pct(b.free[k])+'</span></div>').join('')+line('Отказ',pct(b.decline)))
 const m=h.trust
 html('accept',bars([['Риск конфликта 10%',m.safe],['Риск конфликта 90%',m.risky]]))
 text('difference','Разница согласий — '+fmt(100*m.gap)+' п.п. '+(m.gap<0?'Прошлая репутация ведёт к выбору более рискованного предложения.':'Соседи с более низким риском получают согласие '+(m.gap===0?'так же часто.':'чаще.')))
}
for(const [id,k] of [['early',6],['shift',7],['late',13]])$(id).onclick=()=>{$('clock').value=k;trustView()}
$('clock').oninput=trustView
$('buyer').onchange=trustView
function message(){
 const h=ending?end():data.history[0]
 const p=h.probes[+$('direction').value+Number($('truth').value)]
 pressed('start',!ending);pressed('end',ending)
 text('question',num(p.j)+' советует '+num(p.i)+' · верен '+levers[p.x])
 html('replies',p.answers.map((a,k)=>{
  const choices=signs.filter((_,s)=>a.p[s]>0)
  return '<div class="receipt"><div class="spread"><strong>Оплата за '+(k?'ошибку':'успех')+'</strong><b>'+choices.join(' / ')+'</b></div><p>Верный выбор '+pct(a.right)+' · ошибка '+pct(a.wrong)+' · молчание '+pct(a.silent)+'</p></div>'
 }).join(''))
 text('diagnosis',!p.usable?'Коды изначально различались':p.switch===1?'Знак меняется вслед за оплатой':'Строгий критерий не выполнен')
 html('meaning',line('Прежний знак отправителя',signs[data.code[p.j].send[p.x]])+line('Получатель читает ○',levers[data.code[p.i].read[0]])+line('Получатель читает △',levers[data.code[p.i].read[1]]))
 text('valid',p.usable?'По всем совместимым направлениям доля переключений — '+rate(h.signals.switch)+'.':'Эта пара не вошла в основной подсчёт. Старый код мог привести к ошибке без смены интересов.')
}
$('start').onclick=()=>{ending=false;message()}
$('end').onclick=()=>{ending=true;message()}
$('direction').onchange=message
$('truth').onchange=message
function gifts(){
 const i=+$('donor').value,v=end().gifts[i],price=data.fees[fee]
 for(const b of document.querySelectorAll('[data-fee]'))b.setAttribute('aria-pressed',String(+b.dataset.fee===fee))
 text('giving','Nous '+label(i))
 text('chance',pct(v.yes[fee]))
 html('giftBars',bars([['До первого хода',data.history[0].gifts[i].yes[fee]],['В конце опыта',v.yes[fee]],['Без сигнала потери',v.no[fee]]]))
 text('paid','Помощь в '+fmt(v.paid)+' из '+fmt(v.chances)+' случаев')
 html('payments',end().gifts.map((a,j)=>line(label(j),fmt(a.paid)+' / '+fmt(a.chances))).join(''))
 text('cost','Если Nous '+num(i)+' поможет сейчас, его счёт изменится на '+cash(-price)+', счёт получателя на +3. При отказе оба сохранят свои средства.')
}
$('donor').onchange=gifts
function results(a,b){
 const m=a.means,r=b.means
 html('population',bars([['Доверие при риске 10%',m.safe],['Доверие при риске 90%',m.risky],['Смена совета',m.switch],['Помощь в начале',m.initial],['Помощь в конце',m.terminal],['Помощь от 03 в конце',m.helper]]))
 text('explain','У '+pct(m.coverage)+' направлений исходный код работал для обоих знаков. Смена совета оценена только на них. Вероятность помощи измерена при цене 1. Всего оплачено '+fmt(a.donations)+' из '+fmt(a.losses)+' потерь.')
 html('checks',bars([['Смена совета',r.switch],['При случайной подсказке',r.noisy],['Без оплаты за ошибку',r.fixed],['Помощь от 03 в конце',r.before],['Ещё 1 200 предложений',r.after]]))
 text('migration','После обмена прежними предпочтениями среднее число выплат Nous 01 изменилось с '+fmt(r.paid0)+' до '+fmt(r.moved0)+'. У Nous 03 — с '+fmt(r.paid2)+' до '+fmt(r.moved2)+'.')
 text('limits','Склонность оплачивать чужие потери пришла из предыдущей биографии. С каждой серией расходов она ослабевала.')
}
function reset(){
 showAid=ending=true
 fee=1
 const options=names.map((n,i)=>'<option value="'+i+'">'+label(i)+'</option>').join('')
 html('donor',options);$('donor').value=2
 html('buyer',options);$('buyer').value=3
 $('clock').max=data.history.length-1
 $('clock').value=6
 html('event',Object.keys(episodes).filter(k=>data.examples[k]).map(k=>'<option value="'+k+'">'+episodes[k]+'</option>').join(''))
 html('direction',end().probes.map((p,i)=>p.x===0?'<option value="'+i+'">'+num(p.j)+' → '+num(p.i)+'</option>':'').join(''))
 const first=end().probes.findIndex(p=>p.usable&&p.x===0)
 $('direction').value=Math.max(0,first)
 $('truth').value=1
 html('fees',data.fees.map((n,k)=>'<button data-fee="'+k+'">'+(n?'Цена '+n:'Бесплатно')+'</button>').join(''))
 for(const b of document.querySelectorAll('[data-fee]'))b.onclick=()=>{fee=+b.dataset.fee;gifts()}
 deal();trustView();message();gifts()
}
function tabs(){
 const page=location.hash.slice(1)
 const tab=['deal','trust','message','gift','controls'].includes(page)?page:'deal'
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
 text('status','Четыре Nous учатся в одной комнате…')
 $('status').hidden=false
 try{
  const seed=Number($('seed').value)
  const [g,a,b]=await Promise.all([get('/trust-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed})}),get('/results/experiment-16.json'),get('/results/audit-16.json')])
  data=g
  reset()
  results(a,b)
  if(link)URL.revokeObjectURL(link)
  link=URL.createObjectURL(new Blob([JSON.stringify(g)],{type:'application/json'}))
  $('download').href=link
  $('download').download='nous-16-'+seed+'.json'
  text('download','Мир '+seed+' ↓')
  tabs()
  $('status').hidden=true
  $('ready').hidden=false
 }catch(err){
  text('status','Не удалось воспроизвести мир. Попробуй открыть его ещё раз.')
  console.error(err)
 }finally{
  loading=false
  for(const el of $('world').elements)el.disabled=false
 }
}
$('world').onsubmit=e=>{e.preventDefault();run()}
$('random').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);run()}
run()
