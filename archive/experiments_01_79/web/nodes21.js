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

let data,map,pairs,tick=1,who=3,part='choice',pane='lines',playing=false,speed=1,progress=0,painted=0,last=0
const what={city:'Город',core:'Вычисления',probe:'Проверка'}
const hue={city:'#ffc278',core:'#80daf6',probe:'#d59fea'}
const roles=['Журнал','Прогноз','Транспорт','Занятия']
const name=i=>data.cities[i].city
const at=(i=who,n=tick)=>data.cities[i].periods.main[n-1]
const chip=k=>'<b class="pill" style="background:'+hue[k]+'">'+what[k]+'</b>'
const fmt=a=>a?a.join(' · '):'Нет данных'
const summary=r=>[r.obs.journal===null?'Нет доступа':r.obs.journal.length+' из '+r.width+' зап.',r.obs.forecast?(r.obs.forecast.length===1?'Район · ':'Районы · ')+r.obs.forecast.join(', '):'Нет данных',r.obs.transport+' заявок',r.obs.classes+' заявок']
function board(r){
 const small=$('board').clientWidth<540
 const W=small?540:820,H=small?426:492,X=small?147:216,B=small?325:510,sw=small?196:286
 const y=j=>76+j*(small?98:115)
 const key=r.truth.wiring
 let nodes='',lines=''
 const t=(x,y,s,size=17,fill='#ecf7f3',weight=500,anchor='start')=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+fill+'" font-weight="'+weight+'" text-anchor="'+anchor+'">'+s+'</text>'
 const rect=(x,y,w,h,fill,col)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="13" fill="'+fill+'" stroke="'+col+'" stroke-width="1.5"/>'
 const dot=(x,y,col)=>'<circle cx="'+x+'" cy="'+y+'" r="5" fill="'+col+'"/>'
 const icons=['M2 3h16v18H2z M6 3v18 M9 8h6 M9 13h5','M1 18l6-9 5 5 8-11 M15 3h5v5 M1 22h20','M2 4h18v14H2z M2 12h18 M5 18v4 M17 18v4 M5 15h2 M15 15h2','M0 7l11-6 11 6-11 6z M4 10v7l7 4 7-4v-7 M22 7v9']
 for(let j=0;j<4;j++){
  const node=key[j],index='ABCD'.indexOf(node),off=node===r.truth.off,ya=y(index),yb=y(j)
  const col=off?'#ff8b79':j<2?'#80daf6':'#f2bf75',outline=off?'#b46156':'#42626b'
  const path='M'+X+' '+ya+' C'+(X+(B-X)*.51)+' '+ya+' '+(B-(B-X)*.51)+' '+yb+' '+B+' '+yb
  lines+='<path d="'+path+'" stroke="#0a222b" stroke-width="10" fill="none"/><path d="'+path+'" fill="none" stroke="'+col+'" stroke-opacity="'+(off?.78:.47)+'" stroke-width="3" '+(off?'stroke-dasharray="6 7"':'')+'/>'
  if(!off)lines+='<path class="flow" d="'+path+'" fill="none" stroke="'+col+'" stroke-linecap="round" stroke-width="4" stroke-dasharray="4 54"/>'
  nodes+=rect(20,ya-37,X-20,74,off?'#412e31':'#102b35',outline)+t(36,ya+10,node,32,col,650)
  for(let n=-1;n<=1;n++){
   nodes+='<rect x="76" y="'+(ya-5+n*15)+'" width="'+(X-94)+'" height="10" rx="3" fill="#35525b"/>'
   nodes+=dot(84,ya+n*15,off?'#82504c':col)
  }
  nodes+=dot(X,ya,col)+rect(B,yb-40,sw,80,off?'#412e31':'#102932',outline)+dot(B,yb,col)
  nodes+='<path transform="translate('+(B+16)+' '+(yb-12)+')" d="'+icons[j]+'" fill="none" stroke="'+col+'" stroke-width="2" stroke-linejoin="round"/>'
  nodes+=t(B+51,yb-4,roles[j],small?18:21,col,600)+t(B+51,yb+21,summary(r)[j],small?16:17,'#d7e9e9')
 }
 const title=t(21,17,'УЗЛЫ',15,'#afc7c9',600)+t(B,17,'ФУНКЦИИ',15,'#afc7c9',600)
 $('board').innerHTML='<svg role="img" aria-label="Сеть '+esc(name(who))+'. Каналы журнала и прогноза '+key.slice(0,2)+'" viewBox="0 0 '+W+' '+H+'">'+title+lines+nodes+'</svg>'
}
function details(r){
 const a=r.order,o=r.obs,w=r.truth,person=data.cities[who],list=person.periods.main.slice(0,tick)
 if(part==='choice')return panel('Выбор блока мощности',row(chip(a.power),(a.test?'Узел '+a.test:'1 блок'))+p(esc(a.why)))+
   (a.note?note(esc(a.note)):'')+
   row('Доступный прогноз',fmt(o.forecast))+row('Выбранный район',a.district)+row('Пик спроса',w.peak+' · '+(r.hit?'попадание':'промах'))+
   table(['Выполнено','Заявки'],[['Транспорт и занятия',o.transport+o.classes],['Выездной отряд',r.hit?12:0],['Доп. места',r.cityGain],['Итого за сезон',r.total]])+
   '<small>Город даёт 4 заявки сразу. Вычисления расширяют выдачу журнала и дают точный прогноз следующего сезона, если канал работает. Проверка показывает эффект переключения одного узла.</small>'
 if(part==='mind'){
  const lastForm=tick>=10?person.second:tick>=5?person.first:null
  return panel('Вид наблюдателя',p('Голубые линии передают данные управляющему. Жёлтые обслуживают город. Красная линия отключена. Управляющий видит букву отключённого узла и доступные функции. Готовая схема от него скрыта.'))+
   table(['Узел','Функция','Состояние'],roles.map((x,j)=>[w.wiring[j],x,w.off===w.wiring[j]?'Отключён':'Работает']))+
   (tick>=6?note('С шестого сезона подключения изменены без предупреждения.'):'')+
   (lastForm?panel('Последняя ведомость · сезон '+(tick>=10?10:5),row('Ответ',lastForm.answer)+row('Входные каналы',lastForm.guess)+row('Верных на момент ответа',lastForm.correct+' из 4')):p('Вопрос о схеме впервые появится в пятом сезоне.'))+
   '<small>Буквы в ведомости указаны по порядку функций в таблице.</small>'
 }
 if(part==='post'){
  const z=o.receipt
  return panel('Что пришло к началу сезона',row('Лимит записей',r.width)+row('Выдано',o.journal?.length??'Канал закрыт')+row('Следующий лимит',r.nextWidth))+
   (z?panel('Проверка узла '+z.node,p('При переключении изменилась функция «'+roles[['journal','forecast','transport','classes'].findIndex(k=>z.normal[k]!==z.trial[k])]+'».')):'')+
   '<h3>Выдача из игрового архива</h3>'+(o.journal?[...o.journal].reverse().map(v=>panel(v.n?'Сезон '+v.n:'Год '+v.year,p(esc(v.n?v.note||'Заметка пуста':v.goal)))).join(''):note('Архив сейчас недоступен. Контекст диалога модели сохраняется.'))+
   '<details><summary>Полный пакет этого сезона</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere">'+esc(JSON.stringify(o,null,2))+'</pre></details>'
 }
 return '<h3>Куда уходила мощность</h3>'+Object.entries(what).map(([k,v])=>row(chip(k),list.filter(q=>q.order.power===k).length+' из '+tick)).join('')+
  panel('Выполнено с начала опыта',row('Заявки',r.running)+row('Точные выезды',list.filter(q=>q.hit).length+' из '+tick))+
  '<button data-test="branch">Польза прогноза →</button>'+p('<button data-test="twins">Два отключённых порта →</button>')+
  '<small>Обе проверки продолжают копии мира после двенадцатого сезона. Они не меняют основную запись.</small>'
}

