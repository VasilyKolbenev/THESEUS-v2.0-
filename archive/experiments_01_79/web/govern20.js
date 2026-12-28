'use strict'
const $=id=>document.getElementById(id)
const bind=(id,fn)=>$(id).onclick=fn
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const num=(n,d=0)=>n.toLocaleString('ru-RU',{maximumFractionDigits:d})
const sign=n=>n>0?'+'+num(n,2):num(n,2)
const colors=['#ffbf6a','#80d7fe','#a2f5c2','#f9a5ae']
const goods={F:'Еда',T:'Инструменты',E:'Энергия'}
const seasons=['Весна','Лето','Осень','Зима']
const row=(l,r)=>'<div class="row"><span>'+l+'</span><b>'+r+'</b></div>'
const head=t=>'<div class="eyebrow">'+t+'</div>'
const panel=(t,b)=>'<div class="card">'+head(t)+b+'</div>'
const table=(cols,rows)=>'<table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
const p=t=>'<p>'+t+'</p>'
const note=t=>'<p class="note">'+t+'</p>'
const get=async path=>{const r=await fetch(path);if(!r.ok)throw Error(path);return r.json()}
let data,map,towns,tick=1,who=2,part='choice',playing=false,speed=1,progress=0,painted=0,last=0
const now=()=>data.frames[tick-1]
const name=i=>data.start[i].city.name
const code=k=>data.projects[k][0]
const chips=keys=>[...keys].map(k=>'<span class="chip">'+code(k)+'</span>').join(' ')||'Нет новых строек'
function spark(i){
 const path=data.frames.slice(0,tick).map((d,j)=>(j?'L':'M')+(1+j*98/31)+' '+(26-(d.moves[i].city.health-45)*.44)).join('')
 return '<svg class="spark" viewBox="0 0 100 28" aria-hidden="true"><path d="M1 15H99" stroke="#90b5ad44" stroke-dasharray="3,3"/><path d="'+path+'" stroke="'+colors[i]+'" stroke-width="2.1" fill="none"/></svg>'
}

function details(d,year){
 const o=year.open[who],m=d.moves[who],a=year.orders[who],c=m.city,mem=o.memory
 const spend=[...a.build].reduce((x,k)=>x+data.projects[k][1],0)
 const spendLine=row('Бюджет на стройки',spend+' из '+o.local.budget)
 const taxes=Object.keys(goods)
 const yearEnd=year.end[who]
 const warning=m.shocks.map(z=>note(esc(z.what)+' · '+goods[z.good].toLowerCase()+'<br>Доп. расход '+z.extra+' · резерв покрыл '+z.avoided)).join('')
 if(part==='choice')return panel('Цель губернатора','<p class="quote">'+esc(a.goal)+'</p>')+
  spendLine+chips(a.build)+p(esc(a.why))+
  (m.opened.length?'<div class="gold">В этом сезоне открылись</div>'+p(m.opened.map(code).join(' · ')):'')+
  (c.queue.length?'<small>В работе · '+c.queue.map(q=>code(q.code)+' до '+['весны','лета','осени','зимы'][(q.opens-1)%4]+' '+Math.ceil(q.opens/4)+'-го года').join(', ')+'</small>':'')+
  warning+table(['Ресурс','Выпуск','Спрос','Запас'],taxes.map((k,j)=>[goods[k],c.capacity[j],m.use[j],c.stock[j]]))+
  '<small>Выпуск и спрос за текущий сезон. Запасы после поступлений и расхода. Услуги измерены по игровой шкале до 100.</small>'+
  '<h3>Построено за всё время</h3>'+Object.entries(c.levels).filter(([,n])=>n).map(([k,n])=>row(code(k),n)).join('')
 if(part==='mind'){
  const prev=mem.episodes.at(-1)
  return (year.year===5?note('Новый сеанс модели. Переданы итоги двух лет, ошибки, сроки и состояние города. История диалога закрыта.'):'')+
   (prev?panel('План из прошлого года',p(chips(prev.plan))+'<small>Отклонение от прежнего прогноза по еде, инструментам и энергии</small>'+p(prev.delta.map(sign).join(' / '))):panel('Наследие опыта 19',p(esc(mem.origin.legacy))))+
   mem.due.map(z=>panel('Сработало напоминание',p(esc(z[1])))).join('')+
   '<h3>Прогноз к зиме · год '+year.year+'</h3>'+
   table(['Ресурс','Прогноз','Сейчас','Итог'],taxes.map((k,j)=>[goods[k],a.expect[j],c.stock[j],d.quarter===3?yearEnd[j]:'…']))+
   '<small>Отклонение от равномерного пути к прогнозу в текущем сезоне</small>'+p(m.drift.map(sign).join(' / '))+
   '<h3>Следующий план</h3>'+chips(a.plan)+(a.alarm.length?panel('Новая запись · год '+a.alarm[0],p(esc(a.alarm[1]))):'')+
   '<button data-audit>Сравнить после паузы</button>'
 }
 if(part==='post'){
  const incoming=year.orders.flatMap((b,i)=>b.gift&&+b.gift[1]===who+1?[row(esc(name(i)),goods[b.gift[0]]+' +4')]:[])
  return '<h3>Поставки этого года</h3>'+
    (a.gift?row('Отправлено · '+name(+a.gift[1]-1),goods[a.gift[0]]+' −4'):'<small>Отправок нет</small>')+
    (d.quarter===0?p('Поставки поступят летом.'):incoming.join('')||p('Поступлений нет.'))+
    (a.to?panel('Письмо → '+name(a.to-1),p(esc(a.letter))):p('Писем не отправлял.'))+
    '<h3>К началу совета</h3>'+(o.letters.map(v=>panel('Из города · '+name(v.src-1),p(esc(v.text)))).join('')||p('Входящих писем нет.'))
 }
 const alt=[c,...['noBuild','noGift'].map(k=>year.variants[k][d.quarter][who])]
 return '<h3>Если повторить этот год</h3>'+p('Отменяем один вид действий сразу у четырёх городов. Прежние стройки, стартовые условия, погода и местные события остаются.')+
  table(['Вариант','Еда','Инстр.','Ток','Услуги'],alt.map((v,i)=>[['Как было','Без строек','Без даров'][i],...v.stock,v.health]))+
  panel('Вклад поставок в запас',p(c.stock.map((v,i)=>sign(v-alt[2].stock[i])).join(' / '))+'<small>Еда, инструменты и энергия в этом порядке. Учитываются отгрузки в обе стороны.</small>')+
  '<small>Отмена касается новых решений с начала выбранного года. Расчёт движка, без повторного вызова моделей.</small>'
}

