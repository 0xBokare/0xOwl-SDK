'use strict';
const {app,BrowserWindow,nativeTheme}=require('electron');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve('browser-evidence');
app.whenReady().then(async()=>{
  const window=new BrowserWindow({width:1360,height:900,webPreferences:{
    sandbox:true,contextIsolation:true,nodeIntegration:false
  }});
  for(const theme of ['light','dark']){
    nativeTheme.themeSource=theme;
    const name='readmes-'+theme;
    await window.loadFile(path.join(root,name+'.html'));
    const images=await window.webContents.executeJavaScript(`(async()=>{
      await Promise.all(Array.from(document.images,i=>i.decode()));
      await document.fonts.ready;
      return Array.from(document.images,i=>i.currentSrc);
    })()`);
    assert.equal(images.length,2);
    const logo=theme==='light'?'bowl-sdk-logo.svg':'bowl-sdk-logo-dark.svg';
    const expected=['.browser/docs/branding/approved-logo.svg','docs/branding/'+logo];
    for(const [i,file] of expected.entries()){
      assert.equal(images[i],'data:image/svg+xml;base64,'+fs.readFileSync(file,'base64'));
    }
    const image=await window.webContents.capturePage();
    assert(!image.isEmpty());
    fs.writeFileSync(path.join(root,name+'.png'),image.toPNG());
  }
  window.destroy();
  app.quit();
}).catch(error=>{console.error(error);app.exit(1);});