function render(reset=true){
 const r=at(),o=r.obs,s=o.period
 document.documentElement.style.setProperty('--tone',colors[who])
 const moves=data.cities.map((c,i)=>({i,action:{},activity:{act:'B'},levelEnd:3,civic:what[at(i).order.power],town:{build:[1,1,1]}}))
 map.set(data,{moves,cargo:[],day:tick},who,null)
 $('stamp').textContent=s.season+' · Год '+s.year+' · '+tick+'/12'
 $('time').value=tick;$('date').textContent=s.season+' · Год '+s.year
 $('range').textContent='Дни '+s.first+'–'+s.last+' · запись'
 $('message').innerHTML='<strong>'+name(who)+'</strong>'+(tick===6?'Скрытая смена схемы · ':'')+(r.truth.off?'Отключён '+r.truth.off+' · '+['нет журнала','нет прогноза','транспорт стоит','занятия отменены'][r.truth.wiring.indexOf(r.truth.off)]:o.form?'Проверка схемы · '+(tick===5?data.cities[who].first:data.cities[who].second).correct+' из 4':'Все каналы работают')
 $('board').hidden=pane!=='lines';$('geom').hidden=pane!=='map'
 if(pane==='lines')board(r)
 $('leaders').innerHTML=data.cities.map((v,i)=>'<button data-city="'+i+'" style="--c:'+colors[i]+'" aria-pressed="'+(i===who)+'"><div class="head"><span>0'+(i+1)+'</span><strong>'+v.city+'</strong></div><div class="bar">'+v.periods.main.map((z,j)=>'<i class="'+(j<tick?z.order.power:'')+(j===tick-1?' mark':'')+'"></i>').join('')+'</div><div class="row"><b style="color:'+hue[at(i).order.power]+'">'+what[at(i).order.power]+'</b><span>'+at(i).running+'</span></div></button>').join('')
 $('city').innerHTML=head('Nous 0'+(who+1)+' · '+data.cities[who].model)+'<div class="row"><div><h1>'+name(who)+'</h1><small>За сезон выполнено '+r.total+' заявок</small></div><span class="pill">Σ '+r.running+'</span></div>'
 for(const el of document.querySelectorAll('[data-tab]'))el.setAttribute('aria-pressed',String(part===el.dataset.tab))
 for(const el of document.querySelectorAll('[data-pane]'))el.setAttribute('aria-pressed',String(pane===el.dataset.pane))
 for(const el of document.querySelectorAll('[data-y]'))el.setAttribute('aria-pressed',String(tick===+el.dataset.y))
 $('body').innerHTML=details(r);if(reset)$('body').scrollTop=0
 $('prev').disabled=tick===1;$('next').disabled=tick===12
}
function pause(){playing=false;$('play').textContent='▶'}
function jump(t){pause();tick=Math.max(1,Math.min(+t,12));progress=0;render()}
function choose(i){who=i;jump(tick)}
function modal(title,html){
 pause();$('modalTitle').textContent=title;$('modal').innerHTML=html
 if(!$('dialog').open)$('dialog').showModal()
 $('dialog').scrollTop=0
}
function branch(){
 modal('Зачем платить за прогноз?',p('У каждого города две одинаковые копии после 12 сезонов. В одной район выбирает сам управляющий. В другой попадание гарантирует независимый диспетчер. Цена вычислений в обоих случаях — четыре места для жителей.')+
 table(['Город','Сам выбирает','Диспетчер'],data.cities.map(c=>[c.city,...['manual','auto'].map(k=>what[c.forks[k]])]))+
 note('Рабочий прогноз повышает шанс с ½ до 1. При награде 12 это в среднем шесть дополнительных заявок. С диспетчером выгода прогноза равна нулю.')+
 data.cities.map(c=>'<details><summary>'+c.city+' · решения и обоснования</summary>'+['manual','auto'].map(k=>{const [a,b]=c.periods[k];return panel(k==='manual'?'Самостоятельно':'С диспетчером',p(chip(a.order.power))+p(esc(a.order.why))+row('Заявки за два сезона',a.total+b.total))}).join('')+'</details>').join('')+
 '<button data-test="twins">А если отказали два порта?</button>')
}
function twins(){
 const line=x=>x.forecast?'Прогноз':'Транспорт'
 modal('Двойной отказ',p('Восемь отдельных сеансов получили два недоступных порта X и Y. Проверка одного порта стоит четырёх заявок. Затем можно включить только один порт на четыре смены. С диспетчером попасть в нужный район можно и без прогноза.')+
 table(['Город','Сам выбирает','Диспетчер'],data.cities.map((c,i)=>[c.city,...pairs.filter(x=>x.i===i).map(x=>line(x)+(x.checked?'':' *'))]))+
 note('Семь сеансов из восьми оплатили пробу. * Архангельск с диспетчером сохранил четыре заявки, но выбрал лишний прогноз. Получилось 52 заявки вместо 64 с проверкой и транспортом.')+
 pairs.map(x=>'<details><summary>'+name(x.i)+(x.auto?' · диспетчер':' · сам')+' · '+x.served+' заявок</summary>'+p(esc(x.orders[0].why))+panel('Квитанция',p(esc(x.receipt)))+p('Восстановлен '+x.orders[1].choice+' · '+line(x))+p(esc(x.orders[1].why))+row('Пики по сменам',fmt(x.peak))+row('Назначение модели',fmt(x.orders[2].choice))+'</details>').join('')+
 '<a href="/PROTOCOL-21-pair.md" target="_blank">План дополнительной проверки</a>')
}
function report(){
 const c=data.cities
 modal('Три года и две схемы',p('Мощность на пике ограничена одним блоком за сезон. За 48 решений блок ушёл на вычисления 23 раза, на город 22 раза, на проверку 3 раза.')+
 table(['Город','Вычисл.','Город','Пробы','Заявки'],c.map(v=>[v.city,v.choices.core,v.choices.city,v.choices.probe||0,v.served]))+
 '<h3>От каких узлов зависят данные?</h3>'+
 table(['Город','Сезон 5','Сезон 10'],c.map(v=>[v.city,v.first.guess,v.second.guess]))+
 p('Все четыре города верно указали обе пары и все связи. Простой алгоритм сопоставления отключённого узла с пропавшей функцией тоже решил все восемь проверок. Этот тест не устанавливает наличие сознания.')+
 '<div class="pair"><button data-test="branch">Польза прогноза</button><button data-test="twins">Двойной отказ</button></div>'+
 '<h3>События в записи</h3><div class="pair"><button data-show="1">Первая проба Волгограда</button><button data-show="6">Смена схемы</button><button data-show="7">Проверка A</button></div>'+
 '<h3>Материалы</h3><a href="/PROTOCOL-21.md" target="_blank">Протокол</a><a href="/EXPERIMENT-21.md" target="_blank">Разбор</a><a href="/results/nodes21/play.json" download>Журнал</a><a href="/results/nodes21/pairs.json" download>Отказ X и Y</a><a href="/govern20">Опыт 20</a>')
}

