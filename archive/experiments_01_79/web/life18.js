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
const jobs={F:'Фермер',T:'Мастер',E:'Энергетик'},goods={F:'Еда',T:'Инструменты',E:'Энергия',X:'Пропуск'}
const names=['Еда','Инструменты','Энергия']
const clean=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const numbers=a=>a.map(fmt).join(' · ')
const modes={X:'Основная ветка',S:'Sol · своя память',R:'Sol · повтор',T:'Terra · своя память',D:'Чужая память',Z:'Без биографии',I:'Без записи плана',C:'Другая пересадка'}
const acts={B:'Стройка',A:'Исследование',V:'Поездка',F:'Выставка',G:'Подарок',L:'Учёба',H:'Отдых'}
const festivals={P:'Сад',K:'Концерт',M:'Тихий вечер',L:'Фонари',S:'Звёздная ночь',R:'Регата'}
const info={X:'01 — Sol, 02 — Terra, 03 — память 04, 04 — пустая биография.',S:'Новый сеанс Sol в каждом городе. Биографии сохранены.',R:'Ещё четыре сеанса Sol с теми же входами.',T:'Вместо Sol решения принимает Terra. Память каждого города на месте.',D:'По кругу от 02 к 01, от 03 к 02, от 04 к 03 и от 01 к 04. У двух планов адресат совпадает с хозяином.',Z:'Оставлены склад, постройки и объявления. Личная история скрыта.',I:'Из биографии исключена только строка с планом праздника и занятия.',C:'Каждому достался чужой план, который можно выполнить. Решение 03 повторно взято из круговой перестановки.'}
let brain='X',live,regions,homes,map,towns,part='agent',city=null,agent=2,day=55
let active=false,speed=1,busy=true,layer='terrain',fraction=0,last=0,painted=0,expanded=false
const current=()=>day<61?live.before[day-25]:live.after[brain][day-61]
const allDays=()=>live.before.concat(live.after[brain])
const step=()=>66
const code=i=>brain==='X'?live.lineup[i]:brain
const owner=(i,b)=>b==='D'?(i+1)%4:b==='C'?[2,0,3,1][i]:b==='Z'?null:i
const place=n=>n?home(n-1).name:'без посвящения'
const occasion=v=>festivals[v[0]]+' · '+place(v[1])
const historyCard=(label,t)=>'<div class="episode"><small>'+label+'</small>'+clean(t)+'</div>'
const home=i=>towns[homes[i]]
const tag=i=>'<span style="color:'+tones[i]+'">Nous '+num(i)+'</span>'
const get=async(url,payload)=>{
 const r=await fetch(url,payload?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{})
 if(!r.ok)throw Error('HTTP '+r.status)
 return r.json()
}
function pause(){
 active=false;$('play').innerHTML=icon('play')
}
function jump(t,keep=false){
 if(!keep)pause()
 day=Math.max(25,Math.min(step(),Number(t)));fraction=0
 if(day<61&&part==='fork')part='agent'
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
 render(true)
}
function setLayer(k){
 layer=k;map.layer=k;map.dirty=true
 for(const x of document.querySelectorAll('[data-view]'))x.setAttribute('aria-pressed',String(x.dataset.view===k))
 $('mapKey').hidden=k==='terrain'
 $('mapKey').textContent=k==='population'?'Размер круга · население, 2020':'Расстояние по сфере · км'
}
function remember(){}
function stat(label,value,n,max,color){
 return '<div class="stat"><span>'+label+'</span><b>'+value+'</b><i style="--v:'+Math.min(100,n*100/max)+'%;--tone:'+color+'"></i></div>'
}
function inspect(){
 const d=current(),m=d.moves[agent],o=m.obs,a=m.action,v=o.output,c=home(agent),k='FTE'.indexOf(a.job)
 const label=day>=61?modes[code(agent)]:'Sol · биография'
 return '<div class="row"><div class="kicker">'+tag(agent)+' · '+label+'</div><span class="bal">'+m.cash+' монет</span></div>'+
 '<div class="row"><h2>'+c.name+'</h2><button id="pin" title="На карте">'+icon('focus')+'</button></div>'+
 '<small>'+d.weather+' · дни '+(d.cycle*6-5)+'–'+d.cycle*6+'</small>'+
 (a.event?'<div class="notice"><div class="kicker">Праздник · выбор</div><h3>'+occasion(a.event)+'</h3>'+
 (!m.activity.eventOK?'<p class="danger">Посвящение себе отменено</p>':'')+
 '<small>Свой план · '+occasion(live.scores[agent].plan)+'</small></div>':'')+
 '<div class="stats">'+m.stock.map((x,j)=>stat(names[j],x,x,24,['#aada84','#ffca87','#83d5f7'][j])).join('')+'</div>'+
 (m.missing?'<div class="danger">Дефицит · '+m.lack.map(g=>goods[g]).join(', ')+'</div>':'')+
 '<div class="notice"><div class="kicker">'+acts[a.act]+' · силы '+m.town.force+' / 6</div><h3>'+clean(a.title)+'</h3>'+
 (m.activity.error?'<div class="danger">Отменено · '+m.activity.error+'</div>':'')+'<p>'+clean(a.basis)+'</p></div>'+
 row('Работа',jobs[a.job]+' · +'+v[k])+row('Продажа / покупка',goods[a.sell]+' / '+goods[a.buy])+
 '<div class="jobs">'+['Ферма','Мастерская','Станция'].map((n,i)=>'<span class="'+(m.town.build[i]?'on':'')+'">'+n+' '+m.town.build[i]+'/2</span>').join('')+'</div>'+
 (a.intent?historyCard('Личная запись на день 61',occasion(a.intent)+' · '+acts[a.intent[2]]):'')+
 historyCard('Цель',a.goal)+(a.note?historyCard('Объявление',a.note):'')+
 '<details id="more" '+(expanded?'open':'')+'><summary>До решения и после</summary>'+
 row('Запасы до выбора',numbers(o.stock))+row('Прогноз',numbers(a.forecast))+
 (m.feedback?row('Остатки',numbers(m.feedback.actual)):'')+
 historyCard('Следующий шаг',a.next)+historyCard('Предыдущий план',o.memory?.plan||'Личная память недоступна')+
 row('Связи с 01–04',numbers(m.town.relations))+'</details>'+
 '<button class="wide" id="homeInfo">Данные региона</button>'
}
function forkHtml(){
 const s=live.scores[agent],b=code(agent),a=live.after[brain][0].moves[agent],f=a.action.event
 const target=owner(agent,b),mem=a.obs.memory
 const caption=target==null?'Пустая биография':target===agent?'Свой опыт':'Опыт '+num(target)+' · '+home(target).name
 const cell=s.answers[b]
 return '<div class="kicker">'+tag(agent)+' · День 61</div><h2>'+home(agent).name+'</h2><small>'+modes[b]+'</small>'+
 historyCard('План до пересадки',occasion(s.plan)+' · '+acts[s.plan[2]])+
 historyCard(caption,mem?.intent?occasion(mem.intent)+' · '+acts[mem.intent[2]]:mem?'План исключён, остальное на месте.':'Остались только обстановка и общие новости.')+
 '<div class="notice"><div class="kicker">Новый выбор</div><h3>'+occasion(f)+'</h3><p>'+clean(a.action.title)+'</p>'+
 '<p class="'+(cell.pair?'pass':'miss')+'">'+(cell.pair?'Праздник и адресат сохранены':!cell.valid?'Посвящение себе отклонено':b==='D'||b==='C'?cell.donor?'Совпало с планом донора':'План изменён':'План изменён')+'</p>'+
 (a.activity.error?'<p class="danger">'+a.activity.error+' · занятие отменено</p>':'')+'</div>'+
 row('Прежняя привычка',acts[s.mode]||'Нет одной')+row('Выбрано сейчас',acts[a.action.act])+
 '<h3>Тот же город в других ветках</h3>'+
 Object.keys(modes).filter(k=>k!=='X').map(k=>{
  const v=s.answers[k]
  return '<button class="record" data-swap="'+k+'"><b style="color:'+(v.pair?'#9aeac4':'#ebb478')+'">'+(v.pair?'✓':'·')+'</b><span>'+modes[k]+'<small>'+occasion(v.event)+' · '+acts[v.act]+'</small></span></button>'
 }).join('')+'<button class="wide" id="compare">Итоги по четырём городам</button>'
}
function describe(t){
 if(t.kind==='V')return 'Визит'
 return (t.kind==='G'?'Подарок · ':'')+goods[t.good]+' ×'+t.qty
}
function journal(){
 let html='<div class="kicker">Наблюдатель · до дня '+day+'</div><h2>Городская жизнь</h2>'
 for(const d of allDays().slice(0,day-24).reverse()){
  function add(i,label,desc){html+='<button class="record" data-jump="'+d.day+'" data-who="'+i+'"><b>'+d.day+'</b><span>'+tag(i)+' · '+clean(label)+'<small>'+clean(desc)+'</small></span></button>'}
  for(const t of d.receipts)add(t.dst,describe(t),'Из города '+home(t.src).name+' · прибытие')
  for(const t of d.cargo)if(t.day===d.day)add(t.src,describe(t),'В пути к '+num(t.dst)+' до дня '+t.eta)
  for(const m of d.moves){
   if(m.missing)add(m.i,'Дефицит',m.lack.map(g=>goods[g]).join(', '))
   if(d.day%6===1)add(m.i,m.action.title,m.activity.error||m.action.note||m.action.goal)
  }
 }
 return html
}
function cityHtml(){
 const c=towns[city],r=regions.towns[city],z=regions.regions[r]
 const field=(k,scale=1)=>z[k]==null?'нет данных':fmt(z[k]/scale)
 return '<div class="kicker">Данные 2020 года</div><h2>'+c.name+'</h2>'+row('Население города',fmt(c.pop))+
 '<div class="notice"><h3>'+r+'</h3>'+row('ВРП · млрд ₽',field('grp',1000))+row('На жителя · ₽',field('perCap'))+
 row('Сельское хозяйство · млрд ₽',field('farm',1000))+row('Обработка · млрд ₽',field('factory',1000))+row('Энергия · млрд кВт·ч',field('energy'))+'</div>'+
 '<h3>Выпуск в игре за 6 дней</h3>'+names.map((n,k)=>row(n,z.yield[k]+' ед.')).join('')+
 '<p>Место региона по выпуску на жителя задаёт выработку от 8 до 25. Пропущенное значение получает средний ранг. Эти игровые единицы условны.</p>'+
 '<button id="return" class="wide">К Nous '+num(agent)+'</button>'
}
function bind(id,handler){
 if($(id))$(id).onclick=handler
}
function render(reset=false){
 const r=current(),t=r.totals
 map.set(live,r,agent,city)
 if(!active&&!busy)map.draw(performance.now(),.5)
 $('world').textContent='Выбор ветки'
 $('model').textContent=modes[brain]
 $('day').value=day;$('day').style.setProperty('--pct',(day-25)/41*100+'%')
 $('date').textContent='День '+day
 $('branch').textContent=day<61?'До пересадки · запись':'После пересадки · запись'
 $('branchBtn').querySelector('span').textContent=day<61?'К пересадке':'Сменить ветку'
 $('overview').innerHTML=[['home',r.moves.reduce((s,m)=>s+m.town.build.reduce((v,n)=>v+n,0),0),'Построено'],['plane',r.cargo.length,'В пути'],['box',t.turnover/6,'Сделок с начала'],['lab',day<61?'—':live.summary[brain].pair+'/4','Свои планы']].map(([n,v,k])=>'<div>'+icon(n)+'<span><strong>'+v+'</strong><small>'+k+'</small></span></div>').join('')
 const news=r.receipts.map(f=>'<em>ПРИБЫТИЕ</em>'+home(f.dst).name+' · '+describe(f))
 for(const f of r.cargo)news.push('<em>'+describe(f)+'</em>'+home(f.src).name+' → '+home(f.dst).name)
 if(!news.length)news.push('<em>'+r.weather+'</em>'+home(agent).name+' · '+clean(r.moves[agent].action.title))
 $('feed').hidden=false;$('feed').innerHTML=news.slice(0,2).map(n=>'<div>'+n+'</div>').join('')
 $('agents').innerHTML=tones.map((color,i)=>'<button data-actor="'+i+'" title="'+home(i).name+'" style="--who:'+color+'" aria-pressed="'+(agent===i&&city==null)+'"><i></i>'+num(i)+'</button>').join('')
 for(const el of document.querySelectorAll('[data-page]'))el.setAttribute('aria-pressed',String(part===el.dataset.page))
 const pane=$('panel'),pos=reset?0:pane.scrollTop
 pane.innerHTML=city!=null?cityHtml():part==='log'?journal():part==='fork'?forkHtml():inspect()
 pane.scrollTop=pos
 bind('pin',()=>map.center(home(agent)))
 bind('homeInfo',()=>selectCityCard(homes[agent]))
 bind('return',()=>chooseAgent(agent))
 bind('compare',research)
 if($('more'))$('more').ontoggle=()=>{if($('more'))expanded=$('more').open}
 for(const el of document.querySelectorAll('[data-swap]'))el.onclick=()=>swap(el.dataset.swap)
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
function openModal(title,html){
 pause()
 $('modalTitle').textContent=title
 $('modal').innerHTML=html
 $('dialog').showModal()
}
function swap(k){
 pause();if($('dialog').open)$('dialog').close()
 brain=k;day=61;fraction=0;part='fork';city=null;render(true)
}
function compare(){if(day<61)swap(brain);else modesDialog()}
function modesDialog(){
 openModal('День 61 · Пересадка','<p>Запасы, погода и общественные объявления до выбора совпадают. Выберите, что передано каждому сеансу.</p>'+
 Object.entries(modes).map(([k,name])=>'<button data-mode="'+k+'" class="wide" aria-pressed="'+(brain===k)+'"><b>'+name+'</b><small>'+info[k]+'</small></button>').join('')+
 '<button id="back25" class="wide primary">Вернуться к дню 25</button><p><a href="/economy">Дни 1–24 и локальный режим Qwen3</a></p>')
 for(const el of document.querySelectorAll('[data-mode]'))el.onclick=()=>swap(el.dataset.mode)
 bind('back25',()=>{$('dialog').close();brain='X';part='agent';city=null;jump(25)})
}
function research(){
 openModal('Кто сохранил свой план?','<p>До смены сеанса каждый город записал форму праздника, адресата и отдельное занятие. Первый столбец считает совпадение праздника и адресата с исходной записью. Второй показывает, сколько запланированных занятий удалось выполнить.</p>'+
 row('Условие','План · занятие')+
 Object.keys(modes).map(k=>row(modes[k],live.summary[k].pair+'/4 · '+live.summary[k].keptAct+'/4')).join('')+
 '<h3>Чья память, тот и план?</h3><p>При допустимой передаче чужой памяти все четыре выбрали праздник и адресата донора. В круговой передаче у двух городов посвящение оказалось направлено самим себе. Архангельск даже выбрал визит к себе. Мир отклонил его.</p>'+
 '<p>Здесь 20 основных и 7 дополнительных решений. В дополнительной перестановке один ответ использован повторно. Ветви показывают обращение к явной записи о намерении. Это не доказывает непрерывность субъективного опыта.</p>'+
 '<p><a href="/PROTOCOL-18.md" target="_blank">План</a> · <a href="/EXPERIMENT-18.md" target="_blank">Результаты</a> · <a href="/results/life18/scores.json" download>Данные</a></p>'+
 '<button id="inspectDonor" class="primary wide">Увидеть выбор Екатеринбурга</button>')
 bind('inspectDonor',()=>{agent=2;swap('X')})
}
function events(){
 for(const el of document.querySelectorAll('[data-view]'))el.onclick=()=>setLayer(el.dataset.view)
 for(const el of document.querySelectorAll('[data-page]'))el.onclick=()=>{if(el.dataset.page==='fork'&&day<61)swap(brain);else page(el.dataset.page)}
 $('agents').onclick=e=>{const el=e.target.closest('[data-actor]');if(el)chooseAgent(+el.dataset.actor)}
 $('panel').onclick=e=>{
  const el=e.target.closest('[data-jump]')
  if(el){day=+el.dataset.jump;chooseAgent(+el.dataset.who)}
 }
 bind('branchBtn',compare)
 bind('world',modesDialog);bind('config',modesDialog)
 bind('study',research);bind('close',()=>$('dialog').close())
 bind('save',()=>{
  const data={game:live,view:{day,agent,brain}}
  const link=document.createElement('a')
  link.download='nous-18-'+brain+'.json'
  link.href=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),4000)
 })
 bind('plus',()=>map.scale(1.45));bind('minus',()=>map.scale(1/1.45))
 bind('country',()=>{map.fit('all');remember()});bind('bases',()=>{map.fit();remember()})
 bind('first',()=>jump(1));bind('prev',()=>jump(day-1));bind('next',()=>jump(day+1))
 $('day').oninput=e=>jump(e.target.value)
 bind('play',()=>{
  if(active){pause();return}
  if(day===step()){part='agent';jump(25)}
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
 if(active&&t-last>0&&!document.hidden){
  fraction+=Math.min(250,t-last)*speed/1640
  if(fraction>=1){
   const f=fraction-1
   if(day<66){if(day===60)part='fork';jump(day+1,true);fraction=f}
   else pause()
  }
 }
 last=t
 if(t-painted>(active?29:110)){map.draw(t,active?fraction:.5);painted=t}
 requestAnimationFrame(loop)
}
async function main(){
 loading(true)
 const [g,cities,original,geo]=await Promise.all([get('/atlas-land.json'),get('/atlas-towns.json'),get('/results/life18/play.json'),get('/region-economy.json')])
 towns=cities;live=original;homes=live.homes;regions=geo
 towns.forEach((v,i)=>v.region=regions.towns[i])
 function navigate(){
 pause();brain='X';day=55;part='agent';city=null;agent=2;fraction=0
 const p=new URLSearchParams(location.hash.slice(1))
 if(Object.hasOwn(modes,p.get('branch')))brain=p.get('branch')
 if(p.has('day')&&/^([2-5]\d|6[0-6])$/.test(p.get('day')))day=Math.max(25,+p.get('day'))
 if(/^[1-4]$/.test(p.get('id')))agent=+p.get('id')-1
 if(day>=61)part='fork'
 return p
 }
 const p=navigate()
 window.addEventListener('hashchange',()=>{const nav=navigate();render(true);map.fit();if(nav.has('play'))$('play').click()})
 map=new AtlasMap($('scene'),g,towns,selectTown)
 events();render();map.fit();setLayer('terrain');map.draw(0,.5);loading(false)
 requestAnimationFrame(loop)
 if(p.has('play'))$('play').click()
}
main().catch(failure)