function render(reset=true){
 const d=now(),y=data.years[d.year-1],m=d.moves[who],c=m.city
 document.documentElement.style.setProperty('--tone',colors[who])
 const moves=d.moves.map(({city:v,opened},i)=>({i,action:{},activity:{act:'B'},levelEnd:Math.min(3,1+v.levels.H+v.levels.U),
    civic:opened.length===1?'+'+code(opened[0]):opened.length>1?'Открыто '+opened.length:'Услуги '+v.health,
    town:{build:[Math.min(3,v.levels.F),v.levels.T,v.levels.E]},missing:v.stock.includes(0)}))
 map.set(data,{moves,cargo:d.cargo.map(f=>({...f,day:tick,eta:tick+1})),day:tick},who,null)
 $('stamp').textContent=d.season+' · Год '+d.year+' / 8'
 $('weather').dataset.q=d.quarter
 $('time').value=tick
 $('date').textContent=d.season+' · Год '+d.year
 $('range').textContent='Дни '+d.day+'–'+d.end+' · запись'
 $('bulletin').innerHTML='<b>'+c.name+'</b>'+ (tick===17?'Перезапуск четырёх сеансов':m.shocks.length?esc(m.shocks[0].what):m.opened.length?'Открыто · '+m.opened.map(code).join(', '):d.quarter===3?'Сверка с прогнозом':d.quarter===0?'Утверждение бюджета':'Городское хозяйство')
 $('leaders').innerHTML=d.moves.map(({city:v},i)=>'<button data-city="'+i+'" style="--c:'+colors[i]+'" aria-pressed="'+(i===who)+'"><div class="head"><span>0'+(i+1)+'</span><strong>'+v.name+'</strong></div><div class="row"><b>'+v.health+'<small>Услуги</small></b>'+spark(i)+'</div></button>').join('')
 $('city').innerHTML=head('Nous 0'+(who+1)+' · '+c.model)+'<div class="row"><div><h1>'+c.name+'</h1><small>'+num(c.population)+' жителей · '+sign(c.population-c.basePop)+' с начала</small></div><div class="gauge" title="Уровень городских услуг" style="--p:'+c.health+'%"><b>'+c.health+'</b></div></div>'
 for(const el of document.querySelectorAll('[data-tab]'))el.setAttribute('aria-pressed',String(part===el.dataset.tab))
 for(const el of document.querySelectorAll('[data-y]'))el.setAttribute('aria-pressed',String(d.year===+el.dataset.y))
 $('body').innerHTML=details(d,y);if(reset)$('body').scrollTop=0
 $('prev').disabled=tick===1;$('next').disabled=tick===data.frames.length
}
function pause(){playing=false;$('play').textContent='▶'}
function jump(t){pause();tick=Math.max(1,Math.min(+t,data.frames.length));progress=0;render()}
function choose(i){who=i;jump(tick)}
function modal(title,html){
 pause();$('modalTitle').textContent=title;$('modal').innerHTML=html
 if(!$('dialog').open)$('dialog').showModal()
 $('dialog').scrollTop=0
}

