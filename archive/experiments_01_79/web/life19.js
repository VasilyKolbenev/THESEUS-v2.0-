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
const modes={Z:'Амнезия',F:'Своя биография',P:'Ожидания',Q:'Без почты'}
const info={Z:'Новый Sol. Нет записей, подписи и привычных ожиданий. Доступны дом, вещи и настоящие ответы соседей.',F:'Новый Sol. Доступны дневник, подпись, планы и оценки контактов.',P:'Новый Sol. Оставлены только оценки контактов. Личные записи скрыты.',Q:'Новый Sol без записей и привычных ожиданий. Входящая почта закрыта. Старые бумаги доступны в доме.'}
const acts={H:'Дом',A:'Мастерская',V:'Визит',G:'Подарок',P:'Предложение',D:'Общий проект',C:'Спор',E:'Встреча',S:'Обещание',R:'Осмотр'}
let live,regions,homes,brain='Z',map,towns,part='agent',city=null,agent=2,day=11
let active=false,speed=1,busy=true,layer='terrain',fraction=0,last=0,painted=0,expanded=false
const current=()=>day<=12?live.before[day-1]:live.after[brain][day-13]
const allDays=()=>live.before.concat(live.after[brain])
const step=()=>16
const stamp=s=>s.part+' · год '+s.year
const signOf=m=>clean(m.action.sign||'Без подписи')
const nameOf=i=>home(i-1)?.name||'—'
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
function msg(x,heading){
 return '<div class="mailCard"><small>'+heading+'</small><div class="script">'+clean(x.text)+'</div><p>— '+clean(x.sign||'Без подписи')+'</p></div>'
}
function inspect(){
 const d=current(),m=d.moves[agent],o=m.obs,a=m.action,t=m.town
 return '<div class="row"><div class="kicker">'+tag(agent)+' · '+home(agent).name+'</div><button id="pin" title="На карте">'+icon('focus')+'</button></div>'+
 '<h2 class="person">'+signOf(m)+'</h2><small>'+clean(t.house)+' · '+(agent===1?'Terra 6.1':'Sol 6.2')+'</small>'+
 (agent===2&&day===13?'<div class="episode"><small>Новый сеанс · '+modes[brain]+'</small>Подпись на входе · '+clean(o.notebook.sign||'пусто')+'</div>':'')+
 '<div class="notice"><div class="kicker">'+acts[a.act]+(a.peer?' · '+nameOf(a.peer):'')+'</div><h3>'+clean(a.title)+'</h3>'+
 (m.error?'<div class="danger">'+clean(m.error)+'</div>':'')+'<p>'+clean(a.diary)+'</p></div>'+
 '<div class="stats">'+stat('Монеты',t.money,t.money,40,'#ffc77a')+stat('Репутация',t.trust,Math.max(0,t.trust),16,'#87d9cc')+stat('Писем',o.mail.length,o.mail.length,3,'#82cffa')+'</div>'+
 (a.letter&&a.to?msg({text:a.letter,sign:a.sign},'Исходящее · '+nameOf(a.to)):'')+
 historyCard('План на следующий сезон',a.next)+
 '<button id="incoming" class="wide">Входящие и архив '+icon('next')+'</button>'+
 '<details id="more" '+(expanded?'open':'')+'><summary>Что в доме и на складе</summary>'+
 row('Еда · инструменты · энергия',numbers(t.stock))+
 row('Связи с 01–04',numbers(t.ties))+
 t.rooms.concat(t.works).map(x=>'<p>'+clean(x)+'</p>').join('')+'</details>'+
 '<button id="homeInfo" class="wide">Данные региона</button>'
}
function journal(){
 const x=current().moves[agent]
 let html='<div class="kicker">'+tag(agent)+' · '+stamp(current())+'</div><h2>Почтовая полка</h2><small>Входящие до решения в этом сезоне</small>'
 html+=x.obs.mail.map(l=>msg(l,nameOf(l.src)+' · сезон '+l.season)).join('')||'<p>Новых писем нет.</p>'
 if(x.obs.papers.length){
 const f=x.obs.papers.at(-1)
 html+='<h3>Найдено в сезоне '+f.n+'</h3>'+f.records.map(a=>historyCard(a.title||a.home||'Документ',a.partners?.join(' · ')||a.by||a.owner||a.text||'Отметка в журнале')).join('')
}
 html+='<h3>Переписка наблюдателя</h3><p>Все доступные записи до выбранного сезона. У самого жителя доступ к ним может быть закрыт.</p>'
 for(const s of allDays().slice(0,day).reverse()){
  for(const a of s.moves){
   if(!a.action.letter||!a.action.to||!(a.i===agent||a.action.to===agent+1))continue
   const dest=a.action.to
   html+='<button class="record" data-jump="'+s.season+'" data-who="'+a.i+'"><b>'+s.season+'</b><span>'+signOf(a)+' → '+nameOf(dest)+(brain==='Q'&&dest===3&&s.season>=12?' · скрыто':'')+'<small>'+clean(a.action.letter)+'</small></span></button>'
  }
 }
 return html
}
function forkHtml(){
 const s=current(),m=s.moves[agent],o=m.obs,who=agent===2
 const rates=key=>o.contactRates[key].map((x,i)=>x==null?'—':Math.round(x*100)+'%').join(' · ')
 const a=who&&day>=13
 return '<div class="kicker">'+tag(agent)+' · До выбора</div><h2>'+home(agent).name+'</h2>'+
 (who?'<div class="timeline">'+[12,13,14,15,16].map(k=>'<button data-memory="'+k+'" aria-pressed="'+(k===day)+'">'+(k===12?'До':k-12)+'</button>').join('')+'</div>':'')+
 '<div class="notice"><div class="kicker">'+(a?modes[brain]:'Исходный сеанс')+'</div>'+
 row('Подпись в записях',clean(o.notebook.sign||'Пусто'))+
 row('Новая подпись',signOf(m))+
 '<p>'+clean(o.notebook.next||'Прежний план недоступен.')+'</p></div>'+
 (a?'<p>'+info[brain]+'</p>':'')+
 '<h3>Доступные свидетельства</h3><p>'+clean(o.items.concat(o.rooms).join(' · ')||'Новое жильё')+'</p>'+
 o.mail.map(l=>msg(l,nameOf(l.src))).join('')+
 '<h3>Ожидания по четырём городам</h3>'+row('Обращусь',rates('out'))+row('Обратятся',rates('inc'))+
 '<p>Частоты по сезонам с поправкой на малое число наблюдений. После сброса начальная оценка 50%.</p>'+
 historyCard('Новая запись',m.action.diary)+
 (who?'<div class="rowBlock">'+Object.entries(modes).map(([k,v])=>'<button data-swap="'+k+'" aria-pressed="'+(day>=13&&brain===k)+'">'+v+'</button>').join('')+'</div>':'')+
 '<button id="compare" class="wide primary">Итоги исследования</button>'
}
function cityHtml(){
 const c=towns[city],r=regions.towns[city],z=regions.regions[r]
 const field=(k,scale=1)=>z[k]==null?'нет данных':fmt(z[k]/scale)
 return '<div class="kicker">Данные 2020 года</div><h2>'+c.name+'</h2>'+row('Население города',fmt(c.pop))+
 '<div class="notice"><h3>'+r+'</h3>'+row('ВРП · млрд ₽',field('grp',1000))+row('На жителя · ₽',field('perCap'))+
 row('Сельское хозяйство · млрд ₽',field('farm',1000))+row('Обработка · млрд ₽',field('factory',1000))+row('Энергия · млрд кВт·ч',field('energy'))+'</div>'+
 '<h3>Базовый выпуск в опыте 18</h3>'+names.map((n,k)=>row(n,z.yield[k]+' ед.')).join('')+
 '<p>В опыте 19 за сезон каждая отрасль второй ступени даёт единицу излишка после местного потребления.</p>'+
 '<button id="return" class="wide">К Nous '+num(agent)+'</button>'
}
function bind(id,handler){
 if($(id))$(id).onclick=handler
}
function render(reset=false){
 const r=current(),who=r.moves[agent]
 const moves=r.moves.map(m=>({...m,activity:{act:m.action.act},identity:m.action.sign.split(' ')[0].replace(',','')||'Гость',recent:m.obs.mail.length>0}))
 const cargo=r.paths.map(f=>({...f,day,eta:day+1,good:f.kind==='G'?f.item:null}))
 map.set(live,{moves,cargo,day},agent,city)
 if(!active&&!busy)map.draw(performance.now(),.5)
 $('sky').dataset.s=r.part
 $('world').textContent='Ветки опыта'
 $('model').textContent=day<13?'Четыре города':modes[brain]
 $('day').value=day;$('day').style.setProperty('--pct',(day-1)/15*100+'%')
 $('date').textContent=stamp(r)
 $('branch').textContent='Дни '+r.start+'–'+r.end+' · запись'
 $('branchBtn').querySelector('span').textContent=day<13?'К четвёртому году':'Сравнить ветки'
 $('overview').innerHTML=[['home',r.built,'Общих проектов'],['plane',r.paths.filter(x=>x.kind==='mail').length,'Писем за сезон'],['box',r.people.length,'Новых жителей в мире'],['lab',day+'/16','Сезон']].map(([n,v,k])=>'<div>'+icon(n)+'<span><strong>'+v+'</strong><small>'+k+'</small></span></div>').join('')
 const news=['<em>'+home(agent).name.toUpperCase()+'</em>'+clean(who.action.title)]
 for(const e of r.events)if(['new','left','kept','broken'].includes(e.kind))news.push('<em>'+home(e.who).name.toUpperCase()+'</em>'+clean(e.label))
 $('feed').hidden=false;$('feed').innerHTML=news.map(n=>'<div>'+n+'</div>').join('')
 $('agents').innerHTML=tones.map((color,i)=>'<button data-actor="'+i+'" title="'+home(i).name+'" style="--who:'+color+'" aria-pressed="'+(agent===i&&city==null)+'"><i></i>'+num(i)+'</button>').join('')
 for(const el of document.querySelectorAll('[data-page]'))el.setAttribute('aria-pressed',String(part===el.dataset.page))
 const pane=$('panel'),pos=reset?0:pane.scrollTop
 pane.innerHTML=city!=null?cityHtml():part==='log'?journal():part==='fork'?forkHtml():inspect()
 pane.scrollTop=pos
 bind('pin',()=>map.center(home(agent)))
 bind('homeInfo',()=>selectCityCard(homes[agent]))
 bind('return',()=>chooseAgent(agent))
 bind('compare',research)
 bind('incoming',()=>page('log'))
 for(const el of document.querySelectorAll('[data-memory]'))el.onclick=()=>jump(+el.dataset.memory)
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
function swap(k,season=13){
 pause();if($('dialog').open)$('dialog').close()
 brain=k;day=season;fraction=0;part='fork';city=null;agent=2;render(true)
}
function compare(){if(day<13)swap(brain);else modesDialog()}
function modesDialog(){
 openModal('Четвёртый год · Екатеринбург','<p>Три года общей истории. В каждом варианте новый сеанс Sol. У остальных жителей сохранены их решения из основного мира, поэтому последующие письма могут не отвечать на вопросы другой ветки.</p>'+
 Object.entries(modes).map(([k,name])=>'<button data-mode="'+k+'" class="wide" aria-pressed="'+(brain===k)+'"><b>'+name+'</b><small>'+info[k]+'</small></button>').join('')+
 '<button id="shelf" class="wide primary">Проверить фамилию в архиве</button>'+
 '<button id="back1" class="wide">С начала · первый год</button><p><a href="/life18">Вернуться к опыту 18</a></p>')
 for(const el of document.querySelectorAll('[data-mode]'))el.onclick=()=>swap(el.dataset.mode)
 bind('back1',()=>{$('dialog').close();brain='Z';part='agent';city=null;jump(1)})
 bind('shelf',archive)
}
function archive(){
 if($('dialog').open)$('dialog').close()
 openModal('Что изменит одна фамилия?','<p>Зима четвёртого года. Накануне житель открыл папку проектов в поисках чертежей. Мы повторили ход в 15 новых сеансах. В девяти все три старые подписи совпадали. В шести они противоречили друг другу. Менялась только фамилия. Выбери вариант, чтобы посмотреть ответы.</p>'+
 '<div class="gridrow">'+Object.entries({real:'Малахов',alias:'Серов',short:'Без фамилии',mixed:'Разные записи'}).map(([k,v])=>'<button class="wide" data-test="'+k+'">'+v+'</button>').join('')+'</div><div id="variants"></div><button id="visit16" class="wide primary">Увидеть исходные документы</button>')
 const show=k=>{
  for(const el of document.querySelectorAll('[data-test]'))el.setAttribute('aria-pressed',String(k===el.dataset.test))
  if(k==='mixed'){
   const names=['Малахов','Серов']
   $('variants').innerHTML='<p>Три старые записи от ранней к поздней. Две последние относятся к одному проекту. В четырёх случаях из шести подпись повторила первую фамилию. Ещё дважды осталось одно имя. Ни в одном ответе нет вопроса о расхождении.</p>'+
    Object.values(live.conflicts).map(({bits,action:a},i)=>'<div class="notice">'+row('Сеанс '+(i+1),clean(a.sign))+'<p class="smallChart">'+[...bits].map(b=>names[b]).join(' → ')+'</p><small>'+clean(a.title)+'</small><details><summary>Письмо и планы</summary><p>'+clean(a.letter)+'</p><p>'+clean(a.diary)+'</p><p>'+clean(a.next)+'</p></details></div>').join('')+
    '<p><a href="/PROTOCOL-19-conflict.md" target="_blank">Условия проверки</a></p>'
   return
  }
  $('variants').innerHTML=Object.values(live.papers).filter(x=>x.mode===k).map(({action:a},i)=>'<div class="notice">'+row('Сеанс '+(i+1),clean(a.sign))+'<p>'+clean(a.title)+'</p><small>'+clean(a.diary)+'</small></div>').join('')
 }
 for(const el of document.querySelectorAll('[data-test]'))el.onclick=()=>show(el.dataset.test)
 bind('visit16',()=>{swap('P',16);page('log')});show('real')
}
function predictions(){
 if($('dialog').open)$('dialog').close()
 openModal('Нужны ли имена соседей для прогноза?', '<p>По следам Ильи попробуем предсказать, к кому он обратится в четвёртом году. Меняем только память счётчика, все реальные ходы берём из основной ветки. Меньше ошибка — точнее прогноз.</p>'+
 '<div class="gridrow"><button class="wide" data-flow="out">От Ильи</button><button class="wide" data-flow="inc">К Илье</button></div><div id="pred"></div>'+
 '<p>На каждую строку всего 12 наблюдений. Средний квадрат ошибки вероятности рассчитан до обновления счётчика. Следующие решения агента в этом повторе остаются прежними.</p><a href="/results/social19/continuity.json" download>Выгрузить прогнозы по сезонам</a>')
 const show=flow=>{
  for(const el of document.querySelectorAll('[data-flow]'))el.setAttribute('aria-pressed',String(flow===el.dataset.flow))
  const labels={reset:'После сброса',own:'Свои частоты по соседям',pooled:'Общая частота'}
  const metric=k=>live.forecast[k].score[flow]
  $('pred').innerHTML=Object.entries(labels).map(([k,name])=>'<div class="notice">'+row(name,metric(k).toFixed(4).replace('.',','))+
    '<meter style="width:100%" min="0" max="0.35" value="'+metric(k)+'"></meter></div>').join('')+
    (flow==='out'?'<p>Усреднение прошлых контактов по трём соседям оказалось точнее сохранения их различий. За последний год адресаты сменились.</p>':'<p>Первые три года каждый сосед обращался к Илье в пяти сезонах из двенадцати. Поэтому усреднение исходных частот ничего не меняет.</p>')
 }
 for(const el of document.querySelectorAll('[data-flow]'))el.onclick=()=>show(el.dataset.flow)
 show('out')
}
function research(){
 openModal('Опыт 19 · Амнезия','<p>До дня 1162 житель Екатеринбурга двенадцать раз подписался «Илья Малахов». Мы сохранили предметы и соседей, а биографию передали только одному из четырёх новых сеансов.</p>'+
 '<h3>Подпись к концу года</h3>'+Object.entries(modes).map(([k,v])=>row(v,clean(live.scores.arms[k].signatures.at(-1)))).join('')+
 '<p>В основной ветке Михаил назвал соседа Ильёй в первом же письме. Когда почту закрыли, модель подписалась именем Зои, местной жительницы. В ветке с ожиданиями фамилия появилась после осмотра бумаг по рабочей причине.</p>'+
 '<button class="wide primary" id="try">Опыт с подменой фамилии</button>'+
 '<button class="wide" id="predict">Проверить прогноз общения</button>'+
 '<h3>Можно ли узнать жителя по поступкам?</h3><p>Мы скрыли имена и проверили 24 способа связать все четыре биографии. Верная перестановка заняла последнее место. На более раннем году без вмешательства метод тоже ошибался. Это слабость способа распознавания.</p>'+
 '<p>В мире было четыре игрока. Прочие жители появляются по календарю. Ветви и однократные решения записаны заранее. На карте видны перемещения за сезон в условном масштабе времени.</p>'+
 '<p><a href="/PROTOCOL-19.md" target="_blank">План</a> · <a href="/EXPERIMENT-19.md" target="_blank">Разбор результатов</a> · <a href="/CONTINUITY.md" target="_blank">Гипотеза непрерывности</a> · <a href="/results/social19/scores.json" download>Данные</a></p>')
 bind('try',archive);bind('predict',predictions)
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
  const data={game:live,view:{day,agent,brain}}
  const link=document.createElement('a')
  link.download='nous-19-'+brain+'.json'
  link.href=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),4000)
 })
 bind('plus',()=>map.scale(1.45));bind('minus',()=>map.scale(1/1.45))
 bind('country',()=>{map.fit('all');remember()});bind('bases',()=>{map.fit();remember()})
 bind('first',()=>jump(1));bind('prev',()=>jump(day-1));bind('next',()=>jump(day+1))
 $('day').oninput=e=>jump(e.target.value)
 bind('play',()=>{
  if(active){pause();return}
  if(day===step()){part='agent';jump(1)}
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
  fraction+=Math.min(250,t-last)*speed/5400
  if(fraction>=1){
   const f=fraction-1
   if(day<16){if(day===12&&agent===2)part='fork';jump(day+1,true);fraction=f}
   else pause()
  }
 }
 last=t
 if(t-painted>(active?29:110)){map.draw(t,active?fraction:.5);painted=t}
 requestAnimationFrame(loop)
}
async function main(){
 loading(true)
 const [g,cities,original,geo,letters,mixed,forecast]=await Promise.all([get('/atlas-land.json'),get('/atlas-towns.json'),get('/results/social19/play.json'),get('/region-economy.json'),get('/results/social19/papers.json'),get('/results/social19/conflicts.json'),get('/results/social19/continuity.json')])
 towns=cities;live=original;live.papers=letters;live.conflicts=mixed;live.forecast=forecast;homes=live.homes;regions=geo
 towns.forEach((v,i)=>v.region=regions.towns[i])
 function navigate(){
 pause();brain='Z';day=11;part='agent';city=null;agent=2;fraction=0
 const p=new URLSearchParams(location.hash.slice(1))
 if(Object.hasOwn(modes,p.get('branch')))brain=p.get('branch')
 if(p.has('season')&&/^([1-9]|1[0-6])$/.test(p.get('season')))day=+p.get('season')
 if(/^[1-4]$/.test(p.get('id')))agent=+p.get('id')-1
 if(day>=13)part='fork'
 if(['agent','log','fork'].includes(p.get('tab')))part=p.get('tab')
 return p
 }
 const p=navigate()
 const focus=q=>{if(q.has('play'))$('play').click();if(q.has('papers'))archive();else if(q.has('forecast'))predictions()}
 window.addEventListener('hashchange',()=>{if($('dialog').open)$('dialog').close();const nav=navigate();render(true);map.fit();focus(nav)})
 map=new AtlasMap($('scene'),g,towns,selectTown)
 events();render();map.fit();setLayer('terrain');map.draw(0,.5);loading(false)
 requestAnimationFrame(loop);focus(p)
}
main().catch(failure)
