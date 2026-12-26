/* build.py가 부릅니다. 표에 쓸 예상 할인액을 사이트와 같은 계산식으로 만듭니다. */
const E=require('./static/engine.js'),d=JSON.parse(require('fs').readFileSync(0,'utf8')),by={},o={cards:{},pairs:[],abroad:{}};
d.cards.forEach(c=>by[c.id]=c);
for(const c of d.cards){o.cards[c.id]=d.prof.map(p=>E.calc(c,p[2]));if(c.calc!==0)o.abroad[c.id]=E.calc({...c,T:[]},{overseas:1e6}).month}
for(const [a,b] of d.pairs){const sp=d.prof[2][2],r=E.pair(by[a],by[b],sp);o.pairs.push({net:r.net,one:E.calc(by[a],sp).net,to:Object.keys(r.as)})}
console.log(JSON.stringify(o));
