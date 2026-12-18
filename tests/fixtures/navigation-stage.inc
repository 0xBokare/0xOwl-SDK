// Inserted into the disposable Electron harness before any fixture mutations.
await stage('installed-sdk-navigation', async () => {
  const project = path.join(process.env.OWL_SDK_PROJECT, 'external');
  for (const [language, exe, file] of [
    ['Python', path.join(project, '.venv/bin/python'), 'navigation.py'],
    ['Node', 'node', 'navigation.mjs'],
  ]) {
    const pair = await issue();
    const child = spawn(exe, [path.join(project,file), pair.socketPath, pair.instance, origin],
      {cwd:project, timeout:30000, stdio:['pipe','pipe','pipe']});
    let out = '';
    child.stdout.on('data', chunk => out += chunk);
    child.stderr.on('data', chunk => out += chunk);
    const done = new Promise((resolve,reject) => {
      child.once('error',reject);
      child.once('close',resolve);
    });
    done.catch(()=>{});
    try {
      child.stdin.end(pair.code + '\n');
      await approvePending();
      await dialog('allow','sdk-navigation-'+language);
      assert.equal(await done,0,language+' navigation failed');
      assert(!out.includes(pair.code));
      assert(out.includes('SDK_NAVIGATION_PASS '+language));
      await until(()=>guest.getURL()===origin+'/next'&&!guest.isLoading(),'SDK destination');
      await until(async()=> (await status()).clients.length===0,'SDK navigation cleanup');
      await focus();
      await command('open '+origin+'/');
      await until(()=>guest.getURL()===origin+'/'&&!guest.isLoading(),'SDK fixture restored');
      console.log('SDK_NAVIGATION_PASS '+language);
    } finally {
      if(child.exitCode===null)child.kill();
    }
  }
});
