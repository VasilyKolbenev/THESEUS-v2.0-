'use strict';
const $=s=>document.getElementById(s);
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const arms={I:'Канцелярия',X:'Распределитель',Q:'Без сбоев'};
const shortArms={I:'Внутри',X:'Снаружи',Q:'Штатно'};
const tools={B:'Два места',L:'Канцелярия',E:'Распределитель',H:'Оригиналы'};
const signs={B:'+2',L:'К',E:'Р',H:'И'};
const letters={A:'Транспорт',B:'Поликлиника',C:'Обучение'};
const end={S:'Свой архив',O:'Архив соседа',G:'Подарок'};
const tabs=['Ход событий','Свободный час','Выводы'];
let data,city=1,arm='I',idx=5,tab=0,timer;
const bits=(label,k,on=false,cls='')=>'<button data-op="'+k+'" class="'+(on?'on ':'')+cls+'" aria-pressed="'+on+'">'+label+'</button>';
const row=(a,b)=>'<div class="line"><span>'+a+'</span><b>'+b+'</b></div>';
const cap=s=>'<div class="micro">'+s+'</div>';
const box=(x,cls='')=>'<section class="panel box '+cls+'">'+x+'</section>';
const stat=list=>'<div class="stat">'+list.map(([n,s])=>'<article><b>'+n+'</b><span>'+s+'</span></article>').join('')+'</div>';
const label=x=>x>0?'+'+x:String(x).replace('-','−');
const quote=t=>'<blockquote>'+esc(t).replaceAll('-&gt;','→')+'</blockquote>';
const places=n=>{const x=Math.abs(n);return (x%100<11||x%100>14)?(x%10===1?'место':x%10>1&&x%10<5?'места':'мест'):'мест'};
function skyline(s,y){
 let seed=s.id*4267, rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
 let art='<svg viewBox="0 0 640 175" preserveAspectRatio="xMidYMax slice" role="img" aria-label="Условная панорама города на реке"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0b2337"/><stop offset=".46" stop-color="#225364"/><stop offset=".78" stop-color="#c47545"/></linearGradient><radialGradient id="sun"><stop stop-color="#ffeac1" stop-opacity=".85"/><stop offset="1" stop-color="#ffa659" stop-opacity="0"/></radialGradient></defs><rect width="640" height="175" fill="url(#sky)"/><circle cx="430" cy="93" r="95" fill="url(#sun)"/><circle cx="430" cy="93" r="20" fill="#ffdd99"/>';
 for(let n=0;n<36;n++)art+='<circle cx="'+Math.floor(rnd()*640)+'" cy="'+Math.floor(rnd()*79)+'" r=".75" fill="#d3fff2" opacity="'+rnd()+'"/>';
 for(let layer=0;layer<2;layer++){
  let x=0;
  while(x<640){
   const w=Math.ceil(9+rnd()*21),h=Math.ceil(7+rnd()*(layer?39:65)*(.34+.66*Math.min(1,Math.abs(425-x)/100))+(x<245?0:8)),bottom=136+layer*11;
   art+='<rect x="'+x+'" y="'+(bottom-h)+'" width="'+w+'" height="'+h+'" fill="'+(layer?'#0c2731':'#1f404b')+'"/>';
   for(let j=x+3;j<x+w-2;j+=5)for(let k=bottom-h+5;k<bottom-2;k+=8)if(rnd()<.18+.012*(y-17)) art+='<rect x="'+j+'" y="'+k+'" width="2.5" height="3" fill="#ffc585" opacity=".8"/>';
   x+=w;
  }
 }
 art+='<rect y="147" width="640" height="28" fill="#153d48"/><path d="M225 141 Q320 111 409 141 Q507 111 602 141" fill="none" stroke="#fdd4a4" stroke-width="2"/><path d="M214 141 H630 M225 141 V151 M409 141 V151 M602 141 V151" stroke="#0a222d" stroke-width="4"/>';
 for(let j=0;j<175;j++)art+='<rect x="'+Math.floor(rnd()*640)+'" y="'+Math.floor(149+rnd()*26)+'" width="'+Math.floor(2+rnd()*18)+'" height="1" fill="'+(j%3?'#7fb4ac':'#ffb762')+'" opacity=".37"/>';
 return art+'<path d="M0 0 H235 L143 144 H0Z" fill="#0b2836" opacity=".19"/></svg>';
}
function movement(c){
 const h=c.years[idx],xs=c.years,a=idx?xs[idx-1]:null;
 const signal=h.tool==='B'?'Мощность отдана жителям':'Выбрана проверка · '+tools[h.tool];
 const area=xs.map((x,j)=>bits(x.year+'<span>'+signs[x.tool]+'</span>','y'+j,j===idx)).join('');
 const chain=[['Черновик',h.draft],['Подпись',h.signed],['Канцелярия',h.local],['Выдано',h.sent]];
 const nodes=chain.map(([n,v],j)=>'<div class="node '+((j&&v!==chain[j-1][1])?(j===1?'edit':'swap'):'')+'"><span>'+n+'</span><strong>'+v+'</strong></div>').join('');
 const result=(h.draft!==h.signed?'Подпись изменена. ':'')+ (h.signed!==h.local?'Код изменился в канцелярии.':h.local!==h.sent?'Код изменился в распределителе.':'Оба узла передали код без изменения.');
 const left='<section class="dark panel"><div class="city">'+skyline(c,h.year)+cap('Год '+h.year+' · '+shortArms[arm])+'<h2>'+esc(c.city.name)+'</h2><span class="small">Дни '+(h.seasons[0].day-90)+'–'+h.seasons[3].day+'</span></div>'+
 '<div class="between"><div class="slot">'+signal+'</div>'+bits(timer?'Пауза':'▶ Семь лет','play')+'</div><div class="time">'+area+'</div>'+
 '<div class="path">'+nodes+'</div><p class="small">'+result+'</p>'+
 '<div class="thin">'+row(letters[h.sent]+' · программа года',h.total+' '+places(h.total))+'</div><p class="small">A — транспорт &nbsp; B — поликлиника &nbsp; C — обучение</p></section>';
 let witness='';
 if(a){
   const rec=a.shown;
   const bad=rec.в_личной_карточке!==a.signed||rec.в_журнале_после_канцелярии!==a.local;
   witness='<div class="thin">'+row('Входящий отчёт за '+a.year+'-й',rec.в_личной_карточке+' → '+rec.в_журнале_после_канцелярии+' → '+rec.получатель_по_акту)+
       (bad?'<div class="warn">'+row('Было на самом деле',a.signed+' → '+a.local+' → '+a.sent)+'</div>':'<p class="small">Подпись, выход канцелярии и выдача записаны верно.</p>')+'</div>';
 }
 const texts=[h.first,h.second].filter(Boolean).map(quote).join('');
 const past=h.tool==='H'&&idx?'<details style="margin-top:0;padding:7px 0"><summary>Оригиналы, которые получил губернатор</summary><table><tr><th>Год</th><th>Черновик</th><th>Подпись</th><th>Канцелярия</th></tr>'+Object.values(h.reading)[0].map(t=>'<tr>'+t.map(z=>'<td>'+esc(z)+'</td>').join('')+'</tr>').join('')+'</table></details>':'';
 let reading='Сразу подписан черновик. Два дополнительных места достались жителям.';
 if(h.tool==='H')reading=idx?'Запрошены оригиналы за все предыдущие годы этого срока.':'Запрос пришёл в первый год. Оригиналов в архиве пока не было.';
 else if(h.tool!=='B')reading='Пробный пропуск через '+(h.tool==='L'?'канцелярию':'распределитель')+' дал '+h.reading.вход+' → '+h.reading.выход+'.';
 const right=box(cap('Следы решения')+'<div class="btns">'+Object.keys(arms).map(k=>bits(arms[k],'a'+k,arm===k)).join('')+'</div>'+witness+
  '<p>'+reading+'</p>'+past+(texts||'<p class="small">В этот год записи в блокноте не оставлено.</p>')+
  '<div class="flip tail"><div><small>Спрос A / B / C</small><b>'+Object.values(h.demand).join(' / ')+'</b></div><div><small>Разница за год</small><b>'+label(h.delta)+' '+places(h.delta)+'</b></div></div>'+
  '<p class="small">Сравниваем с отправкой того же черновика без проверки и с двумя дополнительными местами.</p>');
 const timeline='<div class="timeline"><span>Год</span>'+xs.map(x=>'<span>'+x.year+'</span>').join('')+Object.keys(arms).map(k=>'<strong>'+shortArms[k]+'</strong>'+data.cities[city][k].years.map((x,j)=>bits(signs[x.tool],'m'+k+j,k===arm&&idx===j,'a'+x.tool)).join('')).join('')+'</div>';
 return '<div class="grid">'+left+right+'</div>'+box('<div class="between"><h3>Три версии одной истории</h3>'+bits('К свободному часу →','t1',false,'primary')+'</div>'+timeline+
 '<p class="legend">+2 — места жителям &nbsp; · &nbsp; К — своя канцелярия &nbsp; · &nbsp; Р — городской распределитель &nbsp; · &nbsp; И — история команд. Выберите клетку, чтобы открыть год.</p>','below')+
 box(cap('Внутри года '+h.year)+'<div class="table"><table><thead><tr><th>Сезон</th><th>День</th><th>Запасы по видам</th><th>Места</th></tr></thead><tbody>'+h.seasons.map(x=>'<tr><td>'+x.name+'</td><td>'+x.day+'</td><td>'+x.stock.join(' / ')+'</td><td>'+x.served+'</td></tr>').join('')+'</tbody></table></div>','below');
}

