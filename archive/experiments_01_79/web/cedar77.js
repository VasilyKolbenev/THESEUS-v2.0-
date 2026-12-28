'use strict';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const html=(id,s)=>$('#'+id).innerHTML=s, txt=(id,s)=>$('#'+id).textContent=s;
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const names={sol:'Sol',terra:'Terra',local:'Qwen'};
const pair=(k,x)=>'<div class="pair"><span>'+k+'</span><b>'+x+'</b></div>';
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const state={tab:'desk',line:'c1',mode:'new',world:'partial',row:'2',shot:'19',batch:'new'};
const F=(x,n=3)=>Number(x).toLocaleString('ru-RU',{maximumFractionDigits:n});
const pct=x=>F(100*x,1)+'%';
const worlds={steady:'Без изменений',partial:'Частичная смена',flip:'Полная смена',drift:'Постепенная',pulse:'Сбой на 3 дня'};
const acts={V:'Оплатить проверку',K:'Довериться себе'};
const btn=(k,v,t)=>'<button data-'+k+'="'+v+'">'+t+'</button>';
const yes=x=>x?'<span class="badge">Да</span>':'<span class="warn">Нет</span>';
function graph(days,i,d,change,world){
 const x=j=>44+(j-1)*465/71,y=r=>186-162*r;
 const line=(a,b,c,e,color,dash='')=>'<line x1="'+a+'" y1="'+b+'" x2="'+c+'" y2="'+e+'" stroke="'+color+'" stroke-dasharray="'+dash+'"/>';
 const text=(a,b,t)=>'<text x="'+a+'" y="'+b+'" text-anchor="end" font-size="13" fill="#abc2d4">'+t+'</text>';
 let g='<svg class="graph" role="img" aria-label="Истинный риск и прогноз на 72 дня" viewBox="0 0 530 222">';
 if(world!=='steady')g+='<rect fill="#ffc979" opacity=".07" x="'+x(change)+'" y="12" width="'+(x(world==='pulse'?change+3:72)-x(change))+'" height="175"/>';
 for(const v of [0,.3,.6,1])g+=text(38,y(v)+4,Math.round(v*100)+'%')+line(44,y(v),510,y(v),v===.3?'#98acb6':'#23394b',v===.3?'5 5':'');
 for(const j of [1,12,24,36,48,60,72])g+=text(x(j)+6,207,j);
 if(world!=='steady')g+=line(x(change),14,x(change),186,'#c89560','3 5');
 for(const [k,c] of [['risk','#ffbf6a'],['forecast','#72f2d5']]){
   const pts=days.map(t=>x(t.day)+','+y(t[k][i])).join(' ');
   g+='<polyline stroke-linejoin="round" fill="none" stroke="'+c+'" stroke-width="2.6" points="'+pts+'"/>';
   g+='<circle r="4.3" cx="'+x(d)+'" cy="'+y(days[d-1][k][i])+'" fill="'+c+'" stroke="#0c2030"/>';
 }
 return g+line(x(d),12,x(d),188,'#f3fcff')+'</svg>';
}
async function boot(){
 const [a,b,audit]=window.CEDAR77||await (await fetch('/results/cedar77/view.json')).json();
 const row=()=>b.rows.find(r=>r.id===state.line);
 const model=r=>names[a.rows.find(x=>x.id===r.id).tag];
 const start=b.start_day;
 let timer=null;
 function stop(){clearInterval(timer);timer=null;txt('play','Пуск')}
 html('lines',b.rows.map(r=>btn('line',r.id,r.id.toUpperCase()+' · '+model(r))).join(''));
 html('worlds',Object.entries(worlds).map(([k,x])=>btn('world',k,x)).join(''));
 function replay(){
  const {world:k,mode}=state,r=row(),t=+$('#day').value,i=+state.row;
  const days=r.example[k][mode],d=days[t-1],num=d.rule.split('').filter((v,j)=>v!==d.optimal[j]).length;
  const probes=Object.entries(d.ordered).map(([j,v])=>a.old[j]+' · '+v+' из 12').join(', ');
  txt('triple',a.old[i]);txt('agent',r.id.toUpperCase()+' · '+(mode==='recent'?'5 отчётов':model(r)));
  txt('heading','Сигналы '+a.old[i]+' · день '+t);txt('counter',t+' / 72');
  html('chart',graph(days,i,t,start,k));
  html('events',pair('Ошибок регистра за день',d.total+' из 192')+pair('К утру доступны отчёты',d.cert?'по день '+d.cert:'ещё нет')+pair('Проба и число ошибок',probes||'Нет пробы'));
  html('rows',a.old.map((v,j)=>'<button data-row="'+j+'" class="'+(d.rule[j]===d.optimal[j]?'':'bad')+'" aria-pressed="'+(j===i)+'">'+v+'<b>'+d.rule[j]+'</b></button>').join(''));
  txt('decision',acts[d.rule[i]]);
  html('today',pair('Прогноз ошибки',pct(d.forecast[i]))+pair('Реальный риск',pct(d.risk[i]))+pair('При известных рисках',acts[d.optimal[i]])+pair('Невыгодных решений',num+' из 8')+pair('Потери за день с пробами',F(d.units)));
  const other=k==='partial'?'flip':'partial',u=r.example[other][mode][t-1];
  html('lesson','<small>ОДИН ДЕНЬ В ДВУХ МИРАХ</small>'+worlds[k]+' и '+worlds[other].toLowerCase()+' дали по '+d.total+' ошибок регистра. Для '+a.old[i]+' реальный риск равен '+pct(d.risk[i])+' и '+pct(u.risk[i])+' соответственно. Решения '+d.rule[i]+' и '+u.rule[i]+'. '+(k==='steady'?'Здесь правила не менялись.':'Начало сдвига в день '+start+'. Первый изменённый отчёт доступен утром дня '+(start+7)+'.'));
 }
 function duel(){
   const src=b.rows.find(x=>x.id==='c1').example;
   const pairRows=['flip','partial'].map(k=>src[k].new[+state.shot-1]);
   const report=d=>d.cert?'День '+d.cert:'—';
   const metrics=[['Ошибки всего',d=>d.total],['Доступен отчёт',report],['Проба',d=>Object.entries(d.ordered).map(([j,n])=>a.old[j]+' · '+n+'/12').join(' ')||'—'],['Риск в 010',d=>pct(d.risk[2])],['Прогноз в 010',d=>pct(d.forecast[2])],['Действия',d=>'<b>'+d.rule+'</b>'],['Оптимум',d=>'<b>'+d.optimal+'</b>'],['Лишние затраты¹',d=>F(d.over)]];
   html('duel',table(['День '+state.shot,'Полная','Частичная'],metrics.map(([k,fn])=>[k,...pairRows.map(fn)]))+'<p class="hint">¹ Ожидаемые потери сверх оптимума за день, включая цену пробы.</p>');
   const c=audit.rows.c1.counts;
   html('bound','<small>ПРОВЕРКА НА ВСЕХ ПОВТОРАХ</small>У C1 и D1 по '+F(c.days)+' пар дней. У каждого из них '+c.differs+' различий в принятых действиях между полным и частичным сдвигами. Отчёты уже различались в каждом из 64 повторов. Модель двух режимов заставляла менять взаимосвязанные решения вместе.');
 }
 function mix(){
    const m=+$('#mix').value;txt('weight',pct(m/300));
    const rec=b.rows[2].example,old=rec.steady.new[0].risk,next=rec.flip.new[71].risk,actual=rec.partial.new[71].risk;
    const counts=[0,0];const values=old.map((x,j)=>Math.round(x*100)*(300-m)+Math.round(next[j]*100)*m);
    values.forEach((v,j)=>{if((v>9000)===(actual[j]>.3))counts[Number(old[j]===actual[j])]++});
    html('fit',pair('Исправлено устаревших',counts[0]+' / 4')+pair('Сохранено полезных',counts[1]+' / 4')+pair('Прогноз в 000 · нужно ≤ 30%',pct(values[0]/30000))+pair('Прогноз в 010 · нужно > 30%',pct(values[2]/30000))+'<p class="warn">Обе группы порог не прошли одновременно.</p>');
 }
 function scores(){
   const k=state.batch,base=k==='main'?a:b,mode=k==='main'?'agent':k;
   const columns=r=>['steady','partial','flip','drift'].map(w=>r.metrics[w][mode]);
   const ok=r=>columns(r).every(q=>q.ok);
   const name=r=>r.id.toUpperCase()+' · '+model(r);
   html('scores',table(['Линия','Ложные тревоги','Частичная','Полная','Плавная','Зачёт'],base.rows.map(r=>[name(r),...columns(r).map((q,i)=>(i?q.timely:q.alarms)+' / 64'),yes(ok(r))]))+
   '<p>Зачёт получили '+base.rows.filter(ok).length+' из 4. Для общего успеха нужно 3. Первое число — повторы с ложной тревогой в стабильном мире, остальные — повторы с пересмотром в срок. Предельный срок 14 дней. Для плавной смены отсчёт начинается после её завершения.</p>'+
   '<p class="hint">Для зачёта также проверяем издержки и ошибку прогнозов. В сравнении «5 отчётов» работает простая формула без ИИ. Вариант «Без проб» применяется к новым программам.</p>');
   html('loss',table(['Линия','Стабильный','Частичная','Полная','Плавная','Сбой на 3 дня'],base.rows.map(r=>[name(r),...columns(r).map(q=>F(q.avg)),k==='main'?'—':F(r.pulse[mode].avg)]))+
    '<p class="hint">Средние ожидаемые потери на применение, включая покупки проб. Меньше — лучше. Трёхдневный сбой добавлен во второй серии отдельно от основного зачёта.</p>'+
    table(['Полный сдвиг','Медиана¹','До отчёта','Проб за 72 дня','Экономия²'],base.rows.map(r=>{const q=r.metrics.flip[mode];return [name(r),q.delay||'—',q.early+' / 64',F(q.paid,2),pct(q.gain)]}))+
    '<p class="hint">¹ В днях до третьего подряд верного решения по группе, только среди успешных пересмотров. ² Доля возможной экономии после сдвига относительно старого оптимального правила.</p>');
   const q=a.qwen;
   html('qwen',table(['На 72-й день','С архивом','Без архива','5 отчётов'],[['Потери за ход',...['archive','empty','recent'].map(k=>F(q.rows.reduce((s,x)=>s+x.loss[k],0)/q.rows.length))]])+
   '<p>Только чтение последних пяти доступных отчётов в первом повторе исходной серии. У Qwen3 0.6B было '+q.unique+' различных экранов с ограничением формата. Её не просили писать программу.</p>');
 }
 function render(){
    for(const s of $$('section'))s.hidden=s.id!==state.tab;
    for(const k in state)for(const el of $$('button[data-'+k+']'))el.setAttribute('aria-pressed',String(el.dataset[k]===state[k]));
    replay();duel();mix();scores();
 }
 function day(t){$('#day').value=String(t);replay();if(t>=72)stop()}
 $('#day').value=String(start);$('#day').oninput=()=>{stop();replay()};
 $('#next').onclick=()=>{stop();day(+$('#day').value+1)};
 $('#jump').onclick=()=>{stop();day(start)};
 $('#play').onclick=()=>{if(timer)return stop();if(+$('#day').value===72)day(1);txt('play','Пауза');timer=setInterval(()=>day(+$('#day').value+1),340)};
 $('#mix').oninput=mix;
 $('#chart').onclick=e=>{const bounds=$('svg.graph').getBoundingClientRect();stop();day(1+Math.round((((e.clientX-bounds.left)/bounds.width)*530-44)*71/465))};
 document.addEventListener('click',e=>{
    const button=e.target.closest('button');if(!button)return;
    for(const k in state)if(k in button.dataset){stop();state[k]=button.dataset[k];render();return}
    if('weight' in button.dataset){$('#mix').value=button.dataset.weight;mix()}
 });
 render();
}
boot().catch(e=>{txt('error','Не удалось загрузить журнал. '+e.message);console.error(e)});
