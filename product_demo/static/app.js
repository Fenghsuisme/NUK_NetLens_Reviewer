const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];
const state = {data:null, currentReport:null, selectedPlan:null, generatedFiles:[], repairedFiles:[], uploadedFiles:[], currentFiles:[], lastScan:null, lastCompletedScan:null, lastCompletedFiles:[], lastCompletedKind:'', lastCompletedPrompt:'', viewingRepair:false};
const money = n => `NT$ ${Number(n||0).toLocaleString('zh-TW')}`;
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const timeText = value => {try{return new Date(value).toLocaleString('zh-TW',{year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'});}catch{return value||'—';}};
const planFor = id => (state.data?.plans||[]).find(x=>x.id===id) || state.data?.plans?.[0];

async function api(path, options={}) {
  const response = await fetch(path,{headers:{'Content-Type':'application/json'},...options});
  let payload={}; try{payload=await response.json();}catch{}
  if(!response.ok) throw new Error(payload.error||`伺服器回應 ${response.status}`);
  return payload;
}
function toast(message){const el=$('#toast');el.textContent=message;el.classList.add('show');clearTimeout(toast.timer);toast.timer=setTimeout(()=>el.classList.remove('show'),2600);}
function openModal(id){const el=$(`#${id}`);document.body.append(el);el.classList.remove('hidden');document.body.style.overflow='hidden';}
function closeModal(id){$(`#${id}`).classList.add('hidden');if(!$('.modal-backdrop:not(.hidden)'))document.body.style.overflow='';}
function navigate(view){
  $$('.view').forEach(el=>el.classList.toggle('active',el.id===`view-${view}`));
  $$('.nav-link').forEach(el=>el.classList.toggle('active',el.dataset.view===view));
  window.scrollTo({top:0,behavior:'smooth'});
}
function activeReport(){return state.currentReport || null;}
function renderReport(){
  const report=activeReport(); state.currentReport=report;
  if(!report){
    $('#report-project').textContent='尚未提交程式';$('#report-date').textContent='尚未檢測';
    $('#issue-total').textContent='—';$('#critical-count').textContent='—';$('#warning-count').textContent='—';$('#safe-count').textContent='—';
    $('#file-count').textContent='—';$('#scan-duration').textContent='—';$('#risk-donut').style.background='conic-gradient(#e7edf2 0 100%)';
    $('#finding-list').innerHTML='<div class="empty-state"><div class="empty-icon">⌕</div><strong>尚無檢測結果</strong><p>提交程式並完成檢測後，結果會顯示在這裡。</p></div>';
    $('#finding-footnote').textContent='等待提交程式';$('#donut-label').textContent='尚無結果';
    $('#summary-card').classList.remove('is-clear','is-risk');$('#verdict').classList.add('hidden');renderBadge(null);return;
  }
  const demo=report.source==='demo';
  $('#report-project').textContent=report.project_name||'我的專案';
  $('#report-date').textContent=report.source==='simulation'?'模擬報告':demo?'範例報告':timeText(report.created_at);
  const crit=Number(report.critical||0), warn=Number(report.warning||0), safe=Number(report.filtered||0), total=crit+warn;
  $('#issue-total').textContent=total===0?'✓':total;
  $('#donut-label').textContent=total===0?'全部通過':crit?'項需要處理':'項建議檢查';
  $('#summary-card').classList.toggle('is-clear',total===0);$('#summary-card').classList.toggle('is-risk',crit>0);
  const verdict=$('#verdict');
  verdict.className=`verdict ${total===0?'clear':crit?'risk':'warn'}`;
  verdict.innerHTML=total===0?'<b>✓ 可以安心上線</b><span>本次檢測沒有發現待處理的風險。</span>':crit?`<b>建議先修正再上線</b><span>有 ${crit} 個紅燈項目，可能導致資料外洩或網站被入侵。</span>`:`<b>上線前請再確認</b><span>有 ${warn} 個黃燈項目，建議人工檢查。</span>`;
  renderBadge(report);
  $('#critical-count').textContent=crit;$('#warning-count').textContent=warn;$('#safe-count').textContent=safe;
  $('#file-count').textContent=report.files_scanned||0;
  const seconds=Number(report.elapsed_sec||0);
  $('#scan-duration').textContent=report.source==='simulation'?'約 11 秒（模擬）':demo?'2 分 21 秒':(seconds>=60?`${Math.floor(seconds/60)} 分 ${Math.round(seconds%60)} 秒`:`${seconds.toFixed(1)} 秒`);
  const redPct=total?crit/Math.max(total,1)*100:0, amberPct=total?warn/Math.max(total,1)*100:0;
  $('#risk-donut').style.background=`conic-gradient(var(--red) 0 ${redPct}%,var(--amber) ${redPct}% ${redPct+amberPct}%,var(--green) ${redPct+amberPct}% 100%)`;
  let findings=report.findings||[];
  if(!findings.length){$('#finding-list').innerHTML='<div class="empty-state"><div class="empty-icon">✓</div><strong>目前沒有待處理項目</strong><p>仍建議在上線前人工確認重要流程。</p></div>';$('#finding-footnote').textContent=report.summary_note||'本次掃描未顯示待處理問題';return;}
  $('#finding-list').innerHTML=findings.slice(0,5).map((f,i)=>`<article class="finding">
    <span class="risk-label ${f.severity==='critical'?'critical':'warning'}">${f.severity==='critical'?'紅燈':'黃燈'}</span>
    <div class="finding-main"><div class="finding-title">${esc(f.title)}</div>${f.impact?`<p class="finding-impact">${esc(f.impact)}</p>`:''}<div class="finding-meta"><span>${esc(f.file||'')}</span><i class="sep">·</i><span>第 ${esc(f.line||'—')} 行</span><i class="sep">·</i><span>${esc(f.category||'')}</span>${f.source?`<i class="sep">·</i><span>${esc(f.source)}</span>`:''}${f.confidence!=null?`<i class="sep">·</i><span>信心度 ${(Number(f.confidence)*100).toFixed(1)}%</span>`:''}</div></div>
    <button class="fix-button" data-fix="${i}">取得修復提示詞</button></article>`).join('')+(findings.length>5?`<div class="more-findings">另有 ${findings.length-5} 個項目，請查看完整報告</div>`:'');
  $('#finding-footnote').textContent=report.summary_note||`${findings.length} 個項目｜請優先處理紅燈，黃燈建議人工複查`;
}
function renderBadge(report){
  const passed=!!report&&report.source==='netlens'&&Number(report.critical||0)+Number(report.warning||0)===0;
  const status=$('#badge-status');status.classList.toggle('passed',passed);status.textContent=passed?'✓ 已通過':report?'尚未通過':'尚未檢測';
  $('#badge-mark').classList.toggle('passed',passed);$('#badge-mark').textContent=passed?'✓':'N';
  $('#badge-note').textContent=passed?`「${report.project_name||'我的專案'}」已通過 NetLens 檢測，可取得資安自主檢測紀錄（有效 90 天）；上線前別忘了個資法檢核。`:report?'修正紅燈與黃燈項目並重新檢測，即可取得資安自主檢測紀錄。':'完成一次沒有紅燈、黃燈的檢測，即可取得資安自主檢測紀錄。';
}
function openFullReport(){
  const report=activeReport();if(!report){toast('請先完成一次檢測。');return;}
  const crit=Number(report.critical||0),warn=Number(report.warning||0),findings=report.findings||[];
  $('#full-report-title').textContent=`${report.project_name||'我的專案'}｜檢測報告`;
  $('#full-report-meta').textContent=`${timeText(report.created_at)}・掃描 ${report.files_scanned||0} 個檔案・${report.model||'NetLens'}`;
  $('#full-report-summary').innerHTML=`<div class="sum red ${crit?'':'zero'}"><b>${crit}</b><span>立即處理</span></div><div class="sum amber ${warn?'':'zero'}"><b>${warn}</b><span>建議檢查</span></div><div class="sum green"><b>${Number(report.filtered||0)}</b><span>檔案未發現問題</span></div>`;
  $('#full-report-body').innerHTML=findings.length?findings.map((f,i)=>`<article class="full-finding ${f.severity==='critical'?'critical':'warning'}">
    <div class="full-finding-heading"><span class="risk-label ${f.severity==='critical'?'critical':'warning'}">${f.severity==='critical'?'紅燈':'黃燈'}</span><b>${esc(f.title)}</b></div>
    <div class="finding-meta"><span>${esc(f.file||'')}</span><i class="sep">·</i><span>第 ${esc(f.line||'—')} 行</span><i class="sep">·</i><span>${esc(f.category||'')}</span>${f.confidence!=null?`<i class="sep">·</i><span>信心度 ${(Number(f.confidence)*100).toFixed(1)}%</span>`:''}</div>
    ${f.evidence?`<pre class="evidence">${esc(f.evidence)}</pre>`:''}
    <dl class="finding-detail"><dt>可能影響</dt><dd>${esc(f.impact||'—')}</dd><dt>怎麼修</dt><dd>${esc(f.fix||'—')}</dd>${f.law?`<dt>法規提醒</dt><dd>${esc(f.law)}</dd>`:''}</dl>
    <button class="text-button" data-report-fix="${i}">取得修復提示詞 →</button></article>`).join(''):'<div class="clear-report"><b>✓ 本次檢測沒有發現待處理項目</b><p>仍建議在上線前完成個資法檢核清單，並人工確認登入與權限等重要流程。</p></div>';
  openModal('full-report-modal');
}
function openFixPrompt(item){
  if(!item)return;
  $('#prompt-title').textContent=item.title;$('#prompt-context').textContent=`${item.file}・第 ${item.line} 行・${item.category}`;
  $('#prompt-text').textContent=`請協助我安全地修正以下程式問題。\n\n專案檔案：${item.file}\n位置：第 ${item.line} 行\n問題類型：${item.category}\n可能影響：${item.impact}\n\n修改方向：${item.fix}\n\n請先檢查完整檔案脈絡，保留原有功能，只修改必要內容；完成後說明修改了什麼，並列出我應執行的測試。不要只隱藏或刪除有問題的功能。`;
  $('#copy-feedback').textContent='';openModal('prompt-modal');
}
function renderPlans(){
  const plans=state.data?.plans||[];const current=planFor(state.data?.current_plan);
  $('#current-plan-chip').textContent=current?.name||'免費檢測';$('#plans-current').textContent=current?.name||'免費檢測';
  const usage=state.data?.usage||{};
  const planId=state.data?.current_plan||'free';
  let usageLabel='本方案期間已檢測',usageValue=`${Number(usage.scan_count||0)} 次`,usageLimit='',usageNote='已依檢測紀錄計算。',progress=null;
  if(state.data?.demo_unlimited){
    usageLabel='展示版檢測';usageValue=String(Number(usage.scan_count||0));usageLimit=' 次 · 不限次';usageNote='展示版不限檢測次數。';
  }else if(planId==='free'){
    const used=Number(usage.monthly_scan_count||0);
    usageLabel='本月免費檢測';usageValue=String(used);usageLimit=' / 1 次';
    usageNote=used>=1?'本月免費檢測額度已使用。':'每月提供 1 次免費檢測。';progress=Math.min(100,used*100);
  }else if(planId==='single'){
    usageLabel='本次健檢掃描';
    const expiry=usage.single_check_expires_at?new Date(usage.single_check_expires_at):null;
    usageNote=expiry&&expiry>Date.now()?`單次健檢已記錄；可於 ${timeText(expiry)} 前不限次重新檢測。`:'單次健檢方案包含 7 天內不限次重掃。';
  }else if(planId==='guardian_monthly'||planId==='guardian_yearly'){
    usageLabel='本期已檢測';usageLimit=' / 不限次';usageNote='守護方案提供不限次檢測。';
  }else if(planId==='studio'){
    usageLabel='已使用檢測';usageValue=String(Number(usage.scan_count||0));usageLimit=' / 10 次';
    usageNote=`本方案期間已檢測 ${Number(usage.scan_count||0)} 次。`;progress=Math.min(100,Number(usage.scan_count||0)*10);
  }else if(planId==='education'||planId==='enterprise'){
    usageLabel='本期已檢測';usageNote='此方案依授權合約提供額度；目前顯示已記錄的檢測次數。';
  }else if(planId==='expert'){
    usageLabel='已記錄檢測';usageNote='專家複查依案件計費；此處顯示已保存的程式檢測次數。';
  }
  $('#quota-label').textContent=usageLabel;$('#quota-used').textContent=usageValue;$('#quota-limit').textContent=usageLimit;$('#usage-note').textContent=usageNote;
  $('#quota-track').classList.toggle('hidden',progress===null);if(progress!==null)$('#quota-progress').style.width=`${progress}%`;
  $('#pricing-grid').innerHTML=plans.map(p=>{
    const currentPlan=p.id===state.data.current_plan;
    return `<article class="price-card card ${p.id==='guardian_monthly'?'featured':''}">
      <h3>${esc(p.name)}</h3><div class="price-value"><strong>${Number(p.price)===0?'免費':Number(p.price).toLocaleString('zh-TW')}</strong><small>${esc(p.unit)}</small></div>
      <p class="price-desc">${esc(p.description)}</p><ul class="price-features">${p.features.map(f=>`<li>${esc(f)}</li>`).join('')}</ul>
      <div class="price-audience">適合：${esc(p.audience)}</div>
      <button class="button ${currentPlan?'secondary':'outline'} full" data-plan="${esc(p.id)}">${currentPlan?'目前方案':p.price===0?'選用免費方案':'選擇方案'}</button>
    </article>`;
  }).join('');
  const rows=state.data?.billing||[];
  $('#billing-empty').classList.toggle('hidden',rows.length!==0);
  $('#billing-rows').innerHTML=rows.map(r=>`<tr><td>${esc(timeText(r.created_at))}</td><td><strong>${esc(r.reference)}</strong></td><td>${esc(r.plan_name)} <span class="status-pill">${esc(r.cycle_label)}</span></td><td>${esc(r.payer_name)}</td><td class="amount-cell">${money(r.amount)}</td><td><span class="table-status">${esc(r.status)}</span></td></tr>`).join('');
}
function renderHistory(){
  const scans=state.data?.scans||[];$('#scans-empty').classList.toggle('hidden',scans.length!==0);
  $('#scan-rows').innerHTML=scans.map(s=>`<tr><td><strong>${esc(s.project_name)}</strong></td><td>${esc(timeText(s.created_at))}</td><td>${Number(s.files_scanned||0)} 個</td><td><span class="risk-label critical ${Number(s.critical||0)?'':'zero'}">${Number(s.critical||0)}</span></td><td><span class="risk-label warning ${Number(s.warning||0)?'':'zero'}">${Number(s.warning||0)}</span></td><td><span class="source-pill">${s.source==='simulation'?'模擬掃描':s.source==='netlens'?'NetLens 實際掃描':s.source==='demo'?'範例資料':'本機掃描'}</span></td><td><button class="row-link" data-report="${esc(s.id)}">查看報告</button></td></tr>`).join('');
}
function render(){renderReport();renderPlans();renderHistory();}
async function loadOllamaModels(){
  const select=$('#ollama-model'),status=$('#model-status');
  try{const result=await api('/api/ollama-models');const models=result.models||[];select.replaceChildren();
    if(!models.length){const option=document.createElement('option');option.value='';option.textContent='尚未下載 Ollama 模型';select.append(option);status.textContent='請先使用 ollama pull <模型名稱> 下載模型。';return;}
    models.forEach(name=>{const option=document.createElement('option');option.value=name;option.textContent=name;select.append(option);});
    select.value=models.includes(result.preferred)?result.preferred:models[0];status.textContent=`已偵測到 ${models.length} 個本機模型。`;
  }catch(err){select.replaceChildren();const option=document.createElement('option');option.value=state.data?.ollama_model||'';option.textContent=state.data?.ollama_model||'無法載入本機模型';select.append(option);status.textContent=err.message;}
}
async function refresh(){state.data=await api('/api/state');state.currentReport=(state.data.scans||[])[0]||null;state.lastScan=null;render();await loadOllamaModels();}

$$('.nav-link').forEach(button=>button.addEventListener('click',()=>navigate(button.dataset.view)));
$$('[data-go]').forEach(button=>button.addEventListener('click',()=>navigate(button.dataset.go)));
$$('[data-close]').forEach(button=>button.addEventListener('click',()=>closeModal(button.dataset.close)));
$$('.modal-backdrop').forEach(backdrop=>backdrop.addEventListener('click',e=>{if(e.target===backdrop)closeModal(backdrop.id);}));
document.addEventListener('keydown',e=>{if(e.key==='Escape')$$('.modal-backdrop:not(.hidden)').forEach(m=>closeModal(m.id));});
function showPane(name){
  $$('.segment').forEach(b=>{const on=b.dataset.pane===name;b.classList.toggle('active',on);b.setAttribute('aria-selected',on);});
  $('#pane-upload').classList.toggle('hidden',name!=='upload');$('#pane-generate').classList.toggle('hidden',name!=='generate');
}
$$('.segment').forEach(b=>b.addEventListener('click',()=>showPane(b.dataset.pane)));
function setResultMode(on){$('#scan-modal-body').classList.toggle('has-result',on);}
['dragenter','dragover'].forEach(t=>$('#upload-zone').addEventListener(t,()=>$('#upload-zone').classList.add('dragging')));
['dragleave','drop'].forEach(t=>$('#upload-zone').addEventListener(t,()=>$('#upload-zone').classList.remove('dragging')));
function startNewDetection(){setResultMode(false);showPane('upload');state.generatedFiles=[];state.repairedFiles=[];state.uploadedFiles=[];state.currentFiles=[];state.currentReport=null;state.lastScan=null;$('#project-name').value='我的網站';$('#project-prompt').value='';$('#source-files').value='';$('#uploaded-files').replaceChildren();$('#uploaded-file-list').replaceChildren();$('#uploaded-code').textContent='';$('#generated-file-list').replaceChildren();$('#generated-code').textContent='';$('#repaired-file-list').replaceChildren();$('#repaired-code').textContent='';$('#scan-result-summary').textContent='';$('#uploaded-files').classList.add('hidden');$('#scan-uploaded').classList.add('hidden');$('#uploaded-preview-section').classList.add('hidden');$('#generated-section').classList.add('hidden');$('#scan-complete').classList.add('hidden');$('#repair-section').classList.add('hidden');$('#workflow-error').classList.add('hidden');$('#workflow-progress').classList.add('hidden');$('#generate-project').textContent='由 Ollama 生成程式';$('#scan-uploaded').textContent='開始 NetLens 健檢 →';render();openModal('scan-modal');}
$('#open-scan').addEventListener('click',startNewDetection);
$('#quota-warning-ok').addEventListener('click',()=>{closeModal('quota-warning-modal');closeModal('scan-modal');navigate('plans');});
$('#open-checklist').addEventListener('click',()=>openModal('checklist-modal'));
$('#open-full-report').addEventListener('click',()=>{if(activeReport())openFullReport();else startNewDetection();});
$('#loop-repair').addEventListener('click',()=>{
  if(!state.lastScan||!state.currentFiles.length){toast('請先完成一次程式生成與 NetLens 掃描。');return;}
  const repaired=state.currentFiles===state.repairedFiles && state.repairedFiles.length>0;
  if(repaired){renderFiles(state.repairedFiles,'#repaired-file-list','#repaired-code');$('#repair-section').classList.remove('hidden');}
  else{renderFiles(state.generatedFiles,'#generated-file-list','#generated-code');$('#generated-section').classList.remove('hidden');}
  $('#scan-complete').classList.remove('hidden');$('#workflow-error').classList.add('hidden');setResultMode(true);openModal('scan-modal');repairProject({autoRescan:true});
});
$('#history-scan').addEventListener('click',startNewDetection);
$('#rescan').addEventListener('click',startNewDetection);

function renderFiles(files, listId, codeId){
  const list=$(listId), code=$(codeId); list.replaceChildren();
  files.forEach((file,index)=>{const button=document.createElement('button');button.className='generated-file-button'+(index===0?' active':'');button.textContent=file.name;button.addEventListener('click',()=>{list.querySelectorAll('button').forEach(b=>b.classList.remove('active'));button.classList.add('active');code.textContent=file.content;});list.append(button);});
  code.textContent=files[0]?.content||'';
}
function downloadProject(files){
  if(!files?.length){toast('沒有可下載的程式碼。');return;}
  const encoder=new TextEncoder(),parts=[],central=[];let offset=0;
  const crcTable=downloadProject.crcTable||(downloadProject.crcTable=Array.from({length:256},(_,n)=>{let c=n;for(let k=0;k<8;k++)c=c&1?0xedb88320^(c>>>1):c>>>1;return c>>>0;}));
  const crc32=data=>{let c=0xffffffff;for(const b of data)c=crcTable[(c^b)&255]^(c>>>8);return (c^0xffffffff)>>>0;};
  const write16=(view,at,val)=>view.setUint16(at,val,true),write32=(view,at,val)=>view.setUint32(at,val>>>0,true);
  const safeFiles=files.map(file=>({...file,name:String(file.name||'').replace(/\\/g,'/').split('/').filter(part=>part&&part!=='.'&&part!=='..').join('/')})).filter(file=>file.name);
  for(const file of safeFiles){
    const name=encoder.encode(file.name),data=encoder.encode(file.content||''),crc=crc32(data),local=new Uint8Array(30+name.length),lv=new DataView(local.buffer);
    write32(lv,0,0x04034b50);write16(lv,4,20);write16(lv,6,0x0800);write16(lv,8,0);write16(lv,10,0);write16(lv,12,0x21);write32(lv,14,crc);write32(lv,18,data.length);write32(lv,22,data.length);write16(lv,26,name.length);write16(lv,28,0);local.set(name,30);parts.push(local,data);
    const dir=new Uint8Array(46+name.length),dv=new DataView(dir.buffer);write32(dv,0,0x02014b50);write16(dv,4,20);write16(dv,6,20);write16(dv,8,0x0800);write16(dv,10,0);write16(dv,12,0);write16(dv,14,0x21);write32(dv,16,crc);write32(dv,20,data.length);write32(dv,24,data.length);write16(dv,28,name.length);write16(dv,30,0);write16(dv,32,0);write16(dv,34,0);write16(dv,36,0);write32(dv,38,0);write32(dv,42,offset);dir.set(name,46);central.push(dir);offset+=local.length+data.length;
  }
  const centralSize=central.reduce((sum,item)=>sum+item.length,0),end=new Uint8Array(22),ev=new DataView(end.buffer);write32(ev,0,0x06054b50);write16(ev,4,0);write16(ev,6,0);write16(ev,8,safeFiles.length);write16(ev,10,safeFiles.length);write32(ev,12,centralSize);write32(ev,16,offset);write16(ev,20,0);
  const blob=new Blob([...parts,...central,end],{type:'application/zip'}),url=URL.createObjectURL(blob),link=document.createElement('a');link.href=url;link.download=`${($('#project-name').value||'netlens-project').replace(/[\\/:*?"<>|]/g,'_')}.zip`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
$('#download-uploaded').addEventListener('click',()=>downloadProject(state.uploadedFiles.length?state.uploadedFiles:state.lastCompletedFiles));
$('#download-generated').addEventListener('click',()=>downloadProject(state.generatedFiles.length?state.generatedFiles:state.lastCompletedFiles));
$('#download-repaired').addEventListener('click',()=>downloadProject(state.repairedFiles.length?state.repairedFiles:state.lastCompletedFiles));
function requestSettings(){return {ollama_url:state.data?.ollama_url||'http://localhost:11434/v1',ollama_model:$('#ollama-model').value.trim()};}
function progress(title,note,steps=[],expected=10){
  const box=$('#workflow-progress');box.classList.remove('hidden');$('#workflow-title').textContent=title;$('#workflow-note').textContent=note;
  $('#workflow-steps').innerHTML=steps.map((t,i)=>`<li class="${i===0?'active':''}">${esc(t)}</li>`).join('');
  const started=Date.now();clearInterval(progress.timer);
  const tick=()=>{const sec=(Date.now()-started)/1000,ratio=1-Math.exp(-sec/expected);
    $('#workflow-bar').style.width=`${Math.min(94,8+ratio*90)}%`;$('#workflow-time').textContent=`${Math.floor(sec)} 秒`;
    const idx=Math.min(steps.length-1,Math.floor(ratio*steps.length));$$('#workflow-steps li').forEach((li,i)=>{li.className=i<idx?'done':i===idx?'active':'';});};
  tick();progress.timer=setInterval(tick,300);box.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function stopProgress(){clearInterval(progress.timer);$('#workflow-bar').style.width='100%';$$('#workflow-steps li').forEach(li=>li.className='done');setTimeout(()=>$('#workflow-progress').classList.add('hidden'),350);}
function workflowError(err){const el=$('#workflow-error');el.textContent=err.message;el.classList.remove('hidden');el.scrollIntoView({behavior:'smooth',block:'nearest'});}
function reportSummary(scan){const r=scan||{};return `已掃描 ${r.files_scanned||0} 個檔案，發現 ${r.critical||0} 個需立即處理、${r.warning||0} 個建議檢查的項目。`}
function showScanResult(scan,title='NetLens 掃描完成'){
  state.lastScan=scan;state.currentReport=scan;state.data.scans=[scan,...(state.data.scans||[]).filter(x=>x.id!==scan.id)];render();
  const crit=Number(scan.critical||0),warn=Number(scan.warning||0),clear=crit+warn===0,box=$('#scan-complete');
  box.className=`scan-complete ${clear?'clear':crit?'risk':'warn'}`;$('#scan-result-icon').textContent=clear?'✓':'!';
  $('#scan-result-title').textContent=clear?`${title}：全部通過`:title;$('#scan-result-summary').textContent=clear?`已掃描 ${scan.files_scanned||0} 個檔案，沒有發現待處理的風險，可以取得資安自主檢測紀錄。`:reportSummary(scan);
  $('#scan-result-stats').innerHTML=`<span class="stat red ${crit?'':'zero'}"><b>${crit}</b> 立即處理</span><span class="stat amber ${warn?'':'zero'}"><b>${warn}</b> 建議檢查</span><span class="stat time"><b>${Number(scan.elapsed_sec||0).toFixed(1)}</b> 秒</span>`;
  $('#repair-project').classList.toggle('hidden',clear);$('#repair-section').classList.add('hidden');setResultMode(true);
  $('#view-report').onclick=()=>{closeModal('scan-modal');navigate('home');const card=$('#summary-card');card.classList.remove('flash');void card.offsetWidth;card.classList.add('flash');};
  requestAnimationFrame(()=>box.scrollIntoView({behavior:'smooth',block:'nearest'}));
}
$('#generate-project').addEventListener('click',async()=>{
  const prompt=$('#project-prompt').value.trim(),button=$('#generate-project');$('#workflow-error').classList.add('hidden');
  if(prompt.length<3){workflowError(new Error('請先描述你要建立的程式。'));return;}
  button.disabled=true;button.textContent='Ollama 生成中…';$('#scan-complete').classList.add('hidden');$('#repair-section').classList.add('hidden');
  try{progress('本機 AI 正在撰寫程式','Ollama 依照你的需求產生專案，通常需要 30–90 秒。',['理解需求','撰寫程式','整理檔案'],40);const out=await api('/api/generate',{method:'POST',body:JSON.stringify({...requestSettings(),prompt})});state.generatedFiles=out.files;state.currentFiles=out.files;state.viewingRepair=false;renderFiles(out.files,'#generated-file-list','#generated-code');$('#generated-section').classList.remove('hidden');$('#scan-generated-project').disabled=false;$('#workflow-note').textContent=`已由 ${out.model} 產生 ${out.files.length} 個檔案。`;toast(`程式已生成，共 ${out.files.length} 個檔案。`);}
  catch(err){workflowError(err);}finally{stopProgress();button.disabled=false;button.textContent='重新生成程式';}
});
$('#source-files').addEventListener('change',async event=>{
  const files=[...event.target.files],allowed=new Set(['.py','.js','.jsx','.php','.java']);
  const invalid=files.find(file=>!allowed.has(file.name.slice(file.name.lastIndexOf('.')).toLowerCase())||file.size>2_000_000);
  if(invalid){workflowError(new Error(`${invalid.name} 格式不支援或超過 2 MB。`));event.target.value='';return;}
  try{
    state.uploadedFiles=await Promise.all(files.map(async file=>({name:file.webkitRelativePath||file.name,size:file.size,content:await file.text()})));
    const list=$('#uploaded-files');list.replaceChildren();
    const LANG={py:'Python',js:'JavaScript',jsx:'JavaScript',php:'PHP',java:'Java'};
    state.uploadedFiles.forEach(file=>{const ext=file.name.split('.').pop().toLowerCase(),row=document.createElement('div');row.className='uploaded-file-row';row.innerHTML=`<span class="file-lang">${esc(LANG[ext]||ext)}</span><span class="file-name">${esc(file.name)}</span><span class="file-size">${(file.size/1024).toFixed(1)} KB</span>`;list.append(row);});
    $('#scan-uploaded').textContent=`開始 NetLens 健檢（${state.uploadedFiles.length} 個檔案）→`;
    list.classList.toggle('hidden',!state.uploadedFiles.length);$('#scan-uploaded').classList.toggle('hidden',!state.uploadedFiles.length);$('#uploaded-preview-section').classList.toggle('hidden',!state.uploadedFiles.length);if(state.uploadedFiles.length)renderFiles(state.uploadedFiles,'#uploaded-file-list','#uploaded-code');$('#workflow-error').classList.add('hidden');
  }catch(err){workflowError(err);}
});
$('#scan-uploaded').addEventListener('click',()=>{
  const usage=state.data?.usage||{};
  if(!state.data?.demo_unlimited&&state.data?.current_plan==='free'&&Number(usage.monthly_scan_count||0)>=1){
    openModal('quota-warning-modal');
    return;
  }
  state.currentFiles=state.uploadedFiles;$('#generated-section').classList.add('hidden');scanFiles(state.uploadedFiles,false,$('#scan-uploaded'),'uploaded');
});
async function scanFiles(files, repaired=false, triggerButton=null, sourceKind='generated', idleLabel=null){
  $('#workflow-error').classList.add('hidden');const button=triggerButton||(repaired?$('#repair-project'):$('#scan-generated-project'));button.disabled=true;button.textContent='掃描中…';
  try{progress('NetLens 正在健檢',`在本機逐檔分析 ${files.length} 個檔案，程式碼不會離開這台電腦。`,['Semgrep 規則定位可疑程式','CodeBERT 模型複核（Intel OpenVINO）','整理紅綠燈報告'],files.length*4);const result=await api('/api/scan',{method:'POST',body:JSON.stringify({mode:'netlens',netlens_url:state.data?.netlens_url,use_codebert:true,project_name:$('#project-name').value||'我的專案',files})});state.lastCompletedScan=result.scan;state.lastCompletedFiles=files.map(file=>({...file}));state.lastCompletedKind=sourceKind;state.lastCompletedPrompt=$('#project-prompt').value;if(result.usage)state.data.usage=result.usage;showScanResult(result.scan,repaired?'修復版重新掃描完成':'NetLens 掃描完成');if(repaired)$('#repair-section').classList.remove('hidden');if(sourceKind==='uploaded')$('#uploaded-preview-section').classList.remove('hidden');toast('NetLens 實際掃描完成，漏洞報告已更新。');}
  catch(err){workflowError(err);}finally{stopProgress();button.disabled=false;button.textContent=idleLabel||(repaired?'✦ AI 一鍵修復並重新檢測':'開始 NetLens 健檢 →');}
}
$('#scan-generated-project').addEventListener('click',()=>{state.currentFiles=state.generatedFiles;scanFiles(state.generatedFiles,false,null,'generated');});
$('#rescan-repaired').addEventListener('click',()=>{if(state.repairedFiles.length)scanFiles(state.repairedFiles,true,$('#rescan-repaired'),'repaired','重新掃描修復版');});
async function repairProject({autoRescan=false}={}){
  const button=$('#repair-project');$('#workflow-error').classList.add('hidden');button.disabled=true;button.textContent='AI 修復中…';$('#scan-complete').classList.add('hidden');
  try{progress('本機 AI 正在修復漏洞','Ollama 依照 NetLens 的檢測結果改寫程式並保留原功能，完成後會自動重新檢測。',['讀取檢測結果','改寫有風險的程式','準備重新檢測'],45);const out=await api('/api/repair',{method:'POST',body:JSON.stringify({...requestSettings(),files:state.currentFiles,findings:state.lastScan?.findings||[]})});state.repairedFiles=out.files;state.currentFiles=out.files;state.lastCompletedFiles=out.files.map(file=>({...file}));state.lastCompletedKind='repaired';state.viewingRepair=true;renderFiles(out.files,'#repaired-file-list','#repaired-code');$('#repair-section').classList.remove('hidden');$('#workflow-note').textContent=`已由 ${out.model} 重新產生 ${out.files.length} 個檔案。`;toast('修正版程式已生成。');if(autoRescan)await scanFiles(out.files,true,null,'repaired');}
  catch(err){workflowError(err);$('#scan-complete').classList.remove('hidden');}finally{stopProgress();button.disabled=false;button.textContent='✦ AI 一鍵修復並重新檢測';}
}
$('#repair-project').addEventListener('click',()=>repairProject({autoRescan:true}));
$('#pricing-grid').addEventListener('click',e=>{
  const button=e.target.closest('[data-plan]');if(!button)return;
  const plan=planFor(button.dataset.plan);if(!plan)return;
  if(plan.id===state.data.current_plan){toast('這已經是目前使用方案。');return;}
  state.selectedPlan=plan;$('#billing-title').textContent=plan.price===0?'選用免費方案':'建立方案紀錄';
  $('#billing-description').textContent=`${plan.name}｜${plan.description}`;$('#checkout-amount').textContent=money(plan.price);openModal('billing-modal');
});
$('#confirm-billing').addEventListener('click',async()=>{
  if(!state.selectedPlan)return;const btn=$('#confirm-billing');btn.disabled=true;btn.textContent='建立中…';
  try{const result=await api('/api/billing',{method:'POST',body:JSON.stringify({plan_id:state.selectedPlan.id,payer_name:$('#payer-name').value})});state.data.billing=result.billing;state.data.current_plan=result.current_plan;if(result.usage)state.data.usage=result.usage;closeModal('billing-modal');renderPlans();toast('方案與展示訂單已保存。');}
  catch(err){toast(err.message);}finally{btn.disabled=false;btn.textContent='建立紀錄';}
});

$('#finding-list').addEventListener('click',e=>{const b=e.target.closest('[data-fix]');if(b)openFixPrompt((activeReport()?.findings||[])[Number(b.dataset.fix)]);});
$('#full-report-body').addEventListener('click',e=>{const b=e.target.closest('[data-report-fix]');if(b)openFixPrompt((activeReport()?.findings||[])[Number(b.dataset.reportFix)]);});
$('#copy-prompt').addEventListener('click',async()=>{try{await navigator.clipboard.writeText($('#prompt-text').textContent);$('#copy-feedback').textContent='✓ 已複製，可以貼到 AI 工具。';toast('修復提示詞已複製');}catch{$('#copy-feedback').textContent='請手動選取並複製提示詞。';}});
$('#scan-rows').addEventListener('click',e=>{const button=e.target.closest('[data-report]');if(!button)return;state.currentReport=state.data.scans.find(s=>s.id===button.dataset.report)||null;renderReport();navigate('home');});

$('#open-scan').disabled=false;
refresh().catch(err=>{toast(`載入展示資料失敗：${err.message}`);});
