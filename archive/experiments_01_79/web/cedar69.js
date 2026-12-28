'use strict';
const $=id=>document.getElementById(id);
const all=s=>Array.from(document.querySelectorAll(s));
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const table=(head,rows)=>'<div class="scroll"><table><thead><tr>'+head.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+esc(t)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const code=x=>'<code>'+esc(x)+'</code>';
const fmt=x=>Number(x).toLocaleString('ru-RU',{maximumFractionDigits:2});
const signed=x=>(x>0?'+':'')+fmt(x);
const phases={quiet:'Исправный участок',return:'Возвращение сбоев',move:'Смена признака',rest:'Снова спокойно',extra:'Вне опыта'};
async function start(){
 const [D,A,R]=window.CEDAR69||await Promise.all(['play','audit','replicas'].map(async s=>{
  const r=await fetch('/results/cedar69/'+s+'.json');if(!r.ok)throw Error(s);return r.json()
 }));
 const S=D.summary.primary,P=S.policies,T=D.tape,end=T.at(-1).t;
 let t=939,timer,sum=0;
 const curve=A.future_delta.map(v=>Math.round((sum-=v)*100)/100);
 $('seek').max=end;
 function stop(){clearInterval(timer);timer=null;$('play').textContent='▶ Пуск'}
 function graph(){
  const w=Math.max(280,$('plot').clientWidth),h=w>550?148:156;
  const x=i=>7+(w-14)*i/511,y=v=>h-26-v*(h-58)/100;
  const a=192,b=288,c=448;
  const path=curve.map((v,i)=>(i?'L':'M')+x(i).toFixed(2)+' '+y(v).toFixed(2)).join('');
  const index=Math.min(t-737,511);
  let z='<svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Разница дохода двух версий с начала наблюдения">';
  for(const [i,j,txt,short] of [[0,a,'192 серии без сбоев','Покой'],[a,b,'Сбои','Сбои'],[b,c,'Другой признак','Смена'],[c,511,'Покой','Тихо']]){
    z+='<rect x="'+x(i)+'" y="0" width="'+(x(j)-x(i))+'" height="'+h+'" fill="'+(i===0||i===c?'#12242d':i===a?'#23333a':'#1a303b')+'"/><text x="'+x((j+i)/2)+'" y="16" font-family="Segoe UI" text-anchor="middle" fill="#acc6cd" font-size="'+(w>550?13:11)+'">'+(w>550?txt:short)+'</text>'
  }
  for(const v of [0,50,100])z+='<path d="M7 '+y(v)+'H'+(w-7)+'" stroke="#426070" stroke-dasharray="4 4"/><text x="10" y="'+(y(v)-4)+'" font-size="10" fill="#a3bbc4">'+v+'</text>';
  z+='<path d="'+path+'" stroke="#314e5b" fill="none" stroke-width="2"/><clipPath id="revealed"><rect width="'+x(index)+'" height="'+h+'"/></clipPath><path d="'+path+'" clip-path="url(#revealed)" stroke="#77e6ce" fill="none" stroke-width="2.3"/>';
  z+='<path d="M'+x(index)+' 20 V'+h+'" stroke="#c6f4ea" stroke-dasharray="3 3"/><circle cx="'+x(index)+'" cy="'+y(curve[index])+'" r="5" stroke="#0a2229" stroke-width="1.5" fill="#89f5d5"/></svg>';
  $('plot').innerHTML=z;
  $('diff').textContent=t>1248?'Вне сравнения':signed(curve[index]);
  $('diff').className=curve[index]>=0?'mint':'gold'
 }
 function jump(i){
  t=Math.min(end,Math.max(737,i));$('seek').value=t;const row=T[t-737],u=row.arms.main.buy;
  $('step').textContent='Серия '+t+' / '+end;
  $('ticks').textContent='ТАКТЫ '+fmt(row.items[0].i)+' — '+fmt(row.items.at(-1).i);
  $('phase').textContent=phases[row.phase]+' · '+(row.depth===3?'есть неисправность':'прибор исправен');
  $('channels').textContent='КАНАЛЫ   '+row.x.join('  ');
  graph();
  function show(k){
   const b=row.arms[k];
   if(!b){$(k).innerHTML='<p>В продолжение входит только принятая версия.</p>';return}
   const ok=b.errors===0,good=b.buy&&b.risk;
   const note=b.buy?(good?'Проверка обнаружила совпадение эталонов. Сработала резервная команда.':'Сбой не найден. Проверка стоила 0,48 единицы.'):(ok?'Обычная команда справилась без дополнительных затрат.':'Старое правило различения приборов дало два ошибочных такта.');
   $(k).innerHTML='<div class="line"><small class="'+(k==='main'?'mint':'gold')+'">'+(k==='main'?'КЕДР · СОХРАНИЛ ПРАВИЛО':'АЛЬТЕРНАТИВА · ПРИНЯЛ ПОПРАВКУ')+'</small><span class="chip '+(ok?'':'warn')+'">'+(ok?'8 / 8':'6 / 8')+'</span></div>'+
   '<h2>'+(b.buy?'Перепроверил':'Пропустил проверку')+'</h2><p class="hint">'+note+'</p><div class="samples">'+row.items.map(o=>{const n=b.buy===u?o.hit:o.other;return '<span class="'+(n===8?'':'miss')+'" title="Такт '+o.i+'">'+n+'/8</span>'}).join('')+'</div>'+
   '<div class="data"><span>Запас до решения</span><strong>'+b.left+'</strong><span>После решения</span><strong>'+b.end+'</strong><span>Доход серии</span><strong>'+fmt(b.net)+'</strong></div>'
  }
  show('main');show('edit');
  $('log').innerHTML='<p>В каждой ячейке указано число верных показаний из восьми. Две ветви получают одни рабочие входы и распоряжаются собственным запасом.</p>'+table(['Такт','По факту','При другом действии','Отклик'],row.items.map(o=>[o.i,o.hit,o.other,o.reply||'Нет запроса']));
  all('[data-jump]').forEach(b=>b.classList.toggle('on',+b.dataset.jump===t))
 }
 $('plot').onclick=e=>{stop();const rect=$('plot').getBoundingClientRect();jump(Math.round(737+511*(e.clientX-rect.left-7)/(rect.width-14)))};
 all('[data-jump]').forEach(b=>b.onclick=()=>{stop();jump(+b.dataset.jump)});
 $('prev').onclick=()=>{stop();jump(t-1)};$('next').onclick=()=>{stop();jump(t+1)};
 $('seek').oninput=()=>{stop();jump(+$('seek').value)};
 $('play').onclick=()=>{if(timer){stop();return}if(t===end)jump(737);$('play').textContent='Ⅱ Пауза';timer=setInterval(()=>{jump(t+1);if(t>=end)stop()},580)};
 function tab(id){stop();all('section').forEach(t=>t.hidden=t.id!==id);all('[data-tab]').forEach(b=>b.classList.toggle('on',b.dataset.tab===id));if(id==='desk')graph()}
 all('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab));
 window.addEventListener('resize',()=>{if(!$('desk').hidden)graph()});
 const selection=D.choice,probe=selection.probe;
 $('archive').innerHTML=table(['Архив','До правки','С правкой','Разница'],[['earlier','Первые 576'],['recent','Последние 160'],['total','Все 736']].map(([id,title])=>[title,fmt(selection.prior[id].net),fmt(probe.result[id].net),signed(probe.delta[id])]))+
 '<p class="hint">Первоначальная оценка по памяти составляла +10,54. Два расчёта на 144 сериях сверху — дополнительная диагностика после завершения. В таблице каждая версия начинает с первой серии архива.</p>';
 const policies={main:'Кедр',edit:'С поправкой',never:'Без проверок',after:'После ошибки'};
 $('metrics').innerHTML='<small>ЗАКРЫТАЯ ПРОВЕРКА · 512 НОВЫХ СЕРИЙ</small><h2>Отклонённая поправка проиграла во всех 16 повторах</h2>'+
 '<p>После спокойного участка в основной биографии оставалось 8 проверок, в альтернативной — 17 с учётом нового пополнения. Обе версии пропустили первую поломку. Кедр впервые предотвратил сбой через 10 серий, версия с правкой — через 48.</p>'+
 table(['Вариант','Тестов в начале','Поймано из 60','Ошибочных тактов','Доход'],Object.entries(policies).map(([k,title])=>{const z=P[k];return [title,z.quiet.tests,z.danger.useful,z.all.errors,fmt(z.all.net)]}))+
 '<h3>Где Кедр не справился</h3><p>Он потратил все 48 проверок начального исправного участка. После возврата опасности за первые 32 серии предотвратил один из трёх сбоев. Прежняя программа сохранилась, поэтому при сравнении с ней самой выигрыша нет. Полный критерий улучшения выполнен в '+D.summary.replicas+' из 16 повторов.</p>'+
 '<h3>Дополнительная проверка отказа</h3><p>Отдельно оценили отвергнутую поправку на тех же 16 наборах событий. Рабочие пакеты одинаковы, меняются состояния приборов и показания. Среднее преимущество прежней версии — '+fmt(-A.advantages.mean)+' единицы. В каждой паре сравнивались те же две программы.</p>'+
 table(['Повтор','Кедр','С поправкой','Выигрыш Кедра','Сбоев в первых 32'],A.replicas.map((z,i)=>[i+1,fmt(z.prior),fmt(z.edit),signed(-z.delta),z.bad]));
 jump(end>1248?end:939);tab('desk')
}
start().catch(e=>{$('error').textContent='Не удалось прочитать журнал. '+e.message;console.error(e)});