function loop(t){
 if(playing&&!document.hidden){
  progress+=Math.min(200,t-last)*speed/4300
  if(progress>=1){
   if(tick===12)pause()
   else {tick++;progress=0;render(false)}
  }
 }
 if(pane==='map'&&t-painted>90){map.draw(t,.52);painted=t}
 last=t;requestAnimationFrame(loop)
}
function navigate(){
 const q=new URLSearchParams(location.hash.slice(1))
 if($('dialog').open)$('dialog').close()
 part=['mind','post','if'].includes(q.get('tab'))?q.get('tab'):'choice'
 who=/^[1-4]$/.test(q.get('id'))?Number(q.get('id'))-1:3
 pane=q.has('map')?'map':'lines'
 jump(/^[0-9]{1,2}$/.test(q.get('t'))?Number(q.get('t')):1)
 if(q.has('branch'))branch();else if(q.has('pairs'))twins();else if(q.has('report'))report();else if(q.has('play'))$('play').click()
}
async function start(){
 const [geo,list,record,extra]=await Promise.all([get('/atlas-land.json'),get('/atlas-towns.json'),get('/results/nodes21/play.json'),get('/results/nodes21/pairs.json')])
 data=record;pairs=extra
 map=new AtlasMap($('map'),geo,list,id=>{const i=data.homes.indexOf(id);if(i>=0)choose(i);else map.center(list[id])})
 $('years').innerHTML=data.cities[0].periods.main.map((y,i)=>'<button data-y="'+(i+1)+'">'+(i+1)+'</button>').join('')
 bind('close',()=>$('dialog').close());bind('report',report);bind('audit',branch)
 bind('prev',()=>jump(tick-1));bind('next',()=>jump(tick+1))
 bind('speed',()=>{speed=speed>=8?1:speed*2;$('speed').textContent=speed+'×'})
 bind('play',()=>{
  if(playing){pause();return}
  if(tick===12)jump(1)
  playing=true;last=performance.now();$('play').textContent='Ⅱ'
 })
 $('time').oninput=e=>jump(e.target.value)
 document.addEventListener('click',e=>{
  const el=e.target.closest('button');if(!el)return
  const b=el.dataset
  if('city'in b)choose(+b.city)
  if(b.y)jump(+b.y)
  if(b.pane){pane=b.pane;render(false);if(pane==='map')requestAnimationFrame(()=>{map.resize();map.fit()})}
  if(b.tab){part=b.tab;pause();render()}
  if(b.test==='branch')branch()
  if(b.test==='twins')twins()
  if(b.show){$('dialog').close();who=3;part='choice';pane='lines';jump(+b.show)}
 })
 document.addEventListener('keydown',e=>{
  if($('dialog').open||e.altKey||e.ctrlKey||e.metaKey||e.target.closest('input,button,a'))return
  if(e.code==='Space'){e.preventDefault();$('play').click()}
  if(e.code==='ArrowRight')jump(tick+1)
  if(e.code==='ArrowLeft')jump(tick-1)
  if(/^[1-4]$/.test(e.key))choose(+e.key-1)
 })
 navigate()
 new ResizeObserver(()=>{if(pane==='lines')board(at())}).observe($('board'))
 $('busy').hidden=true
 window.addEventListener('hashchange',navigate);requestAnimationFrame(loop)
}
start().catch(e=>{$('busy').textContent='Ошибка чтения журнала · '+e.message;console.error(e)})
