 await stage('installed-saved-programs',async()=>{
  const project=path.join(process.env.OWL_SDK_PROJECT,'external');
  const workflow=JSON.parse(fs.readFileSync(path.join(project,'reviewed-records.json'),'utf8'));
  const site=http.createServer((req,res)=>{res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'});res.end(fs.readFileSync(path.join(project,'index.html')));});
  await new Promise((resolve,reject)=>site.once('error',reject).listen(8765,'127.0.0.1',resolve));
  try{
   for(const [lang,exe,file] of [['python',path.join(project,'.venv/bin/python'),'program.py'],['node','node','program.mjs'],['typescript','node','studio.mjs']]){
    await focus();await command('open '+workflow.origin+'/index.html?case='+lang);
    await until(()=>webContents.getAllWebContents().some(c=>c.getURL()===workflow.origin+'/index.html?case='+lang&&!c.isLoading()),'program document');
    const saved=await call('workflowLibrary',{action:'save',id:null,workflow});
    assert(saved.id);
    const pair=await issue(),script=path.join(project,file);
    const child=spawn('script',['-qefc',[exe,script,pair.socketPath,pair.instance,saved.id].map(JSON.stringify).join(' '),'/dev/null'],{cwd:project,stdio:['pipe','pipe','pipe']});
    let out='';
    child.stdout.on('data',x=>out+=x);child.stderr.on('data',x=>out+=x);
    const done=new Promise((resolve,reject)=>{child.once('error',reject);child.once('exit',resolve);});done.catch(()=>{});
    try{
     await until(()=>out.includes('One-use pairing code (hidden):'),'private prompt');
     child.stdin.write(pair.code+'\n');
     const review=dialog('allow','records-'+lang);await approvePending();await review;
     for(let n=0;n<4;n++)await dialog('allow');
     assert.equal(await done,0);
     assert(!out.includes(pair.code));
     const result=JSON.parse(fs.readFileSync(path.join(project,lang+'-program.json'),'utf8'));
     assert.deepEqual(result.processed,['one','two']);console.log('PROGRAM_PASS '+lang+' '+JSON.stringify(result));
     await until(async()=> (await status()).clients.length===0,'program disconnected');
     await shot('program-'+lang);
    }finally{if(child.exitCode===null)child.kill();await call('workflowLibrary',{action:'delete',id:saved.id});}
   }
  }finally{site.closeAllConnections();site.close();}
 });
