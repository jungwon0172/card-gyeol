/* 카드 비교: 바로 고르기, 가장 좋은 값 강조, 링크 복사, 이미지 저장 */
(function(){
var X=CGX,$=X.$,D=X.D,E=CardCalc;
var url=new URLSearchParams(location.search).get('ids');
if(url){var ids=url.split(',').filter(function(i,n,a){return Object.prototype.hasOwnProperty.call(X.by,i)&&a.indexOf(i)===n}).slice(0,3);if(ids.length)X.S.set('compare',ids);history.replaceState(null,'',location.pathname)}
var rows=[];
function draw(){
  var ids=X.list('compare').slice(0,3),h='';
  for(var i=0;i<3;i++)h+='<label class="small">카드 '+(i+1)+'<br><select data-i="'+i+'"><option value="">고르기</option>'+D.cards.map(function(c){return '<option value="'+c.id+'"'+(ids[i]===c.id?' selected':'')+'>'+X.esc(c.iss+' '+c.n)+'</option>'}).join('')+'</select></label>';
  $('#pick').innerHTML=h;
  X.$$('#pick select').forEach(function(s){s.onchange=function(){var a=X.$$('#pick select').map(function(x){return x.value}).filter(Boolean);X.S.set('compare',a.filter(function(v,n){return a.indexOf(v)===n}));draw()}});
  $('#acts').hidden=$('#out').hidden=!ids.length;$('#empty').hidden=!!ids.length;if(!ids.length)return;
  var cs=ids.map(function(i){return X.by[i]}),R=D.prof.map(function(p){return cs.map(function(c){return E.calc(c,p[2])})});
  rows=[['연회비',cs.map(function(c){return X.fee(c.fee)+'부터'}),cs.map(function(c){return -c.fee})],
    ['발급',cs.map(function(c){return c.st==='stop'?'발급 중단':c.st==='check'?'확인 필요':'상품 안내 확인'})],
    ['처음 필요한 전월 실적',cs.map(function(c){return c.nomin?'기본 할인은 없음':c.T.length?X.fee(c.T[0]):'없음'}),cs.map(function(c){return c.nomin?0:-(c.T[0]||0)})]];
  D.prof.forEach(function(p,k){rows.push([p[1]+' 쓸 때 연 순이익',R[k].map(function(r){return r?(r.net<0?'손해 '+X.won(-r.net):X.won(r.net)):'계산 불가'}),R[k].map(function(r){return r?r.net:null})])});
  rows.push(['할인받은 금액의 실적 인정',cs.map(function(c){return c.dxt})],['대표 혜택',cs.map(function(c){return c.tag})],['혜택과 월 한도',cs.map(function(c){return c.rows.map(function(r){return r[0]+': '+r[1]+' (한도 '+r[2]+')'}).join('\n')})],['이런 사람은 피하세요',cs.map(function(c){return c.lose})],['정보 신뢰',cs.map(function(c){return c.gt})]);
  $('#out').innerHTML='<table style="--n:'+cs.length+'"><thead><tr><th scope="col">항목</th>'+cs.map(function(c){return '<th scope="col" style="border-top:5px solid '+c.col+';white-space:normal"><a href="'+X.url(c.id)+'">'+X.esc(c.iss+' '+c.n)+'</a></th>'}).join('')+'</tr></thead><tbody>'+rows.map(function(r){
    var v=r[2]&&r[2].filter(function(x){return x!==null}),b=v&&v.length>1?Math.max.apply(0,v):null,same=v&&v.every(function(x){return x===v[0]});
    return '<tr><th scope="row">'+r[0]+'</th>'+r[1].map(function(t,i){var hit=b!==null&&!same&&r[2][i]===b;return '<td'+(hit?' class="best"':'')+'>'+X.esc(t).replace(/\n/g,'<br>')+(hit?' <span class="bd">가장 유리</span>':'')+'</td>'}).join('')+'</tr>'}).join('')+'</tbody></table>';
}
$('#copy').onclick=function(){var u=location.origin+location.pathname+'?ids='+X.list('compare').slice(0,3).join(',');function no(){prompt2(u)}if(navigator.clipboard)navigator.clipboard.writeText(u).then(function(){X.toast('비교 링크를 복사했습니다')},no);else no()};
function prompt2(u){var i=$('#link');i.hidden=false;i.value=u;i.select();X.toast('아래 주소를 길게 눌러 복사하세요')}
$('#img').onclick=function(){
  var ids=X.list('compare').slice(0,3),n=ids.length,use=rows.filter(function(r){return !/혜택과|피하/.test(r[0])}),cw=250,lw=210,W=lw+cw*n+40,cv=document.createElement('canvas'),g=cv.getContext('2d'),F='"Pretendard Variable",sans-serif';
  function wrap(t,w){var o=[],l='';t.split('').forEach(function(ch){if(g.measureText(l+ch).width>w){o.push(l);l=ch.trim()}else l+=ch});if(l)o.push(l);return o}
  g.font='600 17px '+F;var hs=use.map(function(r){return Math.max(wrap(r[0],lw-20).length,Math.max.apply(0,r[1].map(function(t){return wrap(t,cw-24).length})))*25+22}),H=170+hs.reduce(function(a,b){return a+b},0)+50;
  cv.width=W*2;cv.height=H*2;g.scale(2,2);g.fillStyle='#F7F5F0';g.fillRect(0,0,W,H);g.fillStyle='#14171F';g.fillRect(0,0,W,64);g.fillStyle='#C9A24B';g.fillRect(0,61,W,3);g.fillStyle='#fff';g.font='800 22px '+F;g.fillText('카드결 카드 비교',20,40);
  g.fillStyle='#14171F';ids.forEach(function(id,i){var c=X.by[id];g.font='800 18px '+F;wrap(c.iss+' '+c.n,cw-24).slice(0,3).forEach(function(t,k){g.fillText(t,20+lw+cw*i+8,100+k*25)})});
  var y=165;use.forEach(function(r,k){g.fillStyle=k%2?'#F7F5F0':'#EDE9DE';g.fillRect(20,y,W-40,hs[k]);g.fillStyle='#14171F';g.font='700 16px '+F;wrap(r[0],lw-20).forEach(function(t,j){g.fillText(t,30,y+27+j*25)});g.font='600 17px '+F;r[1].forEach(function(t,i){wrap(t,cw-24).forEach(function(s,j){g.fillText(s,20+lw+cw*i+8,y+27+j*25)})});y+=hs[k]});
  g.font='500 14px '+F;g.fillStyle='#525866';g.fillText('최대 예상치입니다. '+D.date+' 기준, card-gyeol.vercel.app',20,H-18);
  cv.toBlob(function(b){var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='카드결-비교.png';a.click();setTimeout(function(){URL.revokeObjectURL(a.href)},5000);X.toast('이미지를 저장했습니다')});
};
draw();
})();
