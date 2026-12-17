const {Store,createTextDocumentFromFs}=require('./tools/node_modules/plaxtony/lib/src/service/store');
const {TypeChecker}=require('./tools/node_modules/plaxtony/lib/src/compiler/checker');
const fs=require('fs');
const file=process.argv[2]||'work/local.galaxy';
const store=new Store(),doc=createTextDocumentFromFs(require('path').resolve(file));
for (const name of ['natives266965','nativeLib49357','nativeLib260208','libertyLib51307','other']) {
  const decl = createTextDocumentFromFs(require('path').resolve('work/'+name+'.inc'));
  store.updateDocument(decl);
  const includePath = ({natives266965:'natives',nativeLib49357:'nativelib_h',nativeLib260208:'nativelib',libertyLib51307:'libertylib'})[name];
  if(includePath)store.qualifiedDocuments.set('triggerlibs/'+includePath,new Map([[decl.uri,store.documents.get(decl.uri)]]));
}
store.updateDocument(doc);
const r=store.documents.get(doc.uri),checker=new TypeChecker(store);
console.log(file,r.statements.length,'parse',r.parseDiagnostics.length,'bind',r.bindDiagnostics.length)
const checks=checker.checkSourceFile(r,true);
const out=checks.map(x=>[x.line,x.messageText||x.message||String(x)]);
console.log(out.length,Object.keys(checks[0]||{}),out.slice(0,4));
fs.writeFileSync(file+'.checks.json',JSON.stringify(out));
