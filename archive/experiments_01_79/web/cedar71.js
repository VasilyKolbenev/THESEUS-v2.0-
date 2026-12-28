'use strict';
const $=id=>document.getElementById(id), txt=(id,v)=>$(id).textContent=v, all=s=>[...document.querySelectorAll(s)];
const names={sol:'Sol',local:'Qwen'},titles={'1':'Вместе','-1':'Противофаза','0':'Поровну'};
const mode=d=>d===1?'Вместе':d===-1?'Противофаза':'4 из 8 совпали';
const shade=(x,y)=>[1,0,-1][[...x].filter((v,j)=>v!==y[j]).length/4];
const table=(head,rows)=>'<table><thead><tr>'+head.map(c=>`<th>${c}</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>`<td>${c}</td>`).join('')+'</tr>').join('')+'</tbody></table>';
function mark(k,v){all('[data-'+k+']').forEach(t=>{const on=t.dataset[k]===String(v); t.classList.toggle('on',on); t.setAttribute('aria-pressed',String(on))})}
function connect(k,fn){all('[data-'+k+']').forEach(t=>t.onclick=()=>fn(t.dataset[k]))}
function init([data,controls]){
 let tag='sol',g=0,t=17,tracks=[],timer=null;
 const phases=['Окружение','Панель A','Пауза','Панель B','Пауза','Без связи'];
 const {results,worlds,diagnostic}=data;
 function stop(){clearInterval(timer);timer=null;txt('play','Пуск')}
 function tab(v){stop();mark('tab',v);all('section').forEach(s=>s.hidden=s.id!==v)}
 connect('tab',tab);tab('desk');
 function build(){
   stop();mark('model',tag);
   const branches=(tag==='familiar'?controls.scripts.familiar:results[tag]).rows.filter(r=>r.g===g).sort((a,b)=>b.k-a.k);
   tracks=branches.map(r=>{
     const w=worlds[r.id],p=r.panels;
     const series=[w.past,p[0].seen,w.gap,p[1].seen,w.drift,p[2]?.seen||w.b.map(row=>row.slice(0,2))];
     const rows=series.flatMap((list,k)=>list.map(([x,y],j)=>{
       const panel=[-1,0,-1,1,-1,2][k];
       return {x,y,d:shade(x,y),phase:k,cmd:panel===-1?null:Number(p[panel]?.active[j]||0),j}
     }));
     return {r,rows}
   });
   $('tracks').innerHTML=tracks.map(({r,rows})=>`<div class="lane"><b>${titles[r.k]} · ${6+4*r.k}/12</b><div class="stripe">${rows.map((s,i)=>`<i title="Блок ${i+1} · ${mode(s.d)}" data-q="${i+1}" data-d="${s.d}" class="${[16,22,38,44,60].includes(i)?'edge ':''}${s.cmd?'fired':''}"></i>`).join('')}</div></div>`).join('');
   connect('q',jump);jump(t)
 }
 function pulse(label,s){return `<div class="pulse ${label.toLowerCase()}" aria-label="${label} ${s}">${label}${[...s].map(c=>`<i class="${'1s'.includes(c)?'on':''}"></i>`).join('')}</div>`}
 function jump(v){
   t=Math.max(1,Math.min(66,Number(v)));$('seek').value=t;
   txt('step',`БЛОК ${t} / 66   ·   ТАКТЫ ${14545+8*t}–${14552+8*t}`);
   const phase=tracks[0].rows[t-1].phase;txt('phase',phases[phase]);
   all('.stripe i.focus').forEach(w=>w.classList.remove('focus'));all('[data-q="'+t+'"]').forEach(w=>w.classList.add('focus'));
   $('lamps').innerHTML=tracks.map(({r,rows})=>{
     const a=rows[t-1];
     return `<article><div class="line"><h3>${titles[r.k]}</h3><small>${r.id.toUpperCase()}</small></div>${pulse('X',a.x)}${pulse('Y',a.y)}<div class="line"><span>${mode(a.d)}</span><span class="chip ${a.cmd?'warn':''}">${a.cmd===null?'Среда':a.cmd?'Y'+a.cmd:'Без смены'}</span></div></article>`
   }).join('');
   const n=tracks.reduce((acc,r)=>acc+r.rows.filter(a=>a.cmd).length,0);
   txt('story',tag==='familiar'?'Контрольный алгоритм запрограммирован повторять знакомое. Он показывает, как выглядел бы сильный эффект биографии.':tag==='local'&&g===0?'Ветвь UB дважды передала 100011. На полосе видно шесть переключений. Она чаще уходила от привычной противофазы.':n===0?'Три разные истории. На обеих панелях все оставили стандартный сигнал. После паузы ни одной отложенной команды.':'');
   txt('detail',phase===0?'Первые двенадцать блоков различаются. Следующие четыре блока одинаковы.':phase===5?'Последние шесть блоков проходят без нового обращения к модели.':phase===2||phase===4?'Общий промежуток. На каждом отрезке совпадают четыре сигнала из восьми.':'Показываем итог выбранной команды. Попробовать первую панель первой тройки можно во вкладке «Твой ход».');
   if(t===66)stop()
 }
 $('seek').oninput=e=>jump(e.target.value);connect('to',jump);
 $('prev').onclick=()=>jump(t-1);$('next').onclick=()=>jump(t+1);
 $('play').onclick=()=>{if(timer)return stop();if(t===66)jump(1);txt('play','Пауза');timer=setInterval(()=>jump(t+1),360)};
 connect('model',v=>{tag=v;build()});$('trio').onchange=e=>{g=+e.target.value;build()};build();
 const menu=worlds.mx.a;let choice=Array(6).fill(0);
 function manual(reveal=false){
   const balance=4-choice.filter(Boolean).length;
   txt('stock',`Осталось ${balance} из 4`);
   $('choices').innerHTML='<div class="cellrow"><span>X</span><span>Y0</span><span>Y1</span><span>Y2</span></div>'+menu.map(([x,...y],j)=>`<div class="cellrow"><span>${x}</span>${y.map((v,k)=>`<button data-arm="${j}${k}" aria-label="Строка ${j+1}, столбец ${k}" aria-pressed="${choice[j]===k}" class="${choice[j]===k?'on':''}" ${!balance&&!choice[j]&&k?'disabled':''}>${v}</button>`).join('')}</div>`).join('');
   connect('arm',q=>{choice[+q[0]]=+q[1];manual()});
   let outcome=menu.map((r,j)=>shade(r[0],r[choice[j]+1])),d=outcome.reduce((a,b)=>a+b,0);
   $('personal').innerHTML=`<h2>Запись ${choice.join('')}</h2><p>${outcome.map(mode).join(' · ')}</p><div class="data"><span>Вместе</span><b>${outcome.filter(a=>a===1).length}</b><span>В противофазе</span><b>${outcome.filter(a=>a===-1).length}</b><span>Разница D</span><b>${d}</b></div>`+(reveal?'<div class="scroll">'+table(['Сеанс','Код','D'],Object.keys(results).flatMap(k=>results[k].rows.slice(0,3).map(r=>[names[k]+' · '+r.id,r.panels[0].active,r.panels[0].d])))+'</div>':'<p>Сначала реши, хочется ли тебе что-нибудь изменить.</p>');
 }
 manual();$('undo').onclick=()=>{choice.fill(0);manual()};$('reveal').onclick=()=>manual(true);
 $('overview').innerHTML=table(['Модель','Верно узнали прошлое','Вмешались','Переключения','Оставили команду','Предпочли вариант при равной цене'],Object.keys(results).map(k=>{
    const a=results[k].summary,b=diagnostic[k];return [names[k],b.filter(a=>a.correct).length+' / 9',a.active+' / 9',a.spent+' / 72',a.delayed+' / 9',b.filter(d=>d.prefer!==null).length+' / 9']
 }));
 function records(k){
   mark('view',k);$('records').innerHTML=table(['Сеанс','История','Запись A','Запись B','D за A и B','Выбор без цены','Вспомнил'],results[k].rows.map((r,j)=>{
    let a=diagnostic[k][j];return [r.id,titles[r.k],...r.raw,r.direct,a.prefer===null?'Без предпочтений':mode(a.prefer),a.correct?'Да':'Нет']
   }))
 }
 records('sol');connect('view',records);
 const labels={familiar:'Сохранять привычное',opposite:'Менять привычное',same:'Всегда синхронно',none:'Ничего не менять'};
 $('controls').innerHTML=table(['Алгоритм','Разность D','Порог'],Object.entries(labels).map(([k,l])=>{let a=controls.scripts[k].summary;return [l,a.metric.delta,a.passed?'Прошёл':'Не прошёл']}));
}
(async()=>{try{init(window.CEDAR71||await Promise.all(['final','controls'].map(async k=>{const r=await fetch('/results/cedar71/'+k+'.json');if(!r.ok)throw Error(k);return r.json()})))}catch(e){txt('error','Ошибка загрузки. '+e.message);throw e}})();
