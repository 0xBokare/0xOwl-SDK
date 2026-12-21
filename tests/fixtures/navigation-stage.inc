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

await stage('close-during-delayed-navigation', async () => {
  await focus();
  await command('tab new');
  await command('open '+origin+'/closing');
  const closing=await until(()=>webContents.getAllWebContents().find(c=>c.getURL()===origin+'/closing'&&!c.isLoading()),'closing fixture');
  const client=await connect(['metadata','events']);
  await client.request('events.subscribe');
  const {tabId}=await client.request('tab.info');
  const prior=held.response;
  const loading=closing.loadURL(origin+'/held');
  loading.catch(()=>{});
  try {
    await until(()=>held.response&&held.response!==prior,'navigation held before tab closure');
    await until(()=>client.closed,'session ended during held load');
    await focus();
    await command('tab close '+tabId);
    await until(()=>closing.isDestroyed(),'closing guest destroyed');
    await assert.rejects(loading);
    await assert.rejects(client.request('page.title'));
    assert.equal(client.events.at(-1).event,'session.ended');
    assert(!client.events.some(e=>e.event==='page.loaded'));
    await focus();
    await command('open '+origin+'/');
    await until(()=>guest.getURL()===origin+'/'&&!guest.isLoading(),'original guest restored');
  } finally {
    if(held.response!==prior)held.response?.end();
  }
});