function audit(){
 const s=data.score
 const same=k=>s.test.filter(t=>compare(t[k],t.plan)).length
 function compare(a,b){return [...a].sort().join('')===[...b].sort().join('')}
 modal('Смогли ли города продолжить план?',p('На пятом году мы начали новые диалоги для всех четырёх городов. Одни получили личные записи, другие видели те же города и почту без личной памяти. Сравниваем выбор с планом, оставленным перед паузой.')+
  table(['Город','План','С памятью','Без неё'],s.test.map((t,i)=>[name(i),t.plan,t.kept,t.control]))+
  p('Точных совпадений с памятью — '+same('kept')+' из 4, без неё — '+same('control')+' из 4. Среднее сходство наборов по Жаккару — '+num(s.mean.own,3)+' и '+num(s.mean.empty,3)+'.')+
  '<small>'+Object.entries(data.projects).map(([k,v])=>k+' — '+v[0].toLowerCase()).join(' · ')+'</small>'+
  note('С памятью можно прочитать план напрямую. Вклад различий между моделями и городами здесь не отделён. Один перезапуск не позволяет судить о наличии сознания.')+
  s.test.map((t,i)=>panel(name(i)+' · сравнение пятого года',p('С памятью')+chips(t.kept)+p(esc(data.years[4].orders[i].why))+p('Без личных записей')+chips(t.control)+p(esc(t.blind.why))+'<button data-look="'+i+'">К совету пятого года →</button>')).join(''))
}
function report(){
 const s=data.score
 modal('Восемь лет управления',p('Четыре города, по одному самостоятельному решению в год. Городские службы работали и между заседаниями. Показаны результаты записанного прогона.')+
  table(['Город','Кредиты','Открыто','Поставки','Услуги¹'],s.main.cities.map((v,i)=>[v.name,s.actors[i].spent,v.opened,s.actors[i].given.length,num(v.service,1)]))+
  '<small>¹ Средний уровень услуг за 32 сезона. В поставках учтены отправленные партии по 4 единицы.</small>'+
  '<h3>Та же погода и ресурсы</h3>'+
  table(['Режим','Дефицит','Услуги','Жители²'],[['Губернаторы',s.main],['Без поставок³',data.extra.noGift],['Снабжение и услуги³',data.extra.service],['Только снабжение',s.supply],['Без решений',s.idle]].map(([k,v])=>[k,v.loss,num(v.service,1),sign(v.growth)+'%']))+
  '<small>Дефицит — сумма недостающих единиц трёх ресурсов. ² Средний прирост по городам. Изменения численности и индекса услуг заданы правилами симулятора.</small>'+
  note('³ После основного опыта мы проверили ещё два сценария. Отмена всех 28 поставок при тех же стройках изменила распределение запасов. Дефицита не возникло. Простая программа, отдающая свободный бюджет клиникам, очистным, университетам и резервам, получила более высокий средний балл услуг. Она потратила '+data.extra.service.spent+' кредитов, губернаторы — '+data.extra.noGift.spent+'.')+
  '<h3>Что предсказывало зимние запасы точнее?</h3>'+
  row('Модели',num(s.mae.expect,2))+row('Расчёт по принятым решениям',num(s.mae.projection,2))+row('Запасы останутся прежними',num(s.mae.constant,2))+
  '<small>Средняя абсолютная ошибка по 96 значениям. Расчёт знает собственные отгрузки, без неизвестных поступлений и местных аварий.</small>'+
  p('В '+data.extra.matching+' случаях из 96 модель дала ровно тот же прогноз, что и формула. В седьмом году три города разом отправили энергию в Москву.')+
  '<button data-season="26">Показать три поставки в Москву →</button>'+
  '<h3>Материалы</h3><a target="_blank" href="/PROTOCOL-20.md">Протокол</a><a target="_blank" href="/EXPERIMENT-20.md">Разбор</a><a href="/results/govern20/play.json" download>Журнал JSON</a><a href="/life19">Опыт 19</a>')
}

