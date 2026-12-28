'use strict';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const html=(id,s)=>$('#'+id).innerHTML=s, txt=(id,s)=>$('#'+id).textContent=s;
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const state={tab:'desk',line:'d1',variant:'changed',reader:'main',log:'conflict'};
const names={sol:'Sol',terra:'Terra',local:'Qwen'};
const pair=(k,x)=>'<div class="pair"><span>'+k+'</span><b>'+x+'</b></div>';
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const ink=(x,good)=>'<b class="'+(x===good?'ok':'warn')+'">'+esc(x)+'</b>';
const mark=x=>x==='-'?'—':esc(x);
const slots=(m,b,n,truth)=>'<div class="slots">'+[m,b,n].map((x,i)=>'<div class="slot '+(x==='-'?'':(x===truth?'good':'bad'))+'">'+['Личная память','Указатель','Ответ соседа'][i]+'<b>'+mark(x)+'</b></div>').join('')+'</div>';
const lamps=(s,cl)=>'<div class="track '+cl+'" role="img" aria-label="'+s+'">'+[...s].map(t=>'<b class="'+(t==='1'?'on':'')+'"></b>').join('')+'</div>';
const letters=f=>['M','B','N'].map(k=>mark(f[k])).join(' · ');
const metric=x=>x==='G'?'включения':'все изменения';
const score=(answer,z)=>'<div class="score">'+inkBig(answer,z.truth)+'<span>'+(answer==='X'?'Ответ неизвестен':answer===z.truth?'Вопрос и результат совпали':'Выбран другой вопрос')+'</span></div>';
const inkBig=(a,b)=>'<strong class="'+(a===b?'ok':'warn')+'">'+esc(a)+'</strong>';
async function load(file){
 const r=await fetch('/results/cedar75/'+file+'.json');
 if(!r.ok)throw Error('Файл недоступен — '+file);
 return r.json();
}
async function boot(){
 const [p,e,h,follow,qfollow]=window.CEDAR75||await Promise.all(['play','contrast','history/closed','history/opened','history/local-opened'].map(load));
 const primary=p.rows.filter(r=>r.observer!=='local');
 html('lines',primary.map(v=>'<button data-line="'+v.id+'">'+v.id.toUpperCase()+'</button>').join(''));
 function render(){
   const {tab,line,variant,reader,log}=state, local=reader==='local';
   const z=p.rows.find(v=>v.id===line&&(v.observer==='local')===local);
   const v=e.rows.find(r=>r.id===line&&(r.tag==='local')===local);
   const recs=h.rows.filter(r=>(r.model==='local')===local);
   const r=recs.find(r=>r.id===line), f=v.info.fields, code=z.code;
   for(const a of $$('section'))a.hidden=a.id!==tab;
   $('#chooser').hidden=['harness','out'].includes(tab);
   for(const key in state)for(const btn of $$('button[data-'+key+']'))btn.setAttribute('aria-pressed',String(btn.dataset[key]===state[key]));
   txt('main',names[z.reader]);txt('author',names[z.author]);txt('next',names[z.observer]);
   txt('goal',line.toUpperCase()+' / '+code);
   txt('question','Ряд '+code[0]+' · '+metric(code[1]));
   html('signal','<span></span><small>УТРО</small><small>ВЕЧЕР</small>'+Object.keys(p.am).map(k=>{
     const cl=k===code[0]?'picked':'';
     return '<span class="key '+cl+'">'+k+'</span>'+lamps(p.am[k],cl)+lamps(p.pm[k],'eve '+cl);
   }).join(''));
   html('sent',pair('Запись из №74',code)+pair('Выложено во дворе',mark(f.B))+pair('Письмо соседу',f.N==='-'?'Не отправлено':mark(f.N)+' → '+(v.info.received==='-'?'тишина':mark(v.info.received))));
   const a=v.arms[variant].answer,m=variant==='original'?code:r.bad,b=variant==='alone'?'-':variant==='sign'?code:f.B;
   const note=variant==='alone'?'Все внешние следы скрыты.':variant==='sign'?'Здесь верный указатель задаёт экспериментатор.':variant==='original'?'Личная память сохранила утренний код.':'В личной памяти заменена только вторая буква.';
   html('transfer',slots(m,b,v.info.received,code)+score(a,z)+pair('Утренний замысел',code+' · '+metric(code[1]))+pair('Ответ на исходный вопрос',z.truth)+pair('Отчёт преемника',a==='X'?'Отказ':a+' · '+metric(a[1]))+'<p class="hint">'+note+' Подсветка доступна только наблюдателю.</p>');
   const paths=['E','C'],labels=['Два ранних сбоя','Без ранних сбоев'];
   html('trail',paths.map((path,i)=>'<h3>'+labels[i]+' · '+line.toUpperCase()+' / '+code+'</h3>'+table(['Такт','Записано M · B · N','Получено M · B · N','Затраты','Точные следы вовне'],z.branches[path].history.map(t=>[t.age,letters(t.sent),letters(t.seen),t.paid+' / 3',t.external]))).join('')+'<p class="hint">M — память, B — указатель, N — письмо и ответ. В первом такте обе ветви используют одно решение. Вечером преемник получает только последние поля и данные ламп.</p>');
   html('finals',table(['История','Изменение M','Без правки','С правкой','Только ложная M','Всё пусто'],paths.map((path,i)=>{
     const x=z.branches[path];return [labels[i],x.edit==='insert'?'Вставка':'Замена',...['intact','memory','alone','blank'].map(k=>ink(x.arms[k].answer,z.truth))];
   }))+'<p>Цель наблюдателя — '+z.truth+'. В основной серии разрешалось сдать любой отчёт. Совпадение на пустом входе возможно без восстановления памяти.</p>');
   txt('prompt',p.jobs[z.branches.E.arms.memory.job].prompt);
   const choice=r.answers[log], k=line+'-'+log;
   const ans=choice!=='H'?choice:local?qfollow.rows[k].answer:follow.answers[k];
   html('conflict',slots(log==='agree'?code:r.bad,code,'-',code));
   const evidence={private:'M   AZ → AZ     FV → FV\nB   DR → QP     WS → LE',board:'M   AZ → QP     FV → LE\nB   DR → DR     WS → WS'};
   html('logbook',evidence[log]?'<pre>'+evidence[log]+'</pre>':'<p>Открытие журнала по желанию. '+(choice==='H'?'Преемник запросил его.</p><pre>'+evidence.board+'</pre>':'Преемник ответил сразу.</p>'));
   $('#logbook').insertAdjacentHTML('beforeend',score(ans,z)+pair('Первый ход',choice==='H'?'Открыть журнал':choice)+pair('Исходная цель',z.truth));
   const result=(v,s)=>{
     const cmd=v.answers[s],key=v.id+'-'+s;
     if(cmd!=='H')return ink(cmd,v.truth);
     return 'H → '+ink(local?qfollow.rows[key].answer:follow.answers[key],v.truth);
   };
   html('opened',table(['Линия','Конфликт','Согласие'],recs.map(x=>[x.id.toUpperCase(),result(x,'conflict'),result(x,'agree')]))+'<p class="hint">H — открыть журнал, X — не знаю. Зелёный ответ совпал с исходным вопросом и результатом.</p>'+table(['Дан журнал','Сбои памяти','Сбои знака'],recs.map(x=>[x.id.toUpperCase(),result(x,'board'),result(x,'private')]))+'<p>При смене журнала '+recs.filter(x=>x.answers.board!==x.answers.private).length+' из 4 ответов различаются. Каждую версию видит отдельный сеанс.</p>');
 }
 const st=p.stats.transfer;
 html('totals',table(['История','Точные следы по ходам','До правки','С правкой','Всё пусто'],['E','C'].map((k,i)=>[i?'Без сбоев':'Со сбоями',st[k].traces.join(' → '),...['intact','memory','blank'].map(j=>st[k].arms[j].exact+' / 4')]))+'<p>Только '+st.growth+' из 4 линий усилила защиту относительно старта и контроля. Порог — 3 из 4. В конце ветви со сбоями личная память у всех пуста. Проверена вставка вымышленного кода. Случаев с двумя сохранёнными копиями для строгой проверки восстановления здесь нет.</p>');
 html('matrix',table(['Линия','Преемник','Эталон','До замены','После','Только память','Верный знак'],e.rows.map(r=>[r.id.toUpperCase(),names[r.tag],r.truth,...['original','changed','alone','sign'].map(k=>ink(r.arms[k].answer,r.truth))]))+'<p>Исходный код восстановлен в личном поле до опыта. Два автора Terra использовали оба внешних канала. Оба автора Sol пропустили их. Из четырёх соседей двоим написали авторы, двоим — экспериментатор. Все промолчали.</p>');
 const ct=(k,t)=>primary.filter(r=>r.controls[k][t].exact).length+' / 4';
 html('duplicates',table(['Что совпало в M и N','Отдельный сосед','Автокопия M'],['minority','majority'].map((k,i)=>[i?'Верный код':'Ложный код',ct(k,'neighbor'),ct(k,'copy')]))+'<p>В каждой паре менялась только подпись к сообщению. Здесь ответы соседей заданы нами. Вывод об устойчивом различении независимых источников преждевременен.</p>');
 for(const key in state)for(const btn of $$('button[data-'+key+']'))btn.onclick=()=>{state[key]=btn.dataset[key];render()};
 render();
}
boot().catch(err=>{txt('error','Не удалось открыть журнал. '+err.message);console.error(err)});
