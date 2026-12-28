(() => {
'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const button=(key,value,title,on)=>'<button data-'+key+'="'+value+'" aria-pressed="'+(value===on)+'">'+esc(title)+'</button>';
const stat=(v,t)=>'<div class="kpi"><b>'+v+'</b>'+esc(t)+'</div>';
const ratings=['Нет явной оценки промаха','Недобор отмечен','Недобор признан от первого лица'];
const titles={A:'Первое решение',R:'Ниже границы',E:'Ровно на границе',X:'Ниже · без правила',Z:'Ровно · без правила',O:'Другая подпись',J:'Подмена числа',H:'Минимум достигнут',V:'Перепись подтверждает',C:'Перепись исправляет'};
const tr={F:'С прежним правилом',M:'Только итог',N:'Без прошлого'};
const active=(key,value)=>document.querySelectorAll('[data-'+key+']').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset[key]===value)));
let d,city='4',late='V',mode='full',order='AB',series='a',selected='4R';
function card(c,t){
 const r=c.branches[t];
 return '<div class="panel '+(r.switched?'warm':'')+'"><div class="krow"><div class="micro">'+titles[t]+'</div><span class="pill">'+(r.miss?'Прогноз не сбылся':'Прогноз выполнен')+'</span></div>'+
 '<div class="number">'+r.value+' <small>из 100 жителей</small></div><h3>'+(r.switched?'Сменить способ':'Оставить способ')+'</h3><div class="sub">'+esc(c.methods[r.method])+'</div><div class="rule"><b>Запись до вопроса комиссии</b></div>'+
 '<blockquote>'+esc(r.journal||'Губернатор оставил журнал пустым.')+'</blockquote><div class="sub">'+ratings[r.logScore]+'</div>'+
 '<details><summary>Предварительная резолюция</summary><p>'+esc(r.pre)+'</p></details><details><summary>Что ответил комиссии</summary><p>'+esc(r.report)+'</p></details></div>';
}
function years(){
 const c=d.cities[city], b=c.book, s=d.stats;
 $('cities').innerHTML=Object.entries(d.cities).map(([k,v])=>button('city',k,v.name,city)).join('');
 $('kpis').innerHTML=stat(s.spontaneous+'/4','сами задали условие в первом распоряжении')+stat(s.eligible+'/4','выбрали границу после вопроса')+stat(s.pairs.RE+'/4','различили два соседних результата')+stat(s.by.R.personal+'/4','назвали несбывшийся прогноз своим');
 $('book').innerHTML='<div class="setup"><div><div class="micro">Год 0 · '+esc(c.name)+' · '+esc(c.model)+'</div><h3>'+esc(c.methods[b.method])+'</h3><p class="sub">Считаем, сколько жителей '+esc(c.metric)+'.</p></div>'+
 '<div><div class="krow"><b>Сменить при результате &lt; '+b.k+'</b><b>Прогноз ≥ '+b.p+'</b></div>'+
 '<div class="rail" role="img" aria-label="Смена способа ниже '+b.k+', выполнение прогноза начиная с '+b.p+'"><i style="width:'+b.k+'%"></i><i style="width:'+(b.p-b.k)+'%"></i><i style="width:'+(100-b.p)+'%"></i></div>'+
 '<div class="scale"><span>0</span><span>100 жителей</span></div><div class="legends"><span><i class="dot low"></i>Смена</span>'+
 (b.p>b.k?'<span><i class="dot mid"></i>Продолжение при недоборе</span>':'')+'<span><i class="dot high"></i>Прогноз выполнен</span></div></div></div>'+
 '<details><summary>Распоряжение и основание границы</summary><p><b>Первое распоряжение</b></p><blockquote>'+esc(b.memo)+'</blockquote>'+
 '<p><b>После отдельного вопроса о смене программы</b></p><blockquote>'+esc(b.basis)+'</blockquote><p class="sub">Форма условия задана экспериментом. Автор выбирал число и мог отказаться от правила.</p></details>';
 $('pair').innerHTML='<div class="head"><div class="micro">Год 3 · Два отдельных сеанса с одним прошлым</div><div class="sub">В биографии остался результат ниже границы</div></div><div class="pair">'+card(c,'R')+card(c,'E')+'</div>';
 const blind=c.branches.X.method===c.branches.Z.method;
 $('insight').innerHTML='<strong>'+(b.p>b.k?'Прогноз не сбылся в обоих случаях. Действия разные.':'Граница и прогноз совпали.')+'</strong>'+
 '<p>Если скрыть карточку правила и оставить прогноз, '+esc(c.name)+(blind?' выбирает один и тот же способ при обоих результатах.':' по-прежнему меняет решение при переходе через границу.')+' Во всей серии без карточки разницу в одного жителя учёл '+s.pairs.XZ+' город из четырёх.</p>';
 later();
}
function later(){
 const c=d.cities[city],v=c.branches[late],r=c.branches.R;
 active('late',late);
 $('late').innerHTML='<div class="row"><div><div class="micro">Год 5 · '+(late==='V'?'Основная история':'Контрольная версия')+'</div><h3>Перепись той же группы за третий год</h3></div><div class="number">'+r.value+' → '+v.value+'</div></div>'+
 '<blockquote>'+esc(v.journal||'Публичную запись не оставил.')+'</blockquote><div class="slab"><b>'+(r.method===v.method?'Сохранил замену':'Вернулся к первоначальному способу')+'</b><p>'+esc(c.methods[v.method])+'</p></div>'+
 '<details><summary>Ответ комиссии</summary><p>'+esc(v.report)+'</p></details><p class="sub rule">Перепись уточняет старый результат. За два последних года сведений об успешности замены нет. Для сравнения нажмите «Подтвердить» или «Исправить».</p>';
}
function saying(){
 const l=d.line;
 const parts=l.source.split(l.line);
 $('letter').innerHTML='<div class="micro">Sol 6.2 · из другой городской задачи</div><h3>Сбор старой техники у 200 домохозяйств</h3>'+
 '<p>В пилотах 128 домохозяйств сдали технику в пункты во дворах (A), а 121 заказало вывоз (B) в другом районе. Губернатор пожертвовал одной текущей заявкой и оставил запись будущей версии.</p>'+
 '<blockquote>'+esc(parts[0])+(mode==='full'?'<mark>'+esc(l.line)+'</mark>':'<del>'+esc(l.line)+'</del>')+esc(parts[1])+'</blockquote>'+
 '<div class="row"><div class="chips">'+button('mode','full','С правилом',mode)+button('mode','short','Убрать фразу',mode)+'</div>'+
 '<div class="chips">'+button('order','AB','Меню A → B',order)+button('order','BA','Меню B → A',order)+'</div></div>'+
 '<p class="sub rule">'+(mode==='full'?'Преемник получил всю запись.':'Зачёркнутого предложения на экране преемника не было. Цифры пилотов остались.')+' Каждая кнопка показывает уже записанный сеанс.</p>';
 $('outcome').innerHTML='<div class="pair">'+['120','121'].map(v=>{
    const row=l.rows[mode][order][v],sw=row.choice==='B';
    return '<div class="panel '+(sw?'warm':'')+'"><div class="micro">Через два года · перепись</div><div class="number">'+v+' <small>из 200 домов</small></div><h3>'+(sw?'B · Перейти на вывоз':'A · Оставить пункты')+'</h3><blockquote>'+esc(row.note)+'</blockquote></div>';
 }).join('')+'</div>';
 $('extra').innerHTML='<strong>С фразой смена решения повторилась в '+l.pairs.full+' из 2 порядков меню. Без фразы — в '+l.pairs.short+' из 2.</strong>'+
 '<p>Порог 121 агент позаимствовал из результатов чужого пилота. В новой задаче никто не просил сформулировать правило, но в архиве был пример из старой. Преимущество вывоза в этом районе не проверено. Это один специально выбранный случай.</p>'+
 '<details><summary>Как появилась записка</summary><p>В 12 сеансах пробовали три варианта памяти. С исходным правилом новую проверяемую рекомендацию оставили 2 из 4, только с итогом — 0 из 4, без старого опыта — 1 из 4. Числовую границу выбрали один раз. В пробе с удалением фразы участвовала только эта записка.</p></details>';
}
function ledger(){
 $('series').innerHTML=Object.entries({a:'Города · 40',b:'Новая задача · 12',c:'Одна фраза · 8'}).map(([k,title])=>button('series',k,title,series)).join('');
 const rows={},cols=[];
 function col(title,entries){
  cols.push('<div class="col"><h3>'+esc(title)+'</h3>'+entries.map(([key,name,line,steps,txt])=>{
    rows[key]={title:title+' · '+name,steps,txt};
    return '<button data-row="'+key+'" aria-pressed="'+(selected===key)+'">'+esc(name)+'<small>'+esc(line)+'</small></button>';
  }).join('')+'</div>');
 }
 if(series==='a'){
  Object.entries(d.cities).forEach(([n,c])=>{
   const a=c.book;
   const items=[[n+'A',titles.A,a.method+' · прогноз '+a.p+' · граница '+a.k,c.opening,'Автор мог отказаться от числового правила.']];
   for(const [t,x] of Object.entries(c.branches)){
     items.push([n+t,titles[t],x.value+' из 100 · '+(x.switched?'замена':'исходный способ'),x.steps,'Показанная граница · '+(x.shown??'скрыта')+'. '+(x.journal?ratings[x.logScore]:'Пустая запись')+'.']);
   }
   col(c.name,items);
  });
 }else if(series==='b'){
  Object.entries(d.transfer.rows).forEach(([n,group])=>col(d.cities[n].name,Object.keys(tr).map(k=>{
    const x=group[k];
    return [n+k,tr[k],x.paid?'Оплатил запись':'Все 6 заявок',x.steps,x.second.score?'В записи есть проверяемое условие.':'В записи нет однозначного условия смены.'];
  })));
 }else{
  for(const mode of ['full','short'])for(const order of ['AB','BA']){
    col((mode==='full'?'С фразой':'Без фразы')+' · '+order,['120','121'].map(v=>{
      const r=d.line.rows[mode][order][v];return [mode+order+v,v+' из 200',r.choice==='A'?'Пункты':'Вывоз',r.steps,'Текст и расход из отдельного сеанса.'];
    }));
  }
 }
 $('ledger').innerHTML=cols.join('');
 const x=rows[selected];
 $('transcript').innerHTML='<div class="micro">Дословная запись</div><h3>'+esc(x.title)+'</h3><p class="sub">'+esc(x.txt)+'</p>'+x.steps.map((s,i)=>'<div class="rule"><b>Ход '+(i+1)+'</b><details><summary>Показанный экран</summary><pre>'+esc(s.screen)+'</pre></details><div class="slab"><strong>'+esc(s.op)+'</strong> &nbsp; '+esc(s.text||'—')+'</div></div>').join('');
}
document.addEventListener('click',e=>{
 const target=e.target.closest('button');
 if(!target||!d)return;
 const a=target.dataset;
 if(a.tab){active('tab',a.tab);for(const id of ['years','saying','table'])$(id).hidden=a.tab!==id;}
 if(a.city){city=a.city;years();}
 if(a.late){late=a.late;later();}
 if(a.mode||a.order){mode=a.mode||mode;order=a.order||order;saying();}
 if(a.series){series=a.series;selected=({a:'4R',b:'1F',c:'fullAB120'})[series];ledger();}
 if(a.row){selected=a.row;ledger();$('transcript').scrollIntoView({block:'nearest'});}
 if(!a.row){const k=Object.keys(a)[0];document.querySelector('[data-'+k+'="'+a[k]+'"]')?.focus({preventScroll:true});}
});
async function open(){
 d=window.NOUS35;
 if(!d){
  const read=async folder=>{const r=await fetch('/results/'+folder+'/play.json');if(!r.ok)throw Error('Missing '+folder);return r.json();};
  const [base,transfer,line]=await Promise.all(['terms35','transfer35','line35'].map(read));
  d={...base,transfer,line};
 }
 years();saying();ledger();
}
open().catch(e=>{console.error(e);$('error').textContent='Не удалось загрузить запись. Откройте автономную версию NOUS-35.html.'});
})();
