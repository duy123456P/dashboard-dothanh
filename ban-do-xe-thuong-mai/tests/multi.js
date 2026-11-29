const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader']});const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file:///home/user/dashboard-dothanh/ban-do-xe-thuong-mai/index.html');await p.waitForTimeout(6000);
const r=await p.evaluate(async()=>{const CV=window.__CV;const M=CV.multiBrandSites();CV.openBattle&&CV.openBattle();await new Promise(r=>setTimeout(r,1500));
const d=document.querySelector('#warDlg');const t=d?d.innerText:'';
return {sites:M.sites.length,branches:M.sites.reduce((a,m)=>a+m.brands.filter(c=>c.sharedRel!=='cùng địa chỉ').length,0),uv:M.unverified.map(m=>m.key+':'+m.brands.map(c=>c.name)),dn:M.sites.some(m=>m.key==='ĐT Đà Nẵng'),hasBranchTxt:/Chi nhánh khác địa chỉ/.test(t),stars:(d&&d.innerHTML.match(/Chi nhánh đại lý Đô Thành/g)||[]).length};});
console.log(JSON.stringify(r),errs);await b.close();})();
