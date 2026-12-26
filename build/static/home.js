/* 첫 화면: 검색, 겹쳐 고르는 필터, 정렬, 카드·목록 보기 */
(function(){
var X=CGX,$=X.$,$$=X.$$,ul=$('#cards');if(!ul)return;
var tiles=$$('.tile',ul),f=X.S.get('filters',null)||{},q=$('#q'),so=$('#sort'),st=$('#hideStop');
var cats=Array.isArray(f.c)?f.c:[],view=X.S.get('view',matchMedia('(max-width:640px)').matches?'list':'card');
function norm(s){return String(s).toLowerCase().replace(/[\s.:·]+/g,'')}
function draw(){
  var w=q.value.trim().split(/\s+/).map(norm).filter(Boolean),n=0;
  var l=tiles.slice();
  if(so.value)l.sort(function(a,b){return so.value==='date'?b.dataset.date.localeCompare(a.dataset.date):a.dataset[so.value]-b.dataset[so.value]});
  l.forEach(function(t){var d=t.dataset,k=norm(d.kw),c=d.cats.split(' ');
    var ok=w.every(function(x){return k.indexOf(x)>=0})&&cats.every(function(x){return x==='cheap'?+d.fee<=10000:c.indexOf(x)>=0})&&!(st.getAttribute('aria-pressed')==='true'&&d.st==='stop');
    t.hidden=!ok;if(ok)n++;ul.appendChild(t)});
  $$('[data-cat]').forEach(function(b){b.setAttribute('aria-pressed',cats.indexOf(b.dataset.cat)>=0)});
  $('#count').textContent=n+'종';$('#none').hidden=!!n;X.S.set('filters',{c:cats,s:so.value,h:st.getAttribute('aria-pressed')==='true'});
}
function setView(){document.body.classList.toggle('view-list',view==='list');$('#view').textContent=view==='list'?'카드로 보기':'목록으로 보기'}
if(typeof f.s==='string'&&[].some.call(so.options,function(o){return o.value===f.s}))so.value=f.s;st.setAttribute('aria-pressed',f.h===true);
q.oninput=draw;so.onchange=draw;st.onclick=function(){st.setAttribute('aria-pressed',st.getAttribute('aria-pressed')!=='true');draw()};
$$('[data-cat]').forEach(function(b){b.onclick=function(){var i=cats.indexOf(b.dataset.cat);i<0?cats.push(b.dataset.cat):cats.splice(i,1);draw()}});
$('#reset').onclick=function(){cats=[];q.value='';so.value='';st.setAttribute('aria-pressed','false');draw()};
$('#view').onclick=function(){view=view==='list'?'card':'list';X.S.set('view',view);setView()};
setView();draw();
})();
