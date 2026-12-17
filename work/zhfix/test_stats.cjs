/* Run only the new, plain Galaxy declarations/routines from the packaged script,
   with in-memory stand-ins for players, bank data, labels and SC2 natives. */
const fs = require("fs"),assert=require("node:assert/strict"),vm=require("node:vm");
const s=fs.readFileSync(process.argv[2],"utf8");
const a=s.indexOf("bool sa3StatsLoaded = false;"),b=s.indexOf("bool sa3SoloStart=false;",a);
assert(a>0&&b>a);
const js=s.slice(a,b)
 .replace(/(?:bool|int)\[16\]\[16\] (\w+);/g,"var $1=matrix();")
 .replace(/(?:bool|int)\[16\] (\w+);/g,"var $1=Array(16).fill(0);")
 .replace(/^(?:int|void|text) (\w+)\(/gm,'function $1(')
 .replace(/([,(] ?)(?:int|bank|string|bool) /g,'$1')
 .replace(/^(\s*)(?:int|bank|bool) /gm,'$1var ');
const run=new vm.Script(js);
const rows=f=>Array.from({length:16},(_,i)=>f(i));
const matrix=()=>rows(()=>rows(()=>0));
const banks=rows(()=>({}));
let labels=0, errors=0,saves=0;
function match(active,mode,failed=-1) {
  let present=new Set(active);
  const world={
    matrix,PlayerStatus:p=>present.has(p)?1:0,PlayerType:p=>p<=12?2:3,
    Il11I1ll:{77:1,129:2},l11II11I1:3,MmLowCommitThreshold:{l11ll1l:mode},
    InputManager:rows(()=>({})),DefaultParticleGravity:rows(p=>({musicLoop:p,powerState:2})),
    AsymmetricKeyAlgorithm:{particleCount:{1:1,2:2}},
    BankExists:(_,p)=>Object.keys(banks[p]).length>0,BankLoad:(name,p)=>{assert.equal(name,'SA3FairLocal');assert(p>=1&&p<=12&&present.has(p));return banks[p]},
    c_bankOptionSignature:0,BankOptionSet:(b,i,on)=>assert(on),BankVerify:b=>b!==banks[failed],
    BankSectionCount:b=>Object.keys(b).length>0?1:0,BankValueIsType:(b,sect,key)=>Number.isInteger(b[key]),
    c_bankTypeInt:2,c_bankTypeFixed:0,BankValueGetAsInt:(b,sect,key)=>b[key],BankValueSetFromInt:(b,sect,key,v)=>{assert.equal(sect,'Player');b[key]=v},
    BankSave:b=>{assert(b!==banks[failed]);saves++},UIDisplayMessage:()=>errors++,c_messageAreaSubtitle:5,
    PlayerGroupHasPlayer:(group,p)=>present.has(p)&&(p%2===1?1:2)===group,
    PlayerGroupSingle:p=>p,StringToText:String,IntToText:String,StringExternal:String,
    c_triggerControlPropertyText:1,DialogControlSetPropertyAsText:(ctl,prop,v,text)=>{assert.equal(ctl.viewer,v);ctl.value=text;labels++}
  };
  run.runInNewContext(world);
  world.ll11lI1();world.ll11lI1();
  for(const viewer of active)for(const p of active){
    world.sa3RowReady[viewer][p]=true;
    world.sa3RatingLabel[viewer][p]={viewer};
    world.sa3ResultLabel[viewer][p]={viewer};
  }
  return world;
}
const all=Array.from({length:12},(_,i)=>i+1);
let w=match(all,1);
for (const p of all) {assert.equal(w.SA3_WinLoss(p),'0 / 0');assert.equal(w.SA3_StatText(p,true),'2500');assert.equal(w.SA3_StatText(p,false),'1')}
w.SA3_FinishStats(0,true);
assert.equal(labels,0);
w.SA3_FinishStats(1,true);
w.SA3_FinishStats(2,true);
assert.equal(labels,288);
for(const v of all)for(const p of all) {
  assert.equal(w.sa3RatingLabel[v][p].value,String(2500+(p%2===1?4:-5)+2*(p-2)));
  assert.equal(w.sa3ResultLabel[v][p].value,p%2===1?'1 / 0':'0 / 1');
}
let snapshot=JSON.stringify(banks);
for(const [players,mode] of [[all,3],[[1],1],[[7],3]]) {
  w=match(players,mode);w.SA3_FinishStats(2,true);assert.equal(JSON.stringify(banks),snapshot);
}
for(const mode of [2,4,5]){
  const old=structuredClone(banks);
  w=match([1,4,9,12],mode);w.SA3_FinishStats(2,false);w.SA3_FinishStats(1,false);
  for(const p of [1,4,9,12]) {
    assert.equal(banks[p].Rating,old[p].Rating);assert.equal(banks[p].GamesPlayed,old[p].GamesPlayed+1);
    const k=p%2===1?'Lost':'Won'; assert.equal(banks[p][k],(old[p][k]||0)+1);
  }
}
let prior=JSON.stringify(banks[12]);
banks[1].Rating=7999;banks[2].Rating=200;
w=match(all,1,12);w.SA3_FinishStats(1,true);
assert.equal(banks[1].Rating,8000);assert.equal(banks[2].Rating,200);
assert.equal(w.SA3_StatText(12,false),'--');assert.equal(errors,1);assert.equal(JSON.stringify(banks[12]),prior);
console.log("PASS: 12 viewers x 12 players, persistence, duplicate prevention, unsigned or invalid bank, no solo/sandbox writes, all modes, limits",{saves,labels});
