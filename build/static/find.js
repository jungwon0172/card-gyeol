/* 내 카드 찾기: 질문 5개 추천, 금액 직접 입력, 본전, 두 장 조합 */
(function(){
var X=CGX,$=X.$,$$=X.$$,D=X.D,E=CardCalc,C={};D.cats.forEach(function(c){C[c[0]]=c});
var pool=function(){var inc=$('#incCheck').checked;return D.cards.filter(function(c){return c.calc!==0&&c.st!=='stop'&&(inc||c.st!=='check')})};
function amt(){var o={};$$('#amts input').forEach(function(i){var v=Math.round(+i.value*10000);if(v>0)o[i.name]=v});return o}
function sum(o){return Object.keys(o).reduce(function(a,k){return a+o[k]},0)}
function fill(sp){$$('#amts input').forEach(function(i){i.value=sp[i.name]?+(sp[i.name]/10000).toFixed(1):''});total()}
function total(){var s=sum(amt());$('#total').textContent='합계 월 '+X.won(s);X.S.set('spend',amt());return s}
function why(c,r){
  var t=Object.keys(r.by).filter(function(k){return r.by[k]>=100}).sort(function(a,b){return r.by[b]-r.by[a]}).slice(0,3).map(function(k){return C[k][1]+' '+X.won(r.by[k])});
  return (t.length?t.join(', ')+' 할인. ':'')+(c.T.length?(r.tier?'전월 실적 조건을 채웁니다.':'실적 조건을 못 채워 기본 할인만 계산했습니다.'):'실적 조건이 없습니다.')+(r.need?(r.tier?' 인정 실적이 '+X.won(r.need)+' 더 쌓이면 월 한도가 커집니다.':' 첫 조건까지 인정 실적 '+X.won(r.need)+'이 모자랍니다.'):'')}
function li(c,r,sp,extra){var ev=E.even(c,sp);
  return '<li style="--ic:'+c.col+'"><a href="'+X.url(c.id)+'">'+X.esc(c.iss+' '+c.n)+'</a>'+(c.st==='check'?' <span class="bd check">발급 여부 확인 필요</span>':'')+'<div class="big">'+(r.net<0?'연 '+X.won(-r.net)+' 손해':'연 '+X.won(r.net)+' 이득')+'</div><div class="small">월 최대 '+X.won(r.month)+' 할인, 연회비 '+X.fee(c.fee)+' 뺀 금액</div><p>'+why(c,r)+(extra||'')+'</p><p class="small">'+(ev?'같은 소비 비율이면 한 달 약 '+X.won(ev)+'부터 연회비를 넘깁니다.':'한 달 300만원을 써도 연회비를 넘기지 못하는 소비입니다.')+'</p><button type="button" class="btn" data-cmp="'+c.id+'"></button></li>'}
function rank(sp){return pool().map(function(c){return{c:c,r:E.calc(c,sp)}}).sort(function(a,b){return b.r.net-a.r.net})}
function show(){
  var sp=amt();if(total()<10000){$('#out').innerHTML='<p class="note">한 곳 이상 금액을 넣어 주세요.</p>';return}
  var l=rank(sp);$('#out').innerHTML='<h2>내 소비에 맞는 순서</h2><ol class="res">'+l.slice(0,5).map(function(x){return li(x.c,x.r,sp)}).join('')+'</ol><p class="small">할인 브랜드와 시간대를 모두 맞췄을 때의 최대 예상치입니다. <a href="method.html">계산 방법</a></p>';
  X.sync();fillPair(l);
}
function fillPair(l){
  var a=$('#p1'),b=$('#p2');if(l&&!a.dataset.touched){a.value=l[0].c.id;var n=l.filter(function(x){return !x.c.T.length||x.c.id==='samsung-id-simple'||x.c.id==='kb-wesh-all'})[0];if(n&&n.c.id!==a.value)b.value=n.c.id;else b.value=l[1].c.id}
}
function pair(){
  var sp=amt(),a=X.by[$('#p1').value],b=X.by[$('#p2').value],o=$('#pairOut');
  if(sum(sp)<10000){o.innerHTML='<p class="note">위에 소비 금액을 먼저 넣어 주세요.</p>';return}
  if(a===b){o.innerHTML='<p class="note">서로 다른 카드 두 장을 골라 주세요.</p>';return}
  var r=E.pair(a,b,sp),ra=E.calc(a,sp),rb=E.calc(b,sp),one=ra.net>=rb.net?[a,ra]:[b,rb],d=r.net-one[1].net;
  var g=function(on){var l=Object.keys(sp).filter(function(c){return !!r.as[c]===on}).map(function(c){return C[c][2]+' '+C[c][1]});return l.length?l.join(', '):'쓰지 않음'};
  o.innerHTML='<div class="box g"><h3>'+(d>0?'두 장으로 나누면 한 해 '+X.won(d)+' 더 이득입니다':'한 장만 쓰는 편이 낫습니다')+'</h3><p><b>'+X.esc(a.n)+'</b>로 결제: '+g(false)+'</p><p><b>'+X.esc(b.n)+'</b>로 결제: '+g(true)+'</p><p>두 장 합계 연 '+X.won(r.net)+', '+X.esc(one[0].n)+' 한 장이면 연 '+X.won(one[1].net)+'입니다. 연회비는 뺀 금액입니다.</p></div>';
}
/* 질문 5개 */
$('#quiz').onsubmit=function(e){e.preventDefault();
  var v=function(n){var x=$('[name='+n+']:checked');return x?x.value:null},tot=+v('q1')*10000,pl=$$('[name=q2]:checked').map(function(x){return x.value});
  var sp={},base=D.prof[v('q1')==='100'?2:v('q1')==='50'?1:0][2],k,s=0;
  for(k in base){sp[k]=base[k]*(pl.length?(pl.indexOf(k)>=0?1:.45):1)}
  pl.forEach(function(p){sp[p]=Math.max(sp[p]||0,tot*.18)});
  if(v('q4')==='y')sp.overseas=tot*.2;
  for(k in sp)s+=sp[k];for(k in sp)sp[k]=Math.round(sp[k]*tot/s/1000)*1000;
  fill(sp);
  var easy=v('q3')==='n',max=+v('q5'),l=pool().filter(function(c){return c.fee<=max&&(!easy||c.nomin)}).map(function(c){
    var r=E.calc(c,sp);return{c:c,r:r}}).sort(function(a,b){return b.r.net-a.r.net}).slice(0,3);
  $('#quizOut').innerHTML=l.length?'<h2>이 세 장부터 보세요</h2><ol class="res">'+l.map(function(x){return li(x.c,x.r,sp,easy?' 실적을 챙기지 않아도 되는 카드만 골랐습니다.':'')}).join('')+'</ol><p class="small">답을 바탕으로 짐작한 소비입니다. 아래에서 금액을 고치면 더 정확해집니다.</p>':'<p class="note">조건에 맞는 카드가 없습니다. 연회비 상한을 올려 보세요.</p>';
  X.sync();$('#quizOut').scrollIntoView({block:'start'});
};
$$('[name=q2]').forEach(function(c){c.onchange=function(){if($$('[name=q2]:checked').length>3){c.checked=false;X.toast('세 곳까지 고를 수 있습니다')}}});
$('#amts').oninput=total;$('#go').onclick=show;$('#incCheck').onchange=show;$$('[data-prof]').forEach(function(b){b.onclick=function(){fill(D.prof[+b.dataset.prof][2]);show()}});
['p1','p2'].forEach(function(i){$('#'+i).innerHTML=D.cards.filter(function(c){return c.calc!==0&&c.st!=='stop'}).map(function(c){return '<option value="'+c.id+'">'+X.esc(c.iss+' '+c.n)+'</option>'}).join('');$('#'+i).onchange=function(){$('#p1').dataset.touched=1}});
$('#p2').value='lotte-loca-likit20';$('#pairGo').onclick=pair;
var old=X.S.get('spend',null),o2={};if(old&&typeof old==='object')for(var z in old)if(C[z]&&+old[z]>0)o2[z]=+old[z];fill(Object.keys(o2).length?o2:D.prof[1][2]);
})();
