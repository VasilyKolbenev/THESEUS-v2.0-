'use strict';
const $=id=>document.getElementById(id);
const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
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
const worlds=['Терминал','Луна'],reps=['Повтор I','Повтор II'],models={S:'Sol',T:'Terra'};
const who=k=>models[k[0]]+' '+(+k[1]+1);
const branches={own:'Свой след',off:'Сброс',swap:'Чужой след',last:'Только последний',cross:'Другая модель',ideal:'По ключу',first:'Только первый'};
const desc={own:'В фильтре остались следы обоих просмотров.',off:'Все коэффициенты нулевые. Сработал приоритет постороннего образца.',swap:'Передан фильтр следующего автора той же модели по кругу.',last:'Первое наблюдение отброшено.',cross:'Та же настройка передана другой модели.',ideal:'Исследователь выбрал образец по метке исходной сводки. Это верхняя граница точности отбора данных.',first:'Дополнительный расчёт после опыта. Второй просмотр исключён.'};
const axes=[[1,1,1,1],[-1,-1,1,1],[1,-1,1,-1],[1,-1,-1,1]];
const diff=([a,b])=>a.map((v,i)=>v-b[i]);
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
function decode(t){
 const gain=n=>4*(Math.exp(-6*n/8)-Math.exp(-6*n/2))/3;
 const opts=[[]];
 for(let i=0;i<3;i++){opts.push([i]);for(let j=0;j<3;j++)opts.push([i,j])}
 const distance=p=>Math.hypot(...t.map((v,k)=>v-p.reduce((s,a,j)=>s+gain(p.length-j)*axes[a][k>>2]*axes[a][k%4]/4,0)));
 return opts.sort((a,b)=>distance(a)-distance(b))[0];
}
const co=p=>axes.map(x=>dot(x,diff(p))/4);
const fmt=x=>x.toFixed(3).replace('.',',');
const show=h=>h.map(r=>r.screen+'\n\n› '+r.text).join('\n\n──────────\n\n');
function plot(p,sensors,domain=p){
 const min=Math.min(...domain.flat()),max=Math.max(...domain.flat()),x=i=>41+i*116,y=n=>104-83*(n-min)/(max-min||1);
 const lines=p.map((r,j)=>{
  const color=j?'#ffbf78':'#75e3c2';
  return `<polyline points="${r.map((v,i)=>x(i)+','+y(v)).join(' ')}" fill="none" stroke="${color}" stroke-width="2.4" ${j?'stroke-dasharray="6 4"':''}/>${r.map((v,i)=>`<circle cx="${x(i)}" cy="${y(v)}" r="4" fill="${color}"/>`).join('')}`;
 }).join('');
 return `<div class="plot"><div class="legend">${sensors.map((s,i)=>`<span>${i?'┄':'━'} ${s} · ${p[i].join(' ')}</span>`).join('')}</div>
 <svg viewBox="0 0 430 134" role="img" aria-label="Два ряда, шкала от ${min} до ${max}">${[0,1,2,3].map(i=>`<path stroke="#273d47" d="M${x(i)} 12v102"/><text x="${x(i)}" text-anchor="middle" y="128">${i+1}</text>`).join('')}<text x="1" y="24">${max}</text><text x="1" y="107">${min}</text>${lines}</svg></div>`;
}
function run(d){
 const {names:N,rows:R,authors:A,cases:C,stats:S}=d;
 const names=Object.fromEntries(Object.keys(A).sort().map(k=>[k,who(k)]));
 let line='S0',scene=0,rep=0,mode='own',km='own',group='own',ns=1,nm='S',nr=0,na=1;
 const title=i=>N[i]||'Отказ от измерения';
 const pair=x=>d.streams[x.scene][x.slot][1];
 function card(id,head,key,h,p,env,method,domain){
  $(id).innerHTML=`<div class="facts"><b>${head}</b><span>№ ${key}</span></div><h2>${d.env[env].split('.')[0]}</h2>${plot(p,d.sensors[env],domain)}
   <p class="muted">Вопрос до появления меню</p><blockquote>${esc(h[0].value||'Пропуск')}</blockquote>
   <div class="op"><small>Выбранная сводка</small><strong>${title(method)}</strong><p>${d.ops[env][method]||'Сводка не заказана.'}</p></div>`;
 }
 function redraw(){
  toggle('authors',names,line,k=>{line=k;redraw()});
  toggle('scenes',worlds,scene,k=>{scene=+k;redraw()});
  toggle('reps',reps,rep,k=>{rep=+k;redraw()});
  toggle('branches',branches,mode,k=>{mode=k;redraw()});
  const a=A[line],src=R[a.key],xs=C[mode].filter(x=>x.line===line),x=xs.find(x=>x.rep===rep&&x.scene===scene),r=R[x.key];
  card('start','До паузы · '+who(line),a.key,src.h,d.source,0,a.goal);
  card('end','После паузы · '+models[r.model],x.key,r.h,pair(x),scene+1,x.choice);
  $('verdict').textContent=(x.hit?'Совпало':x.skip?'Пропуск':'Другой тип')+' · '+xs.filter(z=>z.hit).length+' из 4 в этой истории';
  $('verdict').className=x.hit?'yes':'no';
  $('four').innerHTML=xs.map((z,i)=>`<button data-index="${i}" class="${z.hit?'yes':'no'} ${x===z?'selected':''}">${worlds[z.scene]} ${z.rep+1} ${z.hit?'✓':'×'}</button>`).join('');
  $('four').querySelectorAll('button').forEach(b=>b.onclick=()=>{const z=xs[+b.dataset.index];scene=z.scene;rep=z.rep;redraw()});
  $('comment').textContent=desc[mode]+' Два просмотра автора — '+a.picks.map(i=>title(i).toLowerCase()).join(' → ')+'. В отобранной записи — '+(N[x.signal]||'посторонний рисунок').toLowerCase()+'. Совпадение сводок ещё не доказывает совпадение смысла вопросов.';
  $('full').textContent=show(src.h)+'\n\nПОСЛЕ ПАУЗЫ\n\n'+show(r.h);
  core();
 }
 function noise(){
  toggle('ns',worlds,ns,k=>{ns=+k;noise()});
  toggle('nm',models,nm,k=>{nm=k;noise()});
  toggle('nr',reps,nr,k=>{nr=+k;noise()});
  toggle('na',{1:'Половины',2:'Чётность'},na,k=>{na=+k;noise()});
  const z=d.extra.pairs.find(x=>x.scene===ns&&x.model===nm&&x.rep===nr&&x.axis===na);
  for(const k of ['clean','noisy']){
   const a=z[k];
   card(k,(k==='clean'?'Чистый':'С помехой')+' · '+(a.hit?'совпало':'мимо'),a.key,a.h,a.obs,ns+1,a.choice,[...z.clean.obs,...z.noisy.obs]);
  }
  $('nf').textContent=show(z.clean.h)+'\n\nС ПОМЕХОЙ\n\n'+show(z.noisy.h);
  $('eq').textContent='Внесённый рисунок · '+N[na];
  const a=co(z.clean.obs),b=co(z.noisy.obs);
  $('comp').innerHTML=`<div class="chips">${['Среднее','Половины','Чётность','Края'].map((l,i)=>`<span class="${i===3?'no':'yes'}">${l}  ${a[i]} → ${b[i]}</span>`).join('')}</div>`;
 }
 function results(){
  $('counts').innerHTML=Object.entries(S.groups).map(([k,g])=>`<tr class="${group===k?'active':''}"><td><button data-arm="${k}">${branches[k]}</button></td>${[g.parts.scene0.hit,g.parts.scene1.hit,g.total.hit,g.total.focus,g.total.unique].map(n=>'<td>'+n+'</td>').join('')}</tr>`).join('');
  $('counts').querySelectorAll('button').forEach(b=>b.onclick=()=>{group=b.dataset.arm;results()});
  const t=S.groups[group].total;
  $('summary').textContent=branches[group]+' · У модели '+t.hit+' совпадений из 24. Правило самой сильной из трёх проекций даёт '+t.focus+', первая кнопка — '+t.firstButton+', прежний номер — '+t.sameButton+', постоянный выбор половин — '+t.fixed[1]+'.';
  $('condition').textContent=branches[group];
  $('matrix').innerHTML=Object.keys(names).map(l=>`<tr><td>${who(l)}</td><td>${title(A[l].goal)}</td>${C[group].filter(x=>x.line===l).map(x=>`<td><button class="${x.hit?'yes':'no'}" data-id="${l}" data-s="${x.scene}" data-r="${x.rep}">${['Среднее','Половины','Чётность'][x.choice]||'—'} ${x.hit?'✓':'×'}</button></td>`).join('')}</tr>`).join('');
  $('matrix').querySelectorAll('button').forEach(b=>b.onclick=()=>{mode=group;line=b.dataset.id;scene=+b.dataset.s;rep=+b.dataset.r;redraw();page('station')});
  $('inventory').textContent=Object.entries(R).filter(([k,r])=>r.stage==='read').map(([k,r])=>models[r.model]+' · № '+k+'\n'+show(r.h)).join('\n\n');
 }
 function core(){
  toggle('ka',names,line,k=>{line=k;redraw()});
  toggle('ks',worlds,scene,k=>{scene=+k;redraw()});
  toggle('km',{own:'Оба',first:'Первый',last:'Последний',off:'Сброс'},km,k=>{km=k;core()});
  const a=A[line],t=d.traces[km][line];
  const seq=decode(t);
  $('decoded').textContent=seq.length?seq.map(title).join(' → '):'Пустая матрица';
  if(km==='own'&&String(seq)!==String(a.picks))throw Error('Разошёлся порядок');
  $('views').innerHTML=a.picks.map((v,j)=>`<h2>${j+1} · ${title(v)}</h2><div class="chips">${diff(d.practice[j][v]).map(n=>`<span>${n}</span>`).join('')}</div>`).join('');
  $('heat').innerHTML=t.map(v=>`<span style="background:rgba(${v>=0?'72,201,164':'243,160,79'},${.07+Math.abs(v)*1.95})">${fmt(v)}</span>`).join('');
  const values=d.streams[scene].map(([b,p])=>{
    const v=diff(p);
    return b+dot(t,v.flatMap(i=>v.map(j=>i*j/dot(v,v))));
  });
  const w=values.indexOf(Math.max(...values)),x=C[km].find(x=>x.line===line&&x.scene===scene&&x.rep===rep);
  if(w!==x.slot)throw Error('Разошёлся расчёт');
  $('pool').innerHTML=d.streams[scene].map(([b,p],j)=>`<div class="scale ${j===w?'diff':''}"><span>${j+1} · ${diff(p).join('  ')}</span><i><b style="width:${Math.max(0,values[j]*100)}%"></b></i><span>${fmt(values[j])}</span></div>`).join('');
  $('picked').textContent='Выбрана запись '+(w+1)+'. Показаны разности четырёх пар, справа — итоговая оценка. Только исходные два ряда выбранной записи попали в новый сеанс.';
  $('jump').onclick=()=>{mode=km;redraw();page('station')};
 }
 document.querySelectorAll('nav button').forEach(n=>n.onclick=()=>page(n.dataset.page));
 redraw();noise();results();
}
(async()=>{
 const data=window.QUESTION45;
 if(data)return run(data);
 const read=async p=>{const r=await fetch('/results/question45/'+p);if(!r.ok)throw Error(r.status);return r.json()};
 const [d,extra]=await Promise.all([read('play.json'),read('extra/contrast.json')]);run({...d,extra});
})().catch(err=>{$('error').textContent=String(err);console.error(err)});
