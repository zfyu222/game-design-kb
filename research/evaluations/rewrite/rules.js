// 只比较原稿和推荐案的明确结果。同一列表示能否一次同时达到目标。
const Rewrite = (() => {
 const meals = ['烧面板，守约给老杜','烧面板，把饺子分了','烧整桌，大家吃饱','吃冷饼，留下两块板'];
 const goals = ['带走全部铺盖','保车和全部铺盖','保桌和全部铺盖'];
 const versions = {
  O:['原稿','有桌就能推整车','桌面能承住车和全部铺盖。'],
  A:['A、C 稿','搭桥只能过空车','卸货，先推空车，铺盖另想办法。'],
  B:['B、D 稿','搭桥就得留下饭桌','借到盆可以弃车，漂走铺盖，另把桌子带走。'],
  E:['E 稿','桥头还得垫一块板','得留下桌板和擀面板，车才能上桥。'],
  F:['F 稿','过车要搭上一床被子','拿自己的铺盖垫沟，还是老杜那床打了八块补丁的？车一压就拔不出来了。']
 };
 function travel(version, meal) {
  const table = meal!==2, basin = meal!==1;
  const bridge = table && (version!=='E'||meal===3);
  const loaded = bridge && !['A','F'].includes(version);
  const keepTable = version==='B' && table && basin;
  const routes = ['挑被子扛，剩下的留下'];
  if (basin) routes.push(keepTable?'借盆，带桌和全部铺盖':'借盆漂走全部铺盖');
  if (bridge) routes.push(loaded?'搭桥推走整车铺盖':version==='F'?'舍一床，保车和其余铺盖':'推空车，再搬铺盖');
  // null 表示原稿没交代桌子能否另外带走。
  return {table,basin,bridge,loaded,routes,goals:[
   loaded||basin, loaded||(version==='A'&&bridge&&basin),
   !table?false:version==='B'?keepTable:null
  ]};
 }
 const back = ['没去后台','只问了签名','说她得自己领','答应代领'];
 const scripts = {
  O:['原稿','林岚直接发钱','后台答应过，林岚就直接把两份钱和存根交给你。'],
  A:['A、D、F 稿','凭条子代领','答应时拿到纸条。散场交给林岚，她才知道小满托你代领。'],
  B:['B 稿','当面签字担保','只要你肯签字说自己受托，林岚就给。没答应过也是如此。'],
  C:['C 稿','署名和付钱分开','公开报过名就能带走署名记录，拿到创作费还得交条。'],
  E:['E 稿','领钱还得公开报名字','林岚要你先在台上报出作者的名字，散场再拿条子。少一样都不行。']
 };
 function pay(version, talk, publicName, action) {
  const promise = talk===3, stay=action!==0;
  const sign = version==='B' && action===2;
  const slip = !['O','B'].includes(version) && action===2 && promise;
  const refused = version==='E'&&slip&&!publicName;
  const paid = stay && !refused && (version==='O'?promise:sign||slip);
  const proof = paid || (version==='C'&&action===2&&publicName);
  const known = publicName||sign||slip;
  return {fee:stay,paid,proof,known,slip,sign,
   invented:sign&&!promise,refused,
   unexplained:version==='O'&&paid};
 }
 return {meals, goals, versions, travel, back, scripts, pay};
})();
if(typeof module!=='undefined')module.exports=Rewrite;
