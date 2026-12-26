/* 내 카드: 지갑, 이번 달 실적, 어디서 어떤 카드, 찜, 최근 본 카드 */
(function(){
var X=CGX,$=X.$,D=X.D,mon=new Date(),mk=mon.getFullYear()+'-'+(mon.getMonth()+1),pv=new Date(mon.getFullYear(),mon.getMonth()-1,1),pk=pv.getFullYear()+'-'+(pv.getMonth()+1);
function use(){var u=X.S.get('use',{});return u&&typeof u==='object'&&!Array.isArray(u)?u:{}}
function val(id,k){var u=use();return u[id]&&+u[id][k]>0?+u[id][k]:0}
function put(id,k,v){var u=use();if(!u[id])u[id]={};u[id][k]=v;var o={};o[mk]=u[id][mk]||0;o[pk]=u[id][pk]||0;u[id]=o;X.S.set('use',u)}
function tier(c){var v=val(c.id,pk),k=0;c.T.forEach(function(t,i){if(v>=t)k=i+1});return k}
function links(k,none){var a=X.list(k);return a.length?'<ul class="glist">'+a.map(function(i){var c=X.by[i];return '<li><a href="'+X.url(i)+'"><b>'+X.esc(c.iss+' '+c.n)+'</b><span>'+X.esc(c.tag)+', 연회비 '+X.fee(c.fee)+'부터</span></a></li>'}).join('')+'</ul>':'<p class="note">'+none+'</p>'}
function best(cat,cs){
  var o=[];cs.forEach(function(c){if(c.calc===0)return;var k=tier(c),all=(c.r||[]).slice();(c.opt||[]).forEach(function(g){g.forEach(function(x){all=all.concat(x)})});
    var base=0,b=null;all.forEach(function(r){var t=r.t===undefined?1:r.t;if(t>k)return;if(r.base){if((c.bx||[]).indexOf(cat)<0)base=Math.max(base,r.r);return}
      if(r.c.indexOf(cat)<0)return;var at=function(v){return Array.isArray(v)?v[Math.max(0,Math.min(k,v.length)-1)]:v};var x=r.fix?{t:'한 번에 '+X.won(at(r.fix)),r:at(r.fix)/r.per*100}:{r:r.w?r.w/CardCalc.LITER*100:r.r,t:r.w?'리터당 '+r.w+'원':r.r+'%',cap:at(r.cap)};if(!b||x.r>b.r)b=x});
    if(b)o.push({c:c,r:b.r*(c.pv||1),t:b.t+(b.cap?', 월 '+X.won(b.cap)+'까지':'')});else if(base)o.push({c:c,r:base*(c.pv||1),t:'기본 '+base+'%'})});
  o.sort(function(a,b){return b.r-a.r});return o[0]}
function draw(){
  var cs=X.list('mine').map(function(i){return X.by[i]});
  $('#add').innerHTML='<option value="">카드 고르기</option>'+D.cards.filter(function(c){return cs.indexOf(c)<0}).map(function(c){return '<option value="'+c.id+'">'+X.esc(c.iss+' '+c.n)+'</option>'}).join('');
  $('#wallet').innerHTML=cs.length?'<ul class="res">'+cs.map(function(c){var v=val(c.id,mk),t=c.T.filter(function(x){return x>v})[0],top=t||c.T[c.T.length-1];
    return '<li style="--ic:'+c.col+'"><a href="'+X.url(c.id)+'">'+X.esc(c.iss+' '+c.n)+'</a><div class="row"><label>지난달 인정 실적<br><input type="number" inputmode="decimal" min="0" step="1" data-id="'+c.id+'" data-k="'+pk+'" value="'+(val(c.id,pk)/10000||'')+'"> 만원</label><label>이번 달 지금까지<br><input type="number" inputmode="decimal" min="0" step="1" data-id="'+c.id+'" data-k="'+mk+'" value="'+(v/10000||'')+'"> 만원</label></div>'+
    (c.T.length?'<div class="bar2"><i style="width:'+Math.min(100,v/top*100)+'%"></i></div><p>'+(t?'다음 달 '+X.won(t)+' 구간까지 '+X.won(t-v)+' 남았습니다.':'가장 높은 실적 구간을 채웠습니다.')+'</p>':'<p>실적을 채울 필요가 없는 카드입니다.</p>')+'<p class="small">실적에서 빠지는 것: '+X.esc(c.exc)+'</p><button type="button" class="btn" data-mine="'+c.id+'"></button></li>'}).join('')+'</ul>':'<p class="note">가지고 있는 카드를 골라 추가하세요. 카드 번호는 묻지 않습니다.</p>';
  X.$$('#wallet input').forEach(function(i){i.onchange=function(){put(i.dataset.id,i.dataset.k,Math.max(0,Math.round(+i.value*10000)||0));setTimeout(draw,0)}});
  var yes='',no=[];if(cs.length)D.cats.forEach(function(c){if(c[0]==='etc')return;var b=best(c[0],cs);if(b)yes+='<tr><td>'+c[2]+' '+c[1]+'</td><td><b>'+X.esc(b.c.n)+'</b></td><td>'+X.esc(b.t)+'</td></tr>';else no.push(c[1])});
  $('#where').innerHTML=cs.length?(yes?'<div class="tw"><table><thead><tr><th>쓰는 곳</th><th>꺼낼 카드</th><th>혜택</th></tr></thead><tbody>'+yes+'</tbody></table></div>':'<p class="note">지난달 실적으로 열린 할인이 없습니다. 지난달 인정 실적을 적었는지 확인하세요.</p>')+(yes&&no.length?'<p>할인되는 카드가 없는 곳: '+no.join(', ')+'</p>':'')+'<p class="small">위에 적은 지난달 실적을 기준으로 골랐습니다. 할인 브랜드와 시간은 카드 페이지에서 확인하세요.</p>':'<p class="note">카드를 추가하면 카페, 마트, 주유소에서 어떤 카드를 꺼내야 하는지 알려 드립니다.</p>';
  $('#saved').innerHTML=links('saved','찜한 카드가 없습니다.');$('#recent').innerHTML=links('recent','아직 본 카드가 없습니다.');X.sync();
}
$('#addBtn').onclick=function(){var v=$('#add').value;if(v)X.toggle('mine',v)};
document.addEventListener('cg:mine',draw);
$('#wipe').onclick=function(){if(!this.dataset.sure){this.dataset.sure=1;this.textContent='한 번 더 누르면 모두 지웁니다';return}['mine','saved','recent','use','compare','spend','filters'].forEach(function(k){try{localStorage.removeItem('cardgyeol.'+k)}catch(e){}});delete this.dataset.sure;this.textContent='저장한 내용 모두 지우기';draw();X.toast('모두 지웠습니다')};
draw();
})();
