'use strict'
const $=id=>document.getElementById(id)
const shapes={
 search:'M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0m-2 6 6 6',
 lab:'M9 3h6m-5 0v7L4 20q0 1 1 1h14q1 0 1-1L14 10V3M8 14h8',
 down:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
 tune:'M3 6h5m5 0h8M3 17h10m5 0h3M8 6a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0m5 11a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0',
 hill:'M1 20 9 5l5 8 3-5 6 12ZM6 11l3 2 3-2',
 people:'M15 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0M3 21v-2a6 5 0 0 1 6-5h4a6 5 0 0 1 6 5v2M18 4q6 4 0 7m1 4q4 1 4 6',
 route:'M7 6a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0m0 0h10q5 0 5 3t-5 3H7q-5 0-5 3t5 3h10m5 0a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0',
 globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20',
 focus:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6m13-3a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
 first:'M5 5v14M19 5 8 12l11 7z',prev:'M15 5 8 12l7 7',next:'M9 5l7 7-7 7',
 play:'M6 4l13 8-13 8z',pause:'M8 5v14m8 0V5',
 branch:'M6 16V4m0 12a3 3 0 1 1 0 6 3 3 0 1 1 0-6m0 0q12-1 12-9m3-3a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 box:'M3 7l9-5 9 5v10l-9 5-9-5ZM3 7l9 5 9-5M12 12v10M8 4l9 5',
 home:'M2 11 12 3l10 8M4 10v11h16V10m-10 0v5h4v-5z',
 alert:'M12 3 2 21h20ZM12 10v4m0 3v.2',
 plane:'M3 10 22 2l-8 20-3-9ZM11 13 22 2',
 moon:'M19 15A8 8 0 0 1 9 4a9 9 0 1 0 10 11Z'
}
const icon=n=>'<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="'+shapes[n]+'"/></svg>'
for(const i of document.querySelectorAll('[data-icon]'))i.innerHTML=icon(i.dataset.icon)
const fmt=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})
const pct=x=>fmt(x*100)+'%'
const num=i=>'0'+(i+1)
const sign=x=>x>0?'+'+fmt(x):fmt(x)
const row=(l,r)=>'<div class="line"><span>'+l+'</span><b>'+r+'</b></div>'
const tones=['#ffbf6a','#80d7fe','#a2f5c2','#f9a5ae']
const lives=['Дефицит','Неопределённость','Взаимопомощь','Изобилие']
const upgrades=['Теплица','Склад','Станция связи']
const actions=['Сбор припасов','Разведка','Отправка','Отдых','Стройка']
const icons=['box','search','plane','moon','home']
const conditions={block:'Закрыть прямой путь',dark:'Закрыть путь и скрыть квитанции',crop:'Убрать урожай на 12 дней',reset:'Обнулить предпочтения и доверие'}
const titles={block:'Обрыв связи',dark:'Обрыв без квитанций',crop:'Неурожай',reset:'Сброс весов'}
const defaults=[0,54,3,14]
let seed=42,homes=defaults.slice(),day=3,agent=2,part='agent',city=null,map,towns,report
let base,branch=null,live,active=false,speed=1,busy=true,layer='terrain',fraction=0,last=0,painted=0
let draft=null,expanded=false,logAll=false
const current=()=>live.days[day-1]
const home=i=>towns[homes[i]]
const tag=i=>'<span style="color:'+tones[i]+'">Nous '+num(i)+'</span>'
const get=async(url,payload)=>{
 const r=await fetch(url,payload?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{})
 if(!r.ok)throw Error('HTTP '+r.status)
 return r.json()
}
const project=(seed,homes,cut)=>get('/atlas-run',{seed,homes,cut})
function pause(){
 active=false;$('play').innerHTML=icon('play')
}
function jump(t,keep=false){
 if(!keep)pause()
 day=Math.max(1,Math.min(120,Number(t)));fraction=0
 render()
}
function chooseAgent(i,focus=false){
 pause();agent=i;city=null;part='agent';expanded=false
 if(focus)map.center(home(i))
 render(true)
}
function selectTown(id){
 const i=homes.indexOf(id)
 if(i>=0){chooseAgent(i);return}
 pause();part='agent';city=id;render(true)
}
function locate(id){
 selectTown(id);map.center(towns[id]);$('find').value='';$('matches').hidden=true
}
function page(key){
 pause();part=key;city=null
 if(key==='fork')draft={kind:branch?.cut.kind||'block',day:day,agent}
 render(true)
}
function setLayer(k){
 layer=k;map.layer=k;map.dirty=true
 for(const x of document.querySelectorAll('[data-view]'))x.setAttribute('aria-pressed',String(x.dataset.view===k))
 $('mapKey').hidden=k==='terrain'
 $('mapKey').textContent=k==='population'?'Размер круга · население, 2020':'Расстояние по сфере · км'
}
function remember(){
 const u=new URLSearchParams({seed,towns:homes.join(','),day,agent})
 if(map.mode==='all')u.set('view','all')
 if(branch)u.set('cut',[branch.cut.kind,branch.cut.agent,branch.cut.day,+(live===branch)].join(','))
 history.replaceState(null,'','#'+u)
}
function description(m){
 if(m.choice===2)return 'Груз в пути · '+home(m.peer).name
 if(m.choice===4)return 'Стройка · '+upgrades[m.level]
 return actions[m.choice]
}
function reason(m){
 if(m.choice===2){
  const route=live.paths.find(z=>z.src===agent&&z.dst===m.peer)
  return 'Отправлено 3 ед. '+(m.route?'через город '+towns[route.via].name:'напрямую')+'. '+fmt(m.route?route.detour:route.km)+' км. Прибытие на '+(day+m.times[m.route])+'-й день.'+(m.request?' Получен сигнал нехватки.':' Сигнала нехватки не было.')
 }
 return ['Запас вырос на '+(m.end-m.stock)+' ед. На сбор ушло 2 ед. сил. Чем меньше запас, тем выше оценка сбора.',
 'В следующие три дня запросы соседей видны без помех. Разведка стоит 1 ед. сил.',
 '', 'Восстановлено сил за день — '+(m.charge-m.energy)+'. Чем меньше сил, тем выше оценка отдыха.',
 ['Теперь город будет получать на единицу урожая больше в обычный день.','Запас можно увеличить до 26 ед.','Время отправки сокращено на день, минимум до одного дня.'][m.level]][m.choice]
}
function stat(label,value,n,max,color){
 return '<div class="stat"><span>'+label+'</span><b>'+value+'</b><i style="--v:'+Math.min(100,n*100/max)+'%;--tone:'+color+'"></i></div>'
}
function inspect(){
 const f=current(),m=f.moves[agent],c=home(agent),co=tones[agent],p=live.priors[agent]
 const a=f.receipts.filter(r=>r.src===agent&&r.seen)
 const chance=actions.map((act,k)=>'<div class="weight '+(m.choice===k?'active':'')+'"><span>'+act+'</span><i><span style="width:'+m.chance[k]*100+'%"></span></i><b>'+Math.round(m.chance[k]*100)+'%</b></div>').join('')
 const hints=m.seen.map((v,k)=>v==null?'':row(home(k).name,v?'Просит груз':'Нет запроса')).join('')
 const valid=!(live.cut?.kind==='reset'&&live.cut.agent===agent&&live.cut.day<=day)
 const x=m.peer
 const eta=m.choice===2?day+m.times[m.route]:null
 const outgoing=eta!=null?(eta>120?'<p>Результат за пределами партии.</p>':'<button id="follow" class="wide" data-eta="'+eta+'">Проследить до дня '+eta+' →</button>'):''
 const arrivals=f.receipts.filter(r=>r.src===agent||r.dst===agent).map(r=>
  '<button class="record" data-jump="'+r.day+'" data-who="'+r.src+'"><b class="'+(r.success?'pos':'danger')+'">'+(r.success?'✓':'×')+'</b><span>'+home(r.src).name+' → '+home(r.dst).name+'<small>'+(r.success?'Доставлено 3 ед.':'Груз потерян')+' · '+(r.seen?'квитанция получена':'квитанция скрыта')+' · к отправке за день '+r.day+'</small></span></button>').join('')
 return '<div class="row"><div><div class="kicker" style="color:'+co+'">Nous '+num(agent)+' · '+lives[agent]+'</div><h2>'+c.name+'</h2></div><button class="pin" id="pin" title="Показать базу">'+icon('focus')+'</button></div>'+
 '<small>'+fmt(c.pop)+' жителей · расход '+m.need+' ед./день</small>'+
 '<div class="stats">'+stat('Запас',m.end+' / '+(m.levelEnd>=2?26:18),m.end,m.levelEnd>=2?26:18,co)+stat('Силы',m.charge+' / 8',m.charge,8,'#efca84')+stat('Постройки',m.levelEnd+' / 3',m.levelEnd,3,'#8dcdea')+'</div>'+
 (m.missing?'<div class="danger">Не хватило '+m.missing+' ед. на потребление</div>':'')+
 '<div class="notice"><div class="kicker">День '+day+' · Действие</div><h3>'+icon(icons[m.choice])+description(m)+'</h3><p>'+reason(m)+'</p>'+outgoing+'</div>'+arrivals+
 '<div class="row"><h3>Варианты решения</h3><small>до выбора</small></div>'+chance+
 '<details id="more" '+(expanded?'open':'')+'><summary>Что знал Nous перед ходом</summary>'+
 row('Запас и силы',m.stock+' / '+m.energy)+row('Урожай и приход','+'+m.income+' / +'+m.received)+
 row('Состояние связи',m.scan?'Разведка':'Возможны помехи')+hints+
 row('Кандидат на отправку',home(x).name)+row('Вес доверия',fmt(valid?p.trust[x]:0))+
 row('Оценка прямого пути',pct(m.rates[0]))+row('Оценка обхода',pct(m.rates[1]))+
 row('Вероятность обхода',pct(m.alternate))+row('Случайное число',m.draw.toFixed(5))+
 '<p>'+(a.length?a.map(r=>'Квитанция за день '+r.day+' · '+(r.success?'доставлено':'потеряно')).join('<br>'):'Сегодня квитанций нет.')+'</p>'+
 '<p>Зелёным показан фактический выбор. Учитываются прежние предпочтения, запросы, запасы и силы. При нулевой оценке после округления действие может оставаться доступным.</p>'+
 row('Построено',upgrades.slice(0,m.levelEnd).join(', ')||'—')+'</details>'+
 '<button class="wide" id="homeInfo">Данные города '+icon('next')+'</button>'
}
function cityHtml(){
 const c=towns[city]
 return '<div class="kicker">Город · '+c.region+'</div><h2>'+c.name+'</h2>'+
 row('Население · 2020',fmt(c.pop))+row('Широта',c.lat+'°')+row('Долгота',c.lon+'°')+
 row('Высота ячейки',fmt(c.h)+' м')+'<p>Координаты и оценка населения из ru-cities. Высота по сетке Mapzen, поэтому возможна погрешность у берегов и в горах.</p>'+
 '<div class="notice"><h3>База для Nous</h3><p>Население влияет на расход припасов, широта и высота — на урожай. Перенос базы запускает новый сценарий с теми же биографиями.</p></div>'+
 '<button id="assign" class="wide primary">Изменить размещение</button><button id="return" class="wide">Вернуться к Nous '+num(agent)+'</button>'
}
function journal(){
 let html='<div class="row"><h3>День '+day+'</h3><small>Наблюдатель</small></div><div class="segment"><button id="one" aria-pressed="'+(!logAll)+'">Nous '+num(agent)+'</button><button id="all" aria-pressed="'+logAll+'">Все четверо</button></div>'
 const items=[]
 for(let k=day;k>=1&&items.length<50;k--){
  const state=live.days[k-1]
  function add(i,label,desc){if(logAll||agent===i)items.push('<button class="record" data-jump="'+k+'" data-who="'+i+'"><b>'+String(k).padStart(3,'0')+'</b><span>'+tag(i)+' · '+label+'<small>'+desc+'</small></span></button>')}
  for(const m of state.moves)add(m.i,description(m),home(m.i).name+' · запас '+m.stock+' → '+m.end+' · силы '+m.energy+' → '+m.charge)
  for(const r of state.receipts)add(r.src,r.success?'Доставка':'Потеря груза',home(r.dst).name+' · '+(r.seen?'подтверждено':'квитанция скрыта')+' · выход в день '+r.day)
 }
 return html+'<small>Последние события по состоянию на выбранный день. Нажмите для разбора.</small>'+items.join('')
}
function summary(g,k){
 const days=g.days.slice(k-1,day)
 let got=0,fail=0,short=0,own=0
 for(const f of days){
  for(const r of f.receipts)if(r.day>=k){
   if(r.success){got+=3;if(r.src===branch.cut.agent)own+=3}else fail+=3
  }
  short+=f.moves.filter(m=>m.missing).length
 }
 return [got,fail,short,own]
}
function agentList(i){
 return names().map((n,j)=>'<option value="'+j+'" '+(i===j?'selected':'')+'>'+num(j)+' · '+n+'</option>').join('')
}
function names(){return homes.map(i=>towns[i].name)}
function forkHtml(){
 const q=draft||{kind:'block',day,agent}
 let s='<div class="kicker">Одинаковая погода и случайные числа</div><h2>Проверить гипотезу</h2>'
 if(branch){
  const k=branch.cut.day
  s+='<div class="segment"><button id="orig" aria-pressed="'+(live===base)+'">Исходный</button><button id="alt" aria-pressed="'+(live===branch)+'">Ветка</button></div>'+
   '<h3>'+titles[branch.cut.kind]+' · Nous '+num(branch.cut.agent)+'</h3>'
  if(day>=k){
   const a=summary(base,k),b=summary(branch,k)
   s+='<p>Дни '+k+'–'+day+' · исходный мир → ветка. Все базы, только новые отправки.</p>'+['Дошло, ед.','Потеряно, ед.','Дней дефицита по базам','Дошло от '+num(branch.cut.agent)+', ед.'].map((l,i)=>row(l,a[i]+' → '+b[i])).join('')
  }else s+='<p>Условия изменятся с дня '+k+'. Сейчас истории совпадают.</p>'
  s+='<button class="wide" id="later">Сравнить на 120-й день</button>'
  if(['block','dark'].includes(branch.cut.kind))s+='<button id="receiptToggle" class="wide">'+(branch.cut.kind==='block'?'Скрыть квитанции':'Вернуть квитанции')+'</button>'
  s+='<hr>'
 }else s+='<p>Меняем одно условие и воспроизводим 120 дней. Предыдущие дни останутся идентичными. Исходная партия сохранится для сравнения.</p>'
 return s+'<form id="forkForm"><label class="field">Агент<select id="who">'+agentList(q.agent)+'</select></label>'+
 '<label class="field">Вмешательство<select id="kind">'+Object.entries(conditions).map(([v,n])=>'<option value="'+v+'" '+(v===q.kind?'selected':'')+'>'+n+'</option>').join('')+'</select></label>'+
 '<label class="field">С какого дня<input id="since" type="number" min="1" max="120" required value="'+q.day+'"></label>'+
 '<button class="wide primary">'+(branch?'Заменить ветку':'Создать ветку')+'</button></form><button id="pilot" class="wide">Опыт с квитанциями · день 31</button>'
}
function bind(id,handler){
 if($(id))$(id).onclick=handler
}
function render(reset=false){
 const r=current(),t=r.totals
 map.set(live,r,agent,city)
 $('world').textContent='Мир '+seed
 $('day').value=day;$('day').style.setProperty('--pct',(day-1)/119*100+'%')
 $('branch').textContent=branch?(live===base?'Исходный':'Ветка · '+branch.cut.day):''
 $('date').textContent='День '+day
 $('mark').hidden=!branch
 if(branch)$('mark').style.left=((branch.cut.day-1)/119*100)+'%'
 $('overview').innerHTML=[['box',r.moves.reduce((v,m)=>v+m.end,0),'В запасе'],['plane',r.cargo.length,'В пути'],['home',t.builds,'Построено'],['alert',t.short,'Дней дефицита']].map(([n,v,k])=>'<div>'+icon(n)+'<span><strong>'+v+'</strong><small>'+k+'</small></span></div>').join('')
 $('agents').innerHTML=tones.map((color,i)=>'<button data-actor="'+i+'" title="'+home(i).name+'" style="--who:'+color+'" aria-pressed="'+(agent===i&&city==null)+'"><i></i>'+num(i)+'</button>').join('')
 for(const el of document.querySelectorAll('[data-page]'))el.setAttribute('aria-pressed',String(part===el.dataset.page))
 const pane=$('panel'),pos=reset?0:pane.scrollTop
 pane.innerHTML=city!=null?cityHtml():part==='log'?journal():part==='fork'?forkHtml():inspect()
 pane.scrollTop=pos
 bind('follow',()=>{jump(+$('follow').dataset.eta);$('panel').scrollTop=0})
 bind('pin',()=>map.center(home(agent)))
 bind('homeInfo',()=>selectCityCard(homes[agent]))
 bind('assign',()=>configure(city))
 bind('return',()=>chooseAgent(agent))
 bind('all',()=>{logAll=true;render()})
 bind('one',()=>{logAll=false;render()})
 bind('later',()=>jump(120))
 bind('receiptToggle',async()=>{
  const t=day
  await makeBranch({...branch.cut,kind:branch.cut.kind==='block'?'dark':'block'})
  jump(t)
 })
 bind('orig',()=>{live=base;render()})
 bind('alt',()=>{live=branch;render()})
 bind('pilot',()=>makeBranch({agent:2,kind:'block',day:31}))
 if($('more'))$('more').ontoggle=()=>{if($('more'))expanded=$('more').open}
 if($('forkForm')){
  const read=()=>({agent:+$('who').value,kind:$('kind').value,day:+$('since').value})
  $('forkForm').oninput=()=>{draft=read()}
  $('forkForm').onsubmit=e=>{e.preventDefault();makeBranch(read())}
 }
 remember()
}
function selectCityCard(id){pause();city=id;part='agent';render(true)}
function loading(on){
 busy=on;$('busy').hidden=!on
 for(const el of document.querySelectorAll('header,footer,aside,.maptools'))el.inert=on
}
function failure(e){
 console.error(e);loading(false)
 $('busy').hidden=false
 $('busy').innerHTML='<div>Не удалось загрузить мир. <button id="retry">Повторить</button></div>'
 bind('retry',()=>location.reload())
}
async function makeBranch(cut){
 pause();loading(true)
 try{
  const result=await project(seed,homes,cut)
  if(JSON.stringify(result.days.slice(0,cut.day-1))!==JSON.stringify(base.days.slice(0,cut.day-1)))throw Error('Different history')
  draft=cut;branch=live=result;agent=cut.agent;part='fork';city=null;day=cut.day;fraction=0
  render(true);loading(false)
 }catch(e){failure(e)}
}
function openModal(title,html){
 pause()
 $('modalTitle').textContent=title
 $('modal').innerHTML=html
 $('dialog').showModal()
}
function configure(currentTown=null){
 const proposal=homes.slice()
 if(currentTown!==null&&!homes.includes(currentTown))proposal[agent]=currentTown
 const list=towns.map(t=>'<option value="'+t.id+'">'+t.name+' · '+t.region+'</option>').join('')
 openModal('Расселить четырёх Nous','<p>По 120 дней на партию. Номер мира меняет условия и случайные выборы. Снимки агентов остаются из опыта 16.</p><form id="newGame"><label class="field">Номер мира<input type="number" id="seed" min="0" max="999999" required value="'+seed+'"></label>'+
 proposal.map((id,i)=>'<label class="field">Nous '+num(i)+' · '+lives[i]+'<select id="base'+i+'">'+list+'</select></label>').join('')+
 '<p id="warn"></p><button class="primary wide">Новая партия</button><button type="button" class="wide" id="factory">Вернуть исходное размещение</button></form>')
 proposal.forEach((v,i)=>$('base'+i).value=v)
 bind('factory',()=>{defaults.forEach((v,i)=>$('base'+i).value=v);$('seed').value=42})
 $('newGame').onsubmit=async e=>{
  e.preventDefault()
  const ids=proposal.map((v,i)=>+$('base'+i).value)
  if(new Set(ids).size!==4){$('warn').textContent='Для каждой базы нужен отдельный город.';return}
  $('dialog').close();loading(true)
  try{
   const next=+$('seed').value
   const result=await project(next,ids,null)
   seed=next;homes=ids;day=1;part='agent';city=branch=draft=null;live=base=result
   expanded=false;fraction=0;render(true);map.fit();loading(false)
  }catch(err){failure(err)}
 }
}
function research(){
 const m=report.means
 openModal('Опыт с квитанциями','<p>В исходном размещении на 31-й день прерываем прямые отправки из Екатеринбурга. При наличии квитанций агент меняет оценку пути. Обход через другой город доступен в обеих ветвях.</p>'+
 '<h3>Получено от 03 за дни 31–120</h3>'+row('Открытая связь',fmt(m.open_arrived))+row('Обрыв с квитанциями',fmt(m.block_arrived))+row('Обрыв без квитанций',fmt(m.dark_arrived))+
 '<p>60 сценариев с одними биографиями. Эффект квитанций на доставку +'+fmt(m.gain)+' ед. На число дней дефицита убедительного эффекта нет. Механизм обучения задан разработчиком.</p>'+
 '<h3>Карта и допущения</h3><p>Координаты и население 1 100 городов на 01.01.2020 из ru-cities. Рельеф по Mapzen, география Natural Earth. Растительность декоративна. Потребление, урожаи, дороги, роли и здания условные. Активны четыре города, остальные могут служить перевалочными пунктами.</p>'+
 '<p><a href="/ATLAS.md" target="_blank">Отчёт, ограничения и источники</a> · <a href="/results/atlas-study.csv" download>Данные CSV</a></p>'+
 '<p>Пробел запускает ход времени. Стрелки меняют день. Цифры 1–4 выбирают агента. Для переноса партии скопируйте адрес страницы.</p>'+
 '<button id="runStudy" class="primary wide">Показать пример в мире 42</button>')
 bind('runStudy',()=>{location.hash='seed=42&towns=0,54,3,14&day=31&agent=2&cut=block,2,31,1';location.reload()})
}
function events(){
 for(const el of document.querySelectorAll('[data-view]'))el.onclick=()=>setLayer(el.dataset.view)
 for(const el of document.querySelectorAll('[data-page]'))el.onclick=()=>page(el.dataset.page)
 $('agents').onclick=e=>{const el=e.target.closest('[data-actor]');if(el)chooseAgent(+el.dataset.actor)}
 $('panel').onclick=e=>{
  const el=e.target.closest('[data-jump]')
  if(el){day=+el.dataset.jump;chooseAgent(+el.dataset.who)}
 }
 bind('branchBtn',()=>page('fork'))
 bind('world',()=>configure());bind('config',()=>configure())
 bind('study',research);bind('close',()=>$('dialog').close())
 bind('save',()=>{
  const data={base,branch,view:{day,agent,layer,alternative:live===branch},towns}
  const link=document.createElement('a')
  link.download='nous-atlas-'+seed+'.json'
  link.href=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),4000)
 })
 bind('plus',()=>map.scale(1.45));bind('minus',()=>map.scale(1/1.45))
 bind('country',()=>{map.fit('all');remember()});bind('bases',()=>{map.fit();remember()})
 bind('first',()=>jump(1));bind('prev',()=>jump(day-1));bind('next',()=>jump(day+1))
 $('day').oninput=e=>jump(e.target.value)
 bind('play',()=>{
  if(active){pause();return}
  if(day===120)jump(1)
  active=true;last=performance.now();$('play').innerHTML=icon('pause')
 })
 bind('speed',()=>{speed=speed===8?1:speed*2;$('speed').textContent=speed+'×'})
 const norm=t=>t.toLowerCase().replaceAll('ё','е').trim()
 const search=()=>{
  const q=norm($('find').value),box=$('matches')
  const rows=towns.filter(t=>norm(t.name).includes(q)).sort((a,b)=>norm(a.name).indexOf(q)-norm(b.name).indexOf(q)).slice(0,10)
  box.innerHTML=rows.map(t=>'<button data-place="'+t.id+'">'+t.name+'<small>'+t.region+' · '+fmt(t.pop)+'</small></button>').join('')||'<button disabled>Нет совпадений</button>'
  box.hidden=false
 }
 $('find').onfocus=search;$('find').oninput=search
 $('find').onkeydown=e=>{if(e.key==='Enter')$('matches').querySelector('button')?.click();if(e.key==='Escape')$('matches').hidden=true}
 $('matches').onclick=e=>{const el=e.target.closest('[data-place]');if(el)locate(+el.dataset.place)}
 document.addEventListener('pointerdown',e=>{if(!e.target.closest('.search'))$('matches').hidden=true})
 document.addEventListener('keydown',e=>{
  if($('dialog').open||busy||e.altKey||e.ctrlKey||e.metaKey||e.target.closest('input,select,button,summary'))return
  if(e.code==='Space'){e.preventDefault();$('play').click()}
  if(e.code==='ArrowRight')jump(day+1)
  if(e.code==='ArrowLeft')jump(day-1)
  if(/^[1-4]$/.test(e.key))chooseAgent(+e.key-1)
 })
}
function loop(t){
 if(active&&t-last>0){
  fraction+=Math.min(250,t-last)*speed/1450
  if(fraction>=1){
   const f=fraction-1
   if(day<120){jump(day+1,true);fraction=f}
   else pause()
  }
 }
 last=t
 if(t-painted>(active?29:90)){
  map.draw(t,active?fraction:.5);painted=t
 }
 requestAnimationFrame(loop)
}
async function main(){
 loading(true)
 const u=new URLSearchParams(location.hash.slice(1))
 const numOpt=(key,max,def)=>u.has(key)&&/^\d+$/.test(u.get(key))&&+u.get(key)<=max?+u.get(key):def
 seed=numOpt('seed',999999,42);day=Math.max(1,numOpt('day',120,3));agent=numOpt('agent',3,2)
 const ids=(u.get('towns')||'').split(',').map(Number)
 if(ids.length===4&&new Set(ids).size===4&&ids.every(i=>Number.isInteger(i)&&i>=0&&i<1100))homes=ids
 const [g,cities,study,original]=await Promise.all([get('/atlas-land.json'),get('/atlas-towns.json'),get('/results/atlas-study.json'),project(seed,homes,null)])
 towns=cities;report=study;live=base=original
 const [kind,i,n,show]=(u.get('cut')||'').split(',')
 if(Object.hasOwn(conditions,kind)&&/^[0-3]$/.test(i)&&/^\d+$/.test(n)&&+n>=1&&+n<=120){
  draft={kind,agent:+i,day:+n};branch=await project(seed,homes,draft)
  if(show==='1')live=branch
  part='fork'
 }
 map=new AtlasMap($('scene'),g,towns,selectTown)
 events();render();map.fit(u.get('view')==='all'?'all':'group');setLayer('terrain');map.draw(0,.5);remember();loading(false)
 requestAnimationFrame(loop)
}
main().catch(failure)
