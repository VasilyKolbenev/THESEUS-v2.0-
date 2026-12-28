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
const modes={sol:'GPT-6.2 Sol',now:'Sol · контроль',local:'Qwen3 · локально'}
let brain='sol',regions,waiting=false,session=0,error='',verified=0
const defaults=[0,54,3,14]
let seed=42,homes=defaults.slice(),day=1,agent=1,part='agent',city=null,map,towns,report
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
const project=(brain,seed,homes,cycle=1)=>get('/economy-run',{brain,seed,homes,cycle})
const step=()=>live.days.length
function pause(){
 autowait=false;active=false;$('play').innerHTML=icon('play')
}
function jump(t,keep=false){
 if(!keep)pause()
 day=Math.max(1,Math.min(step(),Number(t)));fraction=0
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
 const sale=m.sold==null?goods[a.sell]+(a.sell==='X'?'':' · нет сделки'):goods[a.sell]+' → '+num(m.sold)
 const bid=m.bought==null?goods[a.buy]+(a.buy==='X'?'':' · нет сделки'):goods[a.buy]+' ← '+num(m.bought)
 return '<div class="row"><div class="kicker">'+tag(agent)+' · Цикл '+d.cycle+'</div><span class="bal">'+m.cash+' монет</span></div>'+
 '<div class="row"><h2>'+c.name+'</h2><button title="Показать на карте" id="pin">'+icon('focus')+'</button></div>'+
 '<small>'+regions.towns[c.id]+' · по 1 ед. каждого ресурса в день</small>'+
 '<div class="stats">'+m.stock.map((x,j)=>stat(names[j],x,x,24,['#aada84','#ffca87','#83d5f7'][j])).join('')+'</div>'+
 (m.missing?'<div class="danger">Не хватило сегодня · '+m.lack.map(g=>goods[g]).join(', ')+'</div>':'')+
 '<div class="notice"><div class="kicker">Выбор на дни '+(6*d.cycle-5)+'–'+(6*d.cycle)+'</div><h3>'+jobs[a.job]+' · +'+v[k]+'</h3>'+
 '<div class="jobs">'+[...('FTE')].map((g,j)=>'<span class="'+(g===a.job?'on':'')+'">'+goods[g]+' +'+v[j]+'</span>').join('')+'</div>'+
 '<p>'+clean(a.basis||'Qwen3 выбрала три действия. Словесное объяснение не запрашивалось.')+'</p>'+
 row('Продажа',sale)+row('Покупка',bid)+(m.rejected.length?'<p>'+clean(m.rejected.join(', '))+'</p>':'')+'</div>'+
 (a.goal?'<h3>Цель Nous</h3><p>'+clean(a.goal)+'</p>':'')+
 (a.note?'<p class="note">'+clean(a.note)+'</p>':'')+
 '<button class="wide" id="focusMind">Что помнит '+num(agent)+' '+icon('next')+'</button>'+
 '<button class="wide" id="homeInfo">Данные региона '+icon('next')+'</button>'
}
function forkHtml(){
 const d=current(),m=d.moves[agent],a=m.action,o=m.obs,s=o.self
 let html='<div class="kicker">'+tag(agent)+' · До выбора</div><h2>'+home(agent).name+'</h2>'+
 row('Еда · инструменты · энергия',numbers(o.stock))+row('Монеты',o.cash)
 if(!s)html+='<p>В этом цикле Sol получил только склад, цены, выпуск и прошлые публичные заявки.</p>'
 else {
  html+=row('Прежний приоритет',s.value)
  if(brain!=='local')html+='<div class="notice"><div class="kicker">Что перенеслось между сеансами</div><p>'+clean(s.goal||'Начало новой жизни на карте.')+'</p><p>'+clean(s.plan)+'</p></div>'
  if(brain==='local')html+='<p>Локальная модель видит приоритет, прошлый выбор, склад, прошлые заявки и частоты исполнения покупок. Долгосрочный план она здесь не формулирует.</p>'
  for(const ep of [...s.recent].reverse()){
   html+='<h3>Опыт цикла '+ep.cycle+'</h3>'+row('Профессия',jobs[ep.choice[0]])+
   (ep.forecast?row('Прогноз',numbers(ep.forecast)):'')+row('Результат',numbers(ep.actual))+
   (ep.delta?row('Ошибка · факт − прогноз',ep.delta.map(sign).join(' · ')):'')
  }
  if(s.recent.length)html+=row('Оценки покупки',s.buySuccess.map(pct).join(' · '))
 }
 if(a.forecast)html+='<h3>Новый прогноз</h3>'+row('К концу дня '+d.cycle*6,numbers(a.forecast))+
 (m.feedback?row('Факт',numbers(m.feedback.actual)):'')+'<p>'+clean(a.next)+'</p>'
 if(o.public.length)html+='<h3>Предыдущие объявления</h3>'+o.public.map(v=>'<p>'+tag(v.actor-1)+' · '+clean(v.note||goods[v.sell]+' / '+goods[v.buy])+'</p>').join('')
 return html+'<button class="wide" id="compare">Сравнить решения Sol</button>'
}
function cityHtml(){
 const c=towns[city],r=regions.towns[city],z=regions.regions[r]
 const field=(k,scale=1)=>z[k]==null?'нет данных':fmt(z[k]/scale)
 return '<div class="kicker">Данные 2020 года</div><h2>'+c.name+'</h2>'+row('Население города',fmt(c.pop))+
 '<div class="notice"><h3>'+r+'</h3>'+row('ВРП · млрд ₽',field('grp',1000))+row('На жителя · ₽',field('perCap'))+
 row('Сельское хозяйство · млрд ₽',field('farm',1000))+row('Обработка · млрд ₽',field('factory',1000))+row('Энергия · млрд кВт·ч',field('energy'))+'</div>'+
 '<h3>Выпуск в игре за 6 дней</h3>'+names.map((n,k)=>row(n,z.yield[k]+' ед.')).join('')+
 '<p>Место региона по выпуску на жителя задаёт выработку от 8 до 25. Пропущенное значение получает средний ранг. Эти игровые единицы условны.</p>'+
 '<button id="assign" class="wide primary">Расселить заново с Qwen3</button><button id="return" class="wide">К Nous '+num(agent)+'</button>'
}
function journal(){
 let html='<div class="kicker">До дня '+day+' · Все города</div><h2>Хроника обмена</h2>'
 for(let k=day;k>=1;k--){
  const d=live.days[k-1]
  function add(i,label,desc){html+='<button class="record" data-jump="'+k+'" data-who="'+i+'"><b>'+String(k).padStart(2,'0')+'</b><span>'+tag(i)+' · '+label+'<small>'+desc+'</small></span></button>'}
  for(const t of d.receipts)add(t.dst,'Получено от '+num(t.src),goods[t.good]+' · 6 ед. · '+home(t.dst).name)
  for(const t of d.cargo)if(t.day===k)add(t.src,'Отправлено в '+num(t.dst),goods[t.good]+' · 6 монет · прибытие в день '+t.eta)
  for(const m of d.moves){
   if(m.missing)add(m.i,'Дефицит',m.lack.map(g=>goods[g]).join(', '))
   if(k%6===1)add(m.i,jobs[m.action.job],clean(m.action.note||home(m.i).name))
  }
 }
 return html
}
function bind(id,handler){
 if($(id))$(id).onclick=handler
}
function render(reset=false){
 const r=current(),t=r.totals
 map.set(live,r,agent,city)
 $('world').textContent=brain==='local'?'Мир '+seed:'Сменить режим'
 $('model').textContent=modes[brain]
 $('day').max=step();$('day').value=day;$('day').style.setProperty('--pct',(day-1)/Math.max(1,step()-1)*100+'%')
 $('branch').textContent=error|| (brain==='local'?(waiting?'Модель выбирает…':'CPU · '+fmt(r.inference)+' с'):(brain==='now'?'Без памяти с 7 дня':'Решения Sol · запись'))
 $('date').textContent='День '+day
 $('finish').textContent=brain==='local'?step()+' / 120':step()+' дн.'
 $('overview').innerHTML=[['box',t.sent,'Сделок'],['plane',r.cargo.length,'В пути'],['home',t.delivered,'Доставлено'],['alert',t.short,'Дней дефицита']].map(([n,v,k])=>'<div>'+icon(n)+'<span><strong>'+v+'</strong><small>'+k+'</small></span></div>').join('')
 const news=r.receipts.map(f=>'<em>ПРИБЫЛО</em>'+home(f.dst).name+' · '+goods[f.good].toLowerCase()+' +6')
 for(const f of r.cargo)news.push('<em>'+goods[f.good].toUpperCase()+' ×6</em>'+home(f.src).name+' → '+home(f.dst).name)
 if(!news.length){
  const shortage=r.moves.filter(m=>m.missing)
  if(shortage.length)news.push('Дефицит · '+shortage.map(m=>home(m.i).name).join(', '))
  else news.push('Цикл '+r.cycle+' · '+r.moves.map(m=>jobs[m.action.job].toLowerCase()).join(' / '))
 }
 $('feed').hidden=false;$('feed').innerHTML=news.slice(0,3).map(n=>'<div>'+n+'</div>').join('')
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
 bind('focusMind',()=>page('fork'))
 bind('compare',compare)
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
async function start(kind,at=1,keys=defaults,world=42,run=false){
 pause();loading(true);const mine=++session;waiting=false;error=''
 $('busy').textContent=kind==='local'?'Qwen3 выбирает первые ходы на CPU…':'Загружаю решения Sol…'
 try{
  const result=await project(kind,world,keys)
  if(mine!==session)return
  if(result.wait)throw Error('busy')
  brain=kind;live=base=result;homes=live.homes;seed=live.seed;day=Math.min(at,step())
  city=null;part='agent';fraction=0;render(true);map.fit();loading(false)
  if(run)$('play').click()
 }catch(err){failure(err)}
}
async function more(){
 if(waiting||brain!=='local'||step()>=120||error)return
 const mine=session;waiting=true;$('branch').textContent='Модель выбирает…'
 try{
  const r=await project(brain,seed,homes,step()/6+1)
  if(session!==mine)return
  if(!r.wait)live.days.push(...r.days)
 }catch(e){if(mine===session){error='Ошибка CPU · сменить режим';pause()}}
 finally{if(mine===session){waiting=false;render()}}
}
function compare(){
 const m=report.memory,n=report.now
 openModal('Тот же мир, новая память','<p>Все начинают с одной партии. Перед днём 7 четыре новых сеанса Sol получают свои биографии, ещё четыре видят только текущие склады, деньги, выпуск и вчерашние заявки.</p>'+
 row('Выбрали энергетику','8 из 8')+row('Различий в продаже',report.changed.sell+' из 4')+
 row('Сделок во втором цикле','1 / 1')+row('Дней дефицита','2 / 2')+row('Ошибка прогноза, с памятью',fmt(m.forecastMAE))+
 row('Без личной памяти',fmt(n.forecastMAE))+'<p>Средняя абсолютная ошибка по 12 остаткам. По одному сравнению нельзя оценить влияние памяти. Ответы Sol тоже варьируются.</p>'+
 '<button id="bio" class="wide primary">День 7 · С биографией</button><button id="plain" class="wide">День 7 · Без биографии</button>')
 for(const [id,k] of [['bio','sol'],['plain','now']])bind(id,()=>{$('dialog').close();start(k,7)})
}
function modesDialog(){
 openModal('Кто принимает решения','<p>У каждого Nous свой склад, прогнозы и история. Сеансы Sol завершаются после выбора.</p>'+
 [['sol','GPT-6.2 Sol · биография','Воспроизвести решения четырёх отдельных сеансов за каждый цикл. Обновить журнал.'],
 ['now','Sol · контроль','Те же первые шесть дней. Новый выбор без личной биографии в дни 7–12.'],
 ['local','Qwen3 0.6B · живая партия','Новый мир до 120 дней на CPU. Отдельный контекст на город. Без API. Выбирает только профессию и заявки.']].map(([k,t,d])=>'<button id="mode-'+k+'" class="mode wide" aria-pressed="'+(brain===k)+'"><b>'+t+'</b><small>'+d+'</small></button>').join('')+
 '<button id="layout" class="wide">Выбрать города для Qwen3</button><p><a href="/atlas">Вернуться в первый Атлас</a></p>')
 for(const k of Object.keys(modes))bind('mode-'+k,()=>{$('dialog').close();start(k,1,defaults,42,true)})
 bind('layout',()=>{$('dialog').close();configure()})
}
function configure(currentTown=null){
 const proposal=homes.slice()
 if(currentTown!==null&&!homes.includes(currentTown))proposal[agent]=currentTown
 const list=towns.map(t=>'<option value="'+t.id+'">'+t.name+' · '+t.region+'</option>').join('')
 openModal('Новый мир · Qwen3','<p>Локальный CPU. Номер мира задаёт жребий для конкурирующих покупателей. Повторный запуск тех же условий использует уже рассчитанные циклы.</p><form id="newGame"><label class="field">Номер мира<input type="number" id="seed" min="0" max="999999" required value="'+seed+'"></label>'+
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
   await start('local',1,ids,next,true)
  }catch(err){failure(err)}
 }
}
function research(){
 openModal('Опыт 17 · Между сеансами','<p>Каждые шесть дней меняется сеанс Sol. У Nous остаются опыт, цель и план, две последние записи, прогнозы и сведения о рынке. После выбора среда проверяет заявки, доставляет груз и сравнивает остатки с прогнозом.</p>'+
 '<h3>Первые 18 дней</h3>'+row('Доставки',report.all.delivered)+row('Оборот',report.all.turnover+' монеты')+row('Дней дефицита по городам',report.all.short)+
 '<p>Заявки добровольны. Размер лота и цена фиксированы. Архангельск не смог купить инструменты, затем еду. Повтор тех же действий с закрытой торговлей даёт 8 дней дефицита. Стратегия при этом не менялась.</p>'+
 '<h3>Данные и ограничения</h3><p>Росстат за 2020 год, сборник «Если быть точным». Условный выпуск по рангу региона на жителя. Рельеф Mapzen, география Natural Earth, население ru-cities. Красный огонёк у города означает дефицит. Карта показывает перевозки грузов.</p>'+
 '<p><a href="/ECONOMY.md" target="_blank">Методика и ограничения</a> · <a href="/results/economy-study.json" download>Итоги JSON</a></p><button id="cmp" class="primary wide">Сравнить ветки</button>')
 bind('cmp',()=>{$('dialog').close();compare()})
}
function events(){
 for(const el of document.querySelectorAll('[data-view]'))el.onclick=()=>setLayer(el.dataset.view)
 for(const el of document.querySelectorAll('[data-page]'))el.onclick=()=>page(el.dataset.page)
 $('agents').onclick=e=>{const el=e.target.closest('[data-actor]');if(el)chooseAgent(+el.dataset.actor)}
 $('panel').onclick=e=>{
  const el=e.target.closest('[data-jump]')
  if(el){day=+el.dataset.jump;chooseAgent(+el.dataset.who)}
 }
 bind('branchBtn',compare)
 bind('world',modesDialog);bind('config',modesDialog)
 bind('study',research);bind('close',()=>$('dialog').close())
 bind('save',()=>{
  const data={game:live,view:{day,agent,layer},regions}
  const link=document.createElement('a')
  link.download='nous-'+brain+'-'+seed+'.json'
  link.href=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),4000)
 })
 bind('plus',()=>map.scale(1.45));bind('minus',()=>map.scale(1/1.45))
 bind('country',()=>{map.fit('all');remember()});bind('bases',()=>{map.fit();remember()})
 bind('first',()=>jump(1));bind('prev',()=>jump(day-1));bind('next',()=>jump(day+1))
 $('day').oninput=e=>jump(e.target.value)
 bind('play',()=>{
  if(active){pause();return}
  if(day===step()&&(brain!=='local'||step()===120))jump(1)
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
let watching=false,autowait=false
async function watch(){
 if(watching||brain!=='sol'||busy||document.hidden||!live||$('dialog').open||step()>=120)return
 watching=true
 const key=session
 try{
  const header=await get('/sol-count')
  if(key!==session||header.rounds*6<=step())return
  const result=await project('sol',42,homes)
  if(key!==session||brain!=='sol'||result.days.length<=step())return
  const resume=autowait&&day===step()
  live=base=result;render()
  if(resume){autowait=false;$('play').click()}
 }catch(e){console.warn('Журнал временно недоступен')}
 finally{watching=false}
}
function loop(t){
 if(active&&t-last>0&&!document.hidden){
  if(brain==='local'&&step()-day<=4&&!waiting&&step()<120)more()
  fraction+=Math.min(250,t-last)*speed/1900
  if(fraction>=1){
   const f=fraction-1
   if(day<step()){jump(day+1,true);fraction=f}
   else if(brain==='local'&&step()<120)fraction=1
   else {pause();autowait=brain==='sol'}
  }
 }
 last=t
 if(t-painted>(active?29:110)){
  map.draw(t,active?fraction:.5);painted=t
 }
 requestAnimationFrame(loop)
}
async function main(){
 loading(true)
 const [g,cities,study,original,geo]=await Promise.all([get('/atlas-land.json'),get('/atlas-towns.json'),get('/results/economy-study.json'),project('sol',42,homes),get('/region-economy.json')])
 towns=cities;report=study;live=base=original;regions=geo
 towns.forEach((v,i)=>v.region=regions.towns[i])
 map=new AtlasMap($('scene'),g,towns,selectTown)
 events();render();map.fit();setLayer('terrain');map.draw(0,.5);loading(false)
 requestAnimationFrame(loop)
 setInterval(watch,5500)
 if(location.hash==='#play')$('play').click()
 if(location.hash==='#local')start('local',1,defaults,42,true)
}
main().catch(failure)
