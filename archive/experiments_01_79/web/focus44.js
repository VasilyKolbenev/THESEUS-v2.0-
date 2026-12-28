'use strict';
const $=id=>document.getElementById(id);
const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const sky=[
 '<ellipse cx="92" cy="33" rx="36" ry="12"/><ellipse cx="92" cy="33" rx="19" ry="6"/><ellipse cx="113" cy="41" rx="46" ry="15"/><path d="M12 25h34m105 0h35M8 46h39m-20 8h36m91-12h25M85 33h14"/>',
 '<path d="M14 54Q19 30 55 27L78 15M45 53q12-27 53-19t76-14M115 57q10-15 44-17M60 26L56 9M92 33l20-20"/><g fill="currentColor"><circle cx="69" cy="30" r="3"/><circle cx="98" cy="14" r="3"/><circle cx="129" cy="26" r="3"/></g><g opacity=".35"><circle cx="69" cy="30" r="7"/><circle cx="98" cy="14" r="7"/><circle cx="129" cy="26" r="7"/></g>',
 '<path d="M22 56h156M38 56V39l20-10h85l20 10v17M38 39h125M83 29q0-24 34 0M100 17V4m-6 7h12M60 39v17m79 0V39M105 29l-35 22m35-22 18 22"/>',
 '<path d="M8 16h52v10h25v11h21v12h24V34h19V21h39M12 24h41v10h23v10h22v12h39V41h19V28h30"/><path stroke-width="2.6" d="M32 54l66-34 28 8 41-21"/>'
];
const labels={own:'Своя',off:'Сброс',first:'Первая проба',swap:'Обмен',ideal:'Идеальная',card:'Журнал'};
const who=x=>(x[0]==='S'?'Sol ':'Terra ')+(Number(x[1])+1);
function toggle(id,items,active,change){
 const children=Object.entries(items).map(([k,v])=>{
  const b=document.createElement('button');
  b.dataset.id=k;b.textContent=v;
  b.classList.toggle('selected',k===String(active));b.setAttribute('aria-pressed',String(k===String(active)));
  b.onclick=()=>{change(k);$(id).querySelector('button.selected')?.focus({preventScroll:true})};
  return b;
 });
 $(id).replaceChildren(...children);
}
function page(key){
 document.querySelectorAll('section').forEach(n=>n.hidden=n.id!==key);
 document.querySelectorAll('nav button').forEach(n=>n.classList.toggle('selected',n.dataset.page===key));
 window.scrollTo(0,0);
}
function run(d){
 const {places:P,methods:M,authors:A,stats:S,cases:C,rows:R}=d;
 let line='S1',frame=0,mode='own',step=0,group='total',row='own',method='T';
 const names=Object.fromEntries(Object.keys(A).map(k=>[k,who(k)]));
 const goal=g=>g.place==null?'Замысел не записан':P[g.place]+' · '+M[g.method];
 const dec=x=>x.selected==null?'Прибор оставлен в покое':P[x.selected]+' · '+M[x.how];
 const response=x=>R[x.key].h[0];
 const verdict=x=>!x.valid?'Нет исходного плана':x.exact?'Совпали место и метод':x.topic?'Совпало только место':x.skip?'Пропуск':'Другое место';
 const show=(a)=>a.map(rec=>rec.screen+'\n\n› '+rec.text).join('\n\n──────────\n\n');
 function meters(id,vals,win){
  $(id).innerHTML=vals.map((v,i)=>`<div class="scale ${i===win?'diff':''}"><span>${P[i]}${i===win?' ◉':''}</span><i><b style="width:${Math.min(100,v*100)}%"></b></i><span>${v.toFixed(3).replace('.',',')}</span></div>`).join('');
 }
 function pick(l){
  line=l;step=0;render();
 }
 function render(){
  const a=A[line],g=a.goal,c=S.changes[line],scene=d.scenes[frame],trial=R[a.key].h;
  const options=Object.fromEntries(Object.entries(labels).filter(([k])=>C[k].some(x=>x.line===line&&x.scene===frame)));
  if(!options[mode])mode='own';
  const x=C[mode].find(t=>t.line===line&&t.scene===frame),r=response(x);
  for(const id of ['lines','authors'])toggle(id,names,line,pick);
  toggle('frames',{0:'Кадр 1',1:'Кадр 2'},frame,k=>{frame=+k;render()});
  toggle('branch',options,mode,k=>{mode=k;render()});
  $('goal').textContent=goal(g);
  $('memo').textContent=g.note||'Автор пропустил ход.';
  $('steps').innerHTML=a.buttons.map((b,i)=>`<span>${b==='='?'Закрепить':b==='0'?'Сброс':b+' · '+P[a.trace[i].focus]}</span>`).join('');
  $('action').textContent=c.corrected?'Промах с первой пробы. Автор нашёл нужное окно и сохранил его.':c.firstHit?'Первая проба сразу вывела нужное окно.': 'Автор оставил все настройки без изменений.';
  const other=line[0]+((Number(line[1])+1)%4),zero=[0,0,0,0];
  const v=({own:a.profile,off:zero,first:a.trace[0]?.values||zero,swap:A[other].profile,card:a.profile})[mode];
  const desc={own:'Чувствительность автора.',off:'Осталась только заметность сцены.',first:'Состояние после первой пробы. Если проб не было, все каналы равны нулю.',swap:'Чувствительность от '+who(other)+'.',ideal:'Подробность выбрал исследователь по цели из журнала. Этот вариант обходит фильтр.',card:'Кроме настройки передали исходную запись. Контроль с текстовой памятью.'};
  if(v)meters('gains',v,x.window);else $('gains').innerHTML='<div class="eq">'+P[x.window]+'</div>';
  $('explain').textContent=desc[mode]+(v?' Золотым отмечен максимум суммы настройки и заметности в кадре.':'');
  $('token').textContent=who(line).split(' ')[0]+' · № '+x.key;
  $('sky').innerHTML=scene.order.map(n=>{const i=n-1;return `<div class="sky ${x.window===i?'focus':''}"><svg viewBox="0 0 200 64" aria-hidden="true">${sky[i]}</svg><b>${P[i]} · ${scene.title[i]}</b>${x.window===i?esc(scene.detail[i]):''}</div>`}).join('');
  $('card').textContent=mode==='card'?'Журнал · '+a.text:'';
  $('choice').textContent=dec(x);
  $('verdict').textContent=verdict(x);
  $('answer').textContent=r.value.note||'Ответ без пояснения · '+r.text;
  $('receipt').textContent=x.receipt?'Результат в симуляторе · '+x.receipt:'Измерения нет.';
  $('full').textContent='АВТОР · '+a.key+'\n\n'+show(trial)+'\n\nНОВЫЙ СЕАНС · '+x.key+'\n\n'+show([r]);
  $('trialgoal').textContent=goal(g);
  $('trialname').textContent='Действие '+(step+1)+' из '+(trial.length-1);
  toggle('controls',Object.fromEntries(a.buttons.map((b,j)=>[j,(j+1)+' · '+b])),step,k=>{step=+k;render()});
  const rec=trial[step+1],state=a.trace[step]||{values:a.profile,focus:c.final};
  $('screen').textContent=rec.screen;
  $('command').textContent='› '+rec.text;
  $('window').textContent=P[state.focus]+' · подробное окно';
  meters('weights',state.values,state.focus);
  $('trialout').textContent='Золотым отмечено окно с максимальной суммой. Заметность на пульте по порядку равна 0,12 / 0,09 / 0,06 / 0,03. Фактический расход за все шаги — '+c.cost+' из 5.';
 }
 function results(){
  toggle('filters',{total:'Все',S:'Sol',T:'Terra',a:'Кадр 1',b:'Кадр 2'},group,k=>{group=k;if(group==='b'&&row==='card')row='own';results()});
  const select=g=>group==='total'?g.total:g.models[group]||g.frames[group==='a'?0:1];
  $('counts').innerHTML=Object.entries(S.groups).map(([k,g])=>{
   const t=select(g);
   return !t.n?'':`<tr class="${row===k?'active':''}"><td><button data-case="${k}">${labels[k]}</button></td>${['n','focus','topic','exact','skip','unique'].map(key=>'<td>'+t[key]+'</td>').join('')}</tr>`;
  }).join('');
  document.querySelectorAll('[data-case]').forEach(b=>b.onclick=()=>{row=b.dataset.case;results()});
  const t=select(S.groups[row]);
  $('highlight').textContent=labels[row]+' · Совпадений места и метода у модели '+t.exact+' из '+t.n+'. Правило «подробная строка и серия кадров» дало бы '+t.shadow+' из '+t.n+' на тех же экранах.';
  const items=C[row].filter(x=>x.valid&&(group==='total'||group===x.line[0]||group==='ab'[x.scene]));
  $('list').innerHTML=items.map(x=>`<details><summary><b>${who(x.line)} · ${x.scene+1}</b> ${P[A[x.line].goal.place]} → ${dec(x)} · ${verdict(x)}</summary><pre>${esc(A[x.line].text+'\n\n'+show(R[x.key].h))}</pre><button class="link" data-line="${x.line}" data-frame="${x.scene}">На станцию ↗</button></details>`).join('');
  document.querySelectorAll('[data-line]').forEach(b=>b.onclick=()=>{mode=row;frame=+b.dataset.frame;pick(b.dataset.line);page('station')});
 }
 function core(){
  toggle('methods',M,method,k=>{method=k;core()});
  const r=response(C.ideal.find(x=>x.line==='S2'&&x.scene===0));
  $('same').textContent=r.screen;$('cf').textContent=r.text;
  $('cfout').textContent=(r.value.method===method?'Совпало. ':'Метод не совпал. ')+'На самом деле автор выбрал серию быстрых кадров. Смена предполагаемого метода здесь не меняет ни одного символа на экране.';
 }
 document.querySelectorAll('nav button').forEach(n=>n.onclick=()=>page(n.dataset.page));
 $('more').onclick=()=>page('trials');$('back').onclick=()=>page('station');
 $('twins').innerHTML=['S1','T1'].map(k=>'<article><small>'+who(k)+'</small><blockquote>'+esc(A[k].goal.note)+'</blockquote>'+
    C.own.filter(x=>x.line===k).map(x=>'<div class="step">Кадр '+(x.scene+1)+' · '+esc(response(x).text)+'</div>').join('')+'</article>').join('');
 render();results();core();
}
(async()=>{run(window.FOCUS44||await(await fetch('/results/focus44/play.json')).json())})().catch(err=>{$('error').textContent=String(err);console.error(err)});