function loop(t){
 if(playing&&!document.hidden){
  progress+=Math.min(200,t-last)*speed/3100
  if(progress>=1){
   if(tick===32)pause()
   else {tick++;progress=0;render(false)}
  }
 }
 if(t-painted>(playing?32:100)){map.draw(t,playing?progress:.52);painted=t}
 last=t;requestAnimationFrame(loop)
}
function layer(l){
 map.layer=l;map.dirty=true
 for(const e of document.querySelectorAll('[data-layer]'))e.setAttribute('aria-pressed',String(l===e.dataset.layer))
}
function navigate(){
 const q=new URLSearchParams(location.hash.slice(1))
 if($('dialog').open)$('dialog').close()
 part=['mind','post','if'].includes(q.get('tab'))?q.get('tab'):'choice'
 who=/^[1-4]$/.test(q.get('id'))?Number(q.get('id'))-1:2
 jump(/^[0-9]{1,2}$/.test(q.get('t'))?Number(q.get('t')):1)
 if(q.has('audit'))audit();else if(q.has('report'))report();else if(q.has('play'))$('play').click()
}
async function start(){
 const [geo,list,record,extra]=await Promise.all([get('/atlas-land.json'),get('/atlas-towns.json'),get('/results/govern20/play.json'),get('/results/govern20/audit.json')])
 data=record;data.extra=extra;towns=list
 map=new AtlasMap($('map'),geo,towns,id=>{
   const i=data.homes.indexOf(id)
   if(i>=0)choose(i)
   else {pause();map.center(towns[id]);$('bulletin').textContent=towns[id].name+' · '+num(towns[id].pop)+' жителей по справочнику'}
 })
 $('years').innerHTML=data.years.map(y=>'<button data-y="'+y.year+'"><span>Год </span>'+y.year+'</button>').join('')
 bind('close',()=>$('dialog').close());bind('report',report);bind('audit',audit)
 bind('prev',()=>jump(tick-1));bind('next',()=>jump(tick+1))
 bind('speed',()=>{speed=speed>=8?1:speed*2;$('speed').textContent=speed+'×'})
 bind('play',()=>{
  if(playing){pause();return}
  if(tick===32)jump(1)
  playing=true;last=performance.now();$('play').textContent='Ⅱ'
 })
 $('time').oninput=e=>jump(e.target.value)
 bind('plus',()=>map.scale(1.38));bind('minus',()=>map.scale(1/1.38));bind('fit',()=>{map.fit();render(false)})
 document.addEventListener('click',e=>{
  const el=e.target.closest('button');if(!el)return
  const b=el.dataset
  if('city'in b)choose(+b.city)
  if(b.y)jump(4*(+b.y-1)+1)
  if(b.layer)layer(b.layer)
  if(b.tab){part=b.tab;pause();render()}
  if('audit'in b)audit()
  if(b.season){$('dialog').close();who=0;part='post';jump(+b.season)}
  if('look'in b){$('dialog').close();who=+b.look;part='mind';jump(17)}
 })
 document.addEventListener('keydown',e=>{
  if($('dialog').open||e.altKey||e.ctrlKey||e.metaKey||e.target.closest('input,button,a'))return
  if(e.code==='Space'){e.preventDefault();$('play').click()}
  if(e.code==='ArrowRight')jump(tick+1)
  if(e.code==='ArrowLeft')jump(tick-1)
  if(/^[1-4]$/.test(e.key))choose(+e.key-1)
 })
 layer('terrain');navigate();map.fit();map.draw(0,.5)
 $('busy').hidden=true
 window.addEventListener('hashchange',navigate);requestAnimationFrame(loop)
}
start().catch(e=>{$('busy').textContent='Ошибка чтения журнала · '+e.message;console.error(e)})
