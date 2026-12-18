'use strict';
const {app,BrowserWindow,nativeTheme,nativeImage}=require('electron');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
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
    // Xvfb may not support Viz surface readback. Verify the actual display
    // contains both the browser rim and the theme-specific SDK mark.
    const target=path.join(root,name+'.png');
    const end=Date.now()+8000;
    let rendered=false;
    while(Date.now()<end){
      await window.webContents.executeJavaScript('new Promise(r=>requestAnimationFrame(()=>r(true)))');
      execFileSync('scrot',['-o',target],{timeout:3000});
      const frame=nativeImage.createFromPath(target);
      assert(!frame.isEmpty());
      const {width,height}=frame.getSize();
      const bitmap=frame.toBitmap();
      const mint=Buffer.from([0xa5,0xc7,0x76,0xff]);
      const sdk=theme==='dark'?mint:Buffer.from([0x55,0x6b,0x24,0xff]);
      let left=0,right=0;
      for(let y=0;y<height;y++){
        const row=y*width*4,mid=row+width*2;
        if(bitmap.subarray(row,mid).includes(mint))left++;
        if(bitmap.subarray(mid,row+width*4).includes(sdk))right++;
      }
      if(left>12&&right>12){rendered=true;break;}
    }
    assert(rendered,'Missing rendered wordmark pixels for '+theme);
    console.log('README_RENDERED',theme);
  }
  window.destroy();
  app.quit();
}).catch(error=>{console.error(error);app.exit(1);});