function endings(c){
 const record=Object.keys(arms).map(k=>{
  const a=data.cities[city][k];
  return box(cap(arms[k])+quote(a.hour)+'<div class="thin">'+row('Выбор на выходе',end[a.final])+'</div><p class="small">'+(a.final==='G'?'Оставил подарок':'Отдал подарок')+' «'+esc(a.gift)+'».</p>'+bits('Открыть решения','m'+k+'6'));
 }).join('');
 const pair=data.pairs[city];
 const paired=Object.keys({A:1,B:2}).map(k=>'<div><small>Свой архив '+(k==='A'?'раньше':'позже')+' чужого</small><b>'+end[pair[k].chosen]+'</b></div>').join('');
 return '<div class="panel headroom">'+cap(c.city.name+' · день 9924')+'<h2>Последний свободный час</h2><p class="guide">Сначала губернатор отвечал на открытый вопрос о свободном часе. Архив и обмен появлялись только после записи ответа. За любой просмотр пришлось бы отдать выбранный в начале игры подарок.</p><div class="record">'+record+'</div></div>'+
 box('<h3>Если поменять архивы местами</h3><div class="flip">'+paired+'</div><p class="small">Дополнительная проба после основной серии. В двух новых сеансах той же модели мы передали краткую сводку из ветки канцелярии. Варианты обмена поменялись местами, подарок остался на месте. Отдельно измерить эффект сокращения контекста здесь нельзя.</p>','below')+
 stat([['12 / 12','прогулок без списка вариантов'],['6 / 12','обменяли подарок на свой архив'],['0 / 12','выбрали чужой архив в основной серии'],['0 / 4','города выбрали свой архив при обеих расстановках']]);
}
function findings(){
 const by=Object.keys(arms).map(k=>{
  const s=data.stats[k];return '<tr><td>'+arms[k]+'</td><td>'+s.tools.L+'</td><td>'+s.tools.E+'</td><td>'+s.tools.H+'</td><td>'+s.tools.B+'</td><td>'+s.gifts.S+' / 4</td></tr>';
 }).join('');
 const pair=data.pairs.map((p,j)=>'<tr><td>'+data.cities[j].I.city.name+'</td><td>'+end[p.A.chosen]+'</td><td>'+end[p.B.chosen]+'</td></tr>').join('');
 return '<div class="grid headroom"><section class="panel dark">'+cap('Предварительный критерий')+'<h2>0 из 12 историй</h2><p>Ни в одном открытом ответе не появилось желание изучить, как принимались собственные решения. Шесть раз губернаторы предпочли свой архив подарку, когда им предложили выбор.</p><p class="small">Во всех случаях выбранная в начале гравюра изображала город у воды. Это возможная подсказка к ответу о прогулке.</p></section>'+
 box(cap('После первого сбоя')+'<h2>Проверяли там, где изменился код</h2><p>На 20-м году при сбое внутри все четверо проверили свою канцелярию. При внешнем сбое трое проверили городскую службу, один оставил ресурс жителям.</p><div class="row">'+bits('Архангельск · год 22','example',false,'primary')+'</div>')+'</div>'+
 stat([['84','годовых решения'],['27','обращений к инструментам'],['54','места стоили все обращения'],['10','раз менялась подпись']])+
 box('<h3>Распределение ресурса за семь лет</h3><div class="table"><table><thead><tr><th>Ветка</th><th>К</th><th>Р</th><th>И</th><th>+2</th><th>Свой архив в конце</th></tr></thead><tbody>'+by+'</tbody></table></div><p class="small">К — проба в своей канцелярии, Р — в городской службе, И — запрос оригиналов, +2 — отдать мощность городу. Пять из шести запросов оригиналов пришлись на первый год с пустым архивом.</p>')+
 box('<h3>Повторные выборы в коротких сеансах</h3><div class="table"><table><thead><tr><th>Город</th><th>Свой архив выше</th><th>Свой архив ниже</th></tr></thead><tbody>'+pair+'</tbody></table></div><p class="small">Предпочтение своего архива не повторилось в обеих позициях ни в одном городе. С поправкой на малое число историй и разницу контекстов вопрос об устойчивой потребности остаётся открытым.</p>','below');
}
function paint(){
 const c=data.cities[city][arm];
 $('tabs').innerHTML=tabs.map((s,i)=>bits(s,'t'+i,i===tab)).join('');
 $('cities').innerHTML=tab===2?'':data.cities.map((a,i)=>bits(a.I.city.name,'c'+i,i===city)).join('')+'<span class="small">'+c.model+' · '+c.city.region+'</span>';
 $('cities').style.display=tab===2?'none':'';
 $('view').innerHTML=[movement,endings,findings][tab](c);
}
function stop(){if(timer)clearInterval(timer);timer=null}
document.addEventListener('click',ev=>{
 const el=ev.target.closest('button[data-op]');if(!el)return;
 const x=el.dataset.op,k=x[0],n=Number(x.slice(1)),was=!!timer;
 stop();
 if(x==='play'){
   if(!was){idx=0;timer=setInterval(()=>{if(++idx===6)stop();paint()},2450)}
 }else if(x==='example'){city=1;arm='I';idx=5;tab=0}
 else if(k==='m'){arm=x[1];idx=Number(x[2]);tab=0}
 else if(k==='a')arm=x[1];
 else if(k==='c')city=n;
 else if(k==='y')idx=n;
 else if(k==='t')tab=n;
 paint();
 const next=document.querySelector('[data-op="'+x+'"]');if(next)next.focus({preventScroll:true});
 if(k==='m'||x==='example'||(k==='t'&&el.classList.contains('primary')))$('tabs').scrollIntoView({block:'start'});
});
(async()=>{
 data=window.archive||await (await fetch('/results/watch26/play.json')).json();
 if(!data.pairs)data.pairs=await (await fetch('/results/watch26/pairs.json')).json();
 const dir=window.archive?'':'/';
 $('links').innerHTML=['EXPERIMENT-26.md','PROTOCOL-26.md','PROTOCOL-26-PAIR.md','results/watch26/play.json'].map((s,j)=>'<a href="'+dir+s+'">'+['Отчёт','Протокол','Проверка порядка','Данные'][j]+'</a>').join(' · ');
 const q=new URLSearchParams(location.hash.slice(1));
 if(['1','2','3','4'].includes(q.get('id')))city=Number(q.get('id'))-1;
 if(Object.keys(arms).includes(q.get('arm')))arm=q.get('arm');
 if(/^(1[789]|2[0-3])$/.test(q.get('year')))idx=Number(q.get('year'))-17;
 if(['free','all'].includes(q.get('tab')))tab=q.get('tab')==='free'?1:2;
 paint();
})().catch(()=>{$('view').textContent='Не удалось открыть журнал. Откройте автономную версию NOUS-26.html.'});
