/* NetLens 新增功能：深色主題切換、內建範例一鍵試用、一鍵健檢並修復（即時掃描舞台）、修復前後對照。
   沿用 app.js 的 state / api / render / openModal 等全域函式，不改動原有流程。 */
(() => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const node = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };

  /* ───────── 主題切換 ───────── */
  const root = document.documentElement;
  function applyTheme(theme) {
    root.dataset.theme = theme;
    try { localStorage.setItem('netlens-theme', theme); } catch {}
    const btn = $('#theme-toggle');
    if (btn) { btn.textContent = theme === 'dark' ? '☀' : '☾'; btn.title = theme === 'dark' ? '切換為淺色' : '切換為深色'; }
    $('meta[name=theme-color]')?.setAttribute('content', theme === 'dark' ? '#060a13' : '#f4f6f9');
  }
  $('#theme-toggle')?.addEventListener('click', () => applyTheme(root.dataset.theme === 'dark' ? 'light' : 'dark'));
  applyTheme(root.dataset.theme || 'dark');

  /* ───────── 內建範例一鍵試用 ───────── */
  const SAMPLES = [
    { id: 'py-shop', name: '小芳的手作商店', lang: 'PYTHON', note: '結帳查詢、資料庫設定' },
    { id: 'js-member', name: '社團會員網站', lang: 'JAVASCRIPT', note: '會員頁面、前端 API' },
    { id: 'php-store', name: '咖啡廳會員系統', lang: 'PHP', note: '購物車、付款設定' },
    { id: 'java-store', name: '工作室檔案服務', lang: 'JAVA', note: '設定檔、檔案讀取' },
  ];
  let catalog = null;
  const grid = $('#sample-grid');
  if (grid) {
    grid.innerHTML = SAMPLES.map(s => `<button class="sample-pick" data-sample="${s.id}"><span class="lang">${s.lang}</span><b>${esc(s.name)}</b><small>${esc(s.note)}</small></button>`).join('');
    grid.addEventListener('click', async e => {
      const btn = e.target.closest('[data-sample]'); if (!btn) return;
      try {
        catalog = catalog || await (await fetch('samples/catalog.json')).json();
        const project = catalog.find(p => p.id === btn.dataset.sample); if (!project) throw new Error('找不到範例');
        const files = await Promise.all(project.files.map(async f => {
          const content = (await (await fetch(`samples/${f.path}`)).text()).replace(/\r\n/g, '\n');
          return { name: f.path.split('/').slice(1).join('/'), size: new Blob([content]).size, content };
        }));
        $$('.sample-pick').forEach(b => b.classList.toggle('active', b === btn));
        $('#project-name').value = SAMPLES.find(s => s.id === btn.dataset.sample).name;
        setUploaded(files);
        toast(`已載入範例「${$('#project-name').value}」，共 ${files.length} 個檔案`);
      } catch (err) { workflowError(err); }
    });
  }
  // 與 app.js 上傳處理相同的呈現方式
  function setUploaded(files) {
    state.uploadedFiles = files;
    const LANG = { py: 'Python', js: 'JavaScript', jsx: 'JavaScript', php: 'PHP', java: 'Java' };
    const list = $('#uploaded-files'); list.replaceChildren();
    files.forEach(file => {
      const ext = file.name.split('.').pop().toLowerCase(), row = document.createElement('div');
      row.className = 'uploaded-file-row';
      row.innerHTML = `<span class="file-lang">${esc(LANG[ext] || ext)}</span><span class="file-name">${esc(file.name)}</span><span class="file-size">${(file.size / 1024).toFixed(1)} KB</span>`;
      list.append(row);
    });
    list.classList.remove('hidden'); $('#scan-uploaded').classList.remove('hidden');
    $('#scan-uploaded').textContent = `只做健檢（${files.length} 個檔案）`;
    $('#uploaded-preview-section').classList.remove('hidden'); renderFiles(files, '#uploaded-file-list', '#uploaded-code');
    $('#workflow-error').classList.add('hidden');
  }
  $('#source-files')?.addEventListener('change', () => {
    $$('.sample-pick').forEach(b => b.classList.remove('active'));
    setTimeout(() => { if (state.uploadedFiles.length) $('#scan-uploaded').textContent = `只做健檢（${state.uploadedFiles.length} 個檔案）`; }, 50);
  });

  /* ───────── 行差異（修復前後對照） ───────── */
  function lineDiff(a, b) {
    const n = a.length, m = b.length, rows = [];
    if (n * m > 4_000_000) return a.map((l, i) => ({ type: 'mod', l, r: b[i] ?? '', ln: i + 1, rn: i < m ? i + 1 : null }));
    const w = m + 1, dp = new Uint32Array((n + 1) * w);
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--)
      dp[i * w + j] = a[i] === b[j] ? dp[(i + 1) * w + j + 1] + 1 : Math.max(dp[(i + 1) * w + j], dp[i * w + j + 1]);
    let i = 0, j = 0; const ops = [];
    while (i < n || j < m) {
      if (i < n && j < m && a[i] === b[j]) { ops.push({ t: 'same', l: a[i], r: b[j], ln: ++i, rn: ++j }); }
      else if (j < m && (i >= n || dp[i * w + j + 1] >= dp[(i + 1) * w + j])) { ops.push({ t: 'add', r: b[j], rn: ++j }); }
      else { ops.push({ t: 'del', l: a[i], ln: ++i }); }
    }
    // 連續的刪除＋新增配成同一列，方便左右對照
    for (let k = 0; k < ops.length;) {
      if (ops[k].t === 'same') { rows.push(ops[k]); k++; continue; }
      const dels = [], adds = [];
      while (k < ops.length && ops[k].t !== 'same') { (ops[k].t === 'del' ? dels : adds).push(ops[k]); k++; }
      for (let x = 0; x < Math.max(dels.length, adds.length); x++)
        rows.push({ t: 'chg', l: dels[x]?.l, ln: dels[x]?.ln, r: adds[x]?.r, rn: adds[x]?.rn });
    }
    return rows;
  }
  function diffHTML(before, after, findings) {
    const vuln = {};
    (findings || []).forEach(f => { (vuln[f.file] = vuln[f.file] || new Set()).add(Number(f.line)); });
    return `<div class="diff">${after.map(file => {
      const old = before.find(f => f.name === file.name) || { content: '' };
      const rows = lineDiff(old.content.replace(/\r\n/g, '\n').split('\n'), file.content.replace(/\r\n/g, '\n').split('\n'));
      const added = rows.filter(r => r.t === 'chg' && r.r !== undefined).length, removed = rows.filter(r => r.t === 'chg' && r.l !== undefined).length;
      const cell = (n, t, cls) => `<div class="dc ${cls}"><span class="n">${n ?? ''}</span><span class="t">${t === undefined ? '' : esc(t)}</span></div>`;
      return `<section class="diff-file"><div class="diff-file-name"><span>${esc(file.name)}</span><span class="delta">+${added}<i>−${removed}</i></span></div>
        <div class="diff-head"><span>修復前（NetLens 標出的漏洞）</span><span>AI 修復後</span></div>
        <div class="diff-cols">${rows.map(r => {
          const isVuln = r.ln && vuln[file.name]?.has(r.ln);
          if (r.t === 'same') return cell(r.ln, r.l, isVuln ? 'vuln' : '') + cell(r.rn, r.r, '');
          return cell(r.ln, r.l, r.l === undefined ? 'empty' : isVuln ? 'rm vuln' : 'rm') + cell(r.rn, r.r, r.r === undefined ? 'empty' : 'ad');
        }).join('')}</div></section>`;
    }).join('')}</div>`;
  }
  let lastDiff = null;
  function openDiff() {
    if (!lastDiff) { toast('完成一次「一鍵健檢並修復」後即可查看對照。'); return; }
    $('#diff-body').innerHTML = diffHTML(lastDiff.before, lastDiff.after, lastDiff.findings);
    openModal('diff-modal');
  }
  $('#open-diff')?.addEventListener('click', openDiff);

  /* ───────── 即時掃描舞台 ───────── */
  const PHASES = [['semgrep', '規則定位', 'Semgrep 自訂規則'], ['codebert', '模型複核', 'CodeBERT · OpenVINO'], ['fusion', '融合判定', '紅黃綠燈分級'], ['repair', 'AI 修復', '本機 Ollama'], ['verify', '重新驗證', 'NetLens 再掃描']];
  const stage = node(`<div class="stage hidden" id="stage" role="dialog" aria-modal="true" aria-labelledby="stage-title">
    <div class="stage-inner">
      <header class="stage-head"><div><div class="stage-eyebrow"><i class="live-dot"></i> NETLENS LIVE SCAN · 本機執行</div><h2 id="stage-title">一鍵健檢並修復</h2></div>
        <div class="stage-meta"><span id="stage-project"></span><span class="stage-clock" id="stage-clock">00:00</span><button class="stage-close" id="stage-close" aria-label="關閉">×</button></div></header>
      <ol class="pipeline" id="stage-pipeline">${PHASES.map(([k, t, s], i) => `<li data-phase="${k}"><span class="node"><span>${i + 1}</span></span><b>${t}</b><small>${s}</small></li>`).join('')}</ol>
      <div class="stage-body">
        <section class="code-panel"><div class="code-tabs" id="stage-tabs"></div><div class="code-view" id="stage-code"><div class="scanline"></div><div id="stage-lines"></div><div class="stage-result hidden" id="stage-result"></div></div></section>
        <aside class="side-panel">
          <div class="counters"><div class="counter red"><b id="c-red">0</b><span>立即處理</span></div><div class="counter amber"><b id="c-amber">0</b><span>建議檢查</span></div><div class="counter gray"><b id="c-filtered">0</b><span>誤報已過濾</span></div></div>
          <div class="terminal" id="stage-log" aria-live="polite"></div>
        </aside>
      </div>
      <footer class="stage-foot"><div class="stage-status" id="stage-status"></div><div class="stage-actions" id="stage-actions"></div></footer>
    </div></div>`);
  document.body.append(stage);

  const S = { running: false, started: 0, clock: null, view: { files: [], marks: {}, active: 0 }, sweepTimer: null };
  const fmt = ms => { const s = Math.floor(ms / 1000); return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`; };
  function log(html, cls = '') {
    const t = ((Date.now() - S.started) / 1000).toFixed(1).padStart(5, ' ');
    const line = node(`<div class="l ${cls}"><span class="ts">[${t}s]</span>${html}</div>`);
    const box = $('#stage-log'); box.append(line); box.scrollTop = box.scrollHeight; return line;
  }
  function status(html, busy = true) { $('#stage-status').innerHTML = (busy ? '<i class="spin"></i>' : '') + html; }
  function actions(list) {
    const box = $('#stage-actions'); box.replaceChildren();
    list.forEach(([label, cls, fn]) => { const b = document.createElement('button'); b.className = `button ${cls}`; b.innerHTML = label; b.addEventListener('click', fn); box.append(b); });
  }
  function phase(key, st) { const li = $(`#stage-pipeline [data-phase=${key}]`); li.classList.remove('active', 'done', 'skip', 'fail'); if (st) li.classList.add(st); }
  function counters(red, amber, filtered, bump) {
    [['c-red', red], ['c-amber', amber], ['c-filtered', filtered]].forEach(([id, v]) => {
      const el = $(`#${id}`); if (!bump) el.parentElement.classList.remove('bump'); if (el.textContent !== String(v)) { el.textContent = v; if (bump) { const c = el.parentElement; c.classList.remove('bump'); void c.offsetWidth; c.classList.add('bump'); } }
    });
  }

  function showCode(files, marks = {}, active = 0) {
    S.view = { files, marks, active };
    $('#stage-tabs').innerHTML = files.map((f, i) => {
      const m = Object.values(marks[f.name] || {}), bad = m.filter(x => x.cls !== 'hit-filtered').length;
      const done = marks[f.name] !== undefined;
      return `<button class="code-tab ${i === active ? 'active' : ''}" data-i="${i}">${esc(f.name)}${done ? `<span class="tab-count ${bad ? '' : 'ok'}">${bad || '✓'}</span>` : ''}</button>`;
    }).join('');
    const f = files[active], fm = marks[f.name] || {};
    $('#stage-lines').innerHTML = `<div class="code-lines">${f.content.replace(/\r\n/g, '\n').split('\n').map((t, i) => {
      const mk = fm[i + 1];
      return `<div class="code-line ${mk ? mk.cls : ''}" data-ln="${i + 1}"><span class="ln">${i + 1}</span><span class="tx">${esc(t) || ' '}</span><span class="tag">${mk ? esc(mk.tag) : ''}</span></div>`;
    }).join('')}</div>`;
    $('#stage-code').style.setProperty('--sweep-h', `${Math.max(240, $('#stage-code').clientHeight)}px`);
  }
  $('#stage-tabs').addEventListener('click', e => { const b = e.target.closest('[data-i]'); if (b && !S.diffMode) { showCode(S.view.files, S.view.marks, Number(b.dataset.i)); $('#stage-lines .hit-red, #stage-lines .hit-amber')?.scrollIntoView({ block: 'center', behavior: 'smooth' }); } });
  function sweep(on, files) {
    $('#stage-code').classList.toggle('sweeping', on); clearInterval(S.sweepTimer);
    if (on && files.length > 1) { let i = 0; S.sweepTimer = setInterval(() => { i = (i + 1) % files.length; showCode(files, S.view.marks, i); }, 1800); }
  }
  function mark(fileIdx, line, cls, tag) {
    const f = S.view.files[fileIdx]; (S.view.marks[f.name] = S.view.marks[f.name] || {})[line] = { cls, tag };
    showCode(S.view.files, S.view.marks, fileIdx);
    $(`#stage-lines [data-ln="${line}"]`)?.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }

  function openStage(project) {
    S.started = Date.now(); S.diffMode = false;
    $('#stage-project').textContent = project; $('#stage-log').replaceChildren(); $('#stage-result').classList.add('hidden');
    stage.classList.remove('hidden', 'done'); document.body.style.overflow = 'hidden';
    PHASES.forEach(([k]) => phase(k, null)); counters(0, 0, 0);
    clearInterval(S.clock); S.clock = setInterval(() => { $('#stage-clock').textContent = fmt(Date.now() - S.started); }, 250);
    $('#stage-close').disabled = true; actions([]);
  }
  function closeStage() { if (S.running) return; stage.classList.add('hidden'); clearInterval(S.clock); sweep(false, []); if (!$('.modal-backdrop:not(.hidden)')) document.body.style.overflow = ''; }
  $('#stage-close').addEventListener('click', closeStage);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !stage.classList.contains('hidden') && !$('.modal-backdrop:not(.hidden)')) closeStage(); }, true);

  function commit(scan, files, kind) {
    state.lastCompletedScan = scan; state.lastCompletedFiles = files.map(f => ({ ...f })); state.lastCompletedKind = kind;
    state.lastScan = scan; state.currentReport = scan; state.currentFiles = files;
    if (kind === 'repaired') state.repairedFiles = files;
    state.data.scans = [scan, ...(state.data.scans || []).filter(x => x.id !== scan.id)];
    render();
  }
  function goReport() {
    S.running = false; closeStage(); navigate('home');
    const card = $('#summary-card'); card.classList.remove('flash'); void card.offsetWidth; card.classList.add('flash');
  }

  // 依照後端回傳的真實判定紀錄，逐條播放到終端機與程式碼上
  async function playTrace(scan, files) {
    const trace = scan.trace || files.map(f => ({ file: f.name, hits: (scan.findings || []).filter(x => x.file === f.name).map(x => ({ line: x.line, category: x.title, verdict: x.severity === 'critical' ? 'confirmed' : 'disputed', confidence: x.confidence, rule: '' })) }));
    let red = 0, amber = 0, filtered = 0;
    for (const t of trace) {
      const idx = Math.max(0, files.findIndex(f => f.name === t.file));
      showCode(files, S.view.marks, idx);
      log(`<span class="hl">${esc(t.file)}</span> <span class="dim">· ${t.hits.length ? `Semgrep 命中 ${t.hits.length} 處` : '沒有可疑程式'}</span>`);
      if (!t.hits.length) { (S.view.marks[t.file] = S.view.marks[t.file] || {}); showCode(files, S.view.marks, idx); await sleep(500); continue; }
      for (const h of t.hits) {
        mark(idx, h.line, 'probe', '分析中');
        log(`  <span class="cmd">semgrep</span> 第 ${h.line} 行 → ${esc(h.category || '可疑寫法')}${h.rule && h.rule !== 'rule-only' ? ` <span class="dim">(${esc(h.rule)})</span>` : ''}`);
        await sleep(650);
        const conf = h.confidence != null ? `${(h.confidence * 100).toFixed(1)}%` : '';
        if (h.verdict === 'confirmed' && !['csrf', 'idor', 'broken_access_control', 'data_exfiltration', 'ssrf'].includes(h.category)) {
          const lowTrust = (scan.findings || []).some(f => f.file === t.file && f.line === h.line && f.severity !== 'critical');
          if (lowTrust) { amber++; mark(idx, h.line, 'hit-amber', '黃燈'); log(`  <span class="cmd">codebert</span> ${esc(h.model || '')} ${conf} → <span class="warn">建議人工複查</span>`); }
          else { red++; mark(idx, h.line, 'hit-red', '紅燈'); log(`  <span class="cmd">codebert</span> ${esc(h.model || h.category)} <span class="hl">${conf}</span> → <span class="bad">✖ 確認漏洞</span>`); }
        } else if (h.verdict === 'disputed') {
          amber++; mark(idx, h.line, 'hit-amber', '黃燈'); log(`  <span class="cmd">codebert</span> 判為「${esc(h.model || '')}」${conf} → <span class="warn">兩引擎不一致，黃燈</span>`);
        } else if (h.verdict === 'engine_only') {
          amber++; mark(idx, h.line, 'hit-amber', '黃燈'); log(`  <span class="dim">規則類別不送模型 → </span><span class="warn">黃燈</span>`);
        } else {
          filtered++; mark(idx, h.line, 'hit-filtered', '誤報已過濾');
          log(`  <span class="cmd">codebert</span> ${h.verdict === 'filtered' ? `判定為正常程式 ${conf}` : esc(h.reason || '低信心')} → <span class="ok">⚪ 誤報已過濾</span>`);
        }
        counters(red, amber, filtered, true); await sleep(500);
      }
    }
    // 以伺服器最終結果為準（含去重）
    counters(Number(scan.critical || 0), Number(scan.warning || 0), filtered, false);
  }

  async function runScan(files, project, verify) {
    const keyA = verify ? 'verify' : 'semgrep';
    phase(keyA, 'active'); S.view.marks = {}; showCode(files, {}, 0); sweep(true, files);
    status(verify ? 'NetLens 正在重新驗證修復版…' : 'NetLens 正在掃描程式碼…');
    log(`<span class="cmd">$ netlens scan --local</span> ${files.map(f => esc(f.name)).join(' ')}`, 'cursor');
    if (!verify) log(`<span class="dim">  rules: 自訂 + 補強規則 · model: CodeBERT INT8 (Intel OpenVINO, CPU)</span>`);
    const t1 = setTimeout(() => { if (!verify) { phase('semgrep', 'done'); phase('codebert', 'active'); } log(`<span class="dim">  Semgrep 定位完成，將可疑函式交給 CodeBERT 判斷…</span>`); }, Math.min(4000, files.length * 1800));
    let result;
    try { result = await api('/api/scan', { method: 'POST', body: JSON.stringify({ mode: 'netlens', use_codebert: true, project_name: project, files }) }); }
    finally { clearTimeout(t1); sweep(false, files); $$('#stage-log .cursor').forEach(x => x.classList.remove('cursor')); }
    if (result.usage) state.data.usage = result.usage;
    if (!verify) { phase('semgrep', 'done'); phase('codebert', 'active'); }
    await playTrace(result.scan, files);
    const s = result.scan;
    if (verify) phase('verify', s.critical + s.warning ? 'fail' : 'done');
    else { phase('codebert', 'done'); phase('fusion', 'active'); await sleep(400); phase('fusion', 'done'); }
    log(`<span class="hl">→ 結果：</span><span class="bad">${s.critical} 紅燈</span> · <span class="warn">${s.warning} 黃燈</span> · <span class="dim">耗時 ${Number(s.elapsed_sec || 0).toFixed(1)} 秒</span>`);
    return s;
  }

  async function countdown(sec) {
    return new Promise(resolve => {
      let left = sec, done = false;
      const finish = v => { if (done) return; done = true; clearInterval(timer); resolve(v); };
      const tick = () => status(`發現 <b style="color:#ff5d6c">${S.scan1.critical + S.scan1.warning}</b> 個風險，AI 修復將在 <span class="countdown">${left}</span> 秒後開始`, false);
      tick(); const timer = setInterval(() => { left--; if (left <= 0) finish(true); else tick(); }, 1000);
      actions([['先停在這裡', 'outline', () => finish(false)], ['⚡ 立即修復', 'glow', () => finish(true)]]);
    });
  }

  async function repairAndVerify(project) {
    S.running = true; $('#stage-close').disabled = true; actions([]);
    const before = S.original, findings = S.scan1.findings || [];
    try {
      phase('repair', 'active'); status(`本機 AI 正在修復 ${findings.length} 個漏洞…`);
      const model = $('#ollama-model').value || state.data?.ollama_model || 'ollama';
      log(`<span class="cmd">$ ollama run ${esc(model)}</span> <span class="dim">--fix ${findings.length} findings --keep-behavior</span>`);
      findings.forEach(f => log(`  <span class="dim">·</span> ${esc(f.file)}:${f.line} <span class="bad">${esc(f.title)}</span>`));
      const wait = log('<span class="dim">  模型改寫中 0 秒</span>', 'cursor');
      const t0 = Date.now(), waitTimer = setInterval(() => { wait.innerHTML = `<span class="ts">[${((Date.now() - S.started) / 1000).toFixed(1).padStart(5, ' ')}s]</span><span class="dim">  模型改寫中 ${Math.floor((Date.now() - t0) / 1000)} 秒</span>`; }, 500);
      let out;
      try { out = await api('/api/repair', { method: 'POST', body: JSON.stringify({ ...requestSettings(), files: before, findings }) }); }
      finally { clearInterval(waitTimer); wait.classList.remove('cursor'); }
      const after = out.files.map(f => ({ name: f.name, content: f.content, size: new Blob([f.content]).size }));
      lastDiff = { before, after, findings }; $('#open-diff')?.classList.remove('hidden');
      if (out.repair_passes > 1) log(`<span class="warn">  自我檢查：第一次修復有遺漏，已自動補修</span>`);
      if (out.stripped_secret_defaults) log(`<span class="dim">  已移除 ${out.stripped_secret_defaults} 個寫死在預設值裡的密碼</span>`);
      phase('repair', 'done'); log(`<span class="ok">✓ 修正版完成</span> <span class="dim">（${Math.round((Date.now() - t0) / 1000)} 秒，${after.length} 個檔案）</span>`);
      // 顯示修復前後對照幾秒
      S.diffMode = true; $('#stage-tabs').innerHTML = '<button class="code-tab active">修復前後對照</button>';
      $('#stage-lines').innerHTML = diffHTML(before, after, findings); $('#stage-code').scrollTop = 0;
      status('修復前後對照：紅色是原本的漏洞，綠色是 AI 改寫的程式', false); await sleep(5000); S.diffMode = false;
      // 重新驗證
      const s2 = await runScan(after, project, true);
      commit(s2, after, 'repaired');
      if (s2.critical + s2.warning === 0) finishClear(s2);
      else {
        status(`仍有 ${s2.critical + s2.warning} 個風險需要處理`, false); S.scan1 = s2; S.original = after;
        actions([['查看修復對照', 'outline', openDiff], ['查看檢測報告', 'outline', goReport], ['⚡ 再修一次', 'glow', () => repairAndVerify(project)]]);
      }
    } catch (err) {
      phase('repair', 'fail'); log(`<span class="bad">✖ ${esc(err.message)}</span>`); status('AI 修復沒有完成', false);
      actions([['查看檢測報告', 'outline', goReport], ['重試修復', 'glow', () => repairAndVerify(project)]]);
    } finally { S.running = false; $('#stage-close').disabled = false; }
  }

  function finishClear(scan) {
    stage.classList.add('done'); const first = S.firstScan || scan;
    const res = $('#stage-result'); res.classList.remove('hidden');
    res.innerHTML = `<i class="ring"></i><div class="card-x"><div class="big-check">✓</div><h3>全部通過 · 可以安心上線</h3><p>NetLens 驗證修復版沒有待處理的風險</p>
      <div class="delta-row"><span>紅燈 <b>${first.critical}</b> → <em>0</em></span><span>黃燈 <b>${first.warning}</b> → <em>0</em></span><span>總耗時 <em>${fmt(Date.now() - S.started)}</em></span></div></div>`;
    status('<span style="color:#2fd396">✓ 已取得資安自主檢測紀錄</span>', false);
    log('<span class="ok">✓ 全部通過，已取得資安自主檢測紀錄</span>');
    clearInterval(S.clock);
    actions([['查看修復對照', 'outline', openDiff], ['查看檢測報告 →', 'glow', goReport]]);
  }

  async function oneClick() {
    const files = state.uploadedFiles; if (!files?.length || S.running) return;
    const usage = state.data?.usage || {};
    if (!state.data?.demo_unlimited && state.data?.current_plan === 'free' && Number(usage.monthly_scan_count || 0) >= 1) { openModal('quota-warning-modal'); return; }
    const project = $('#project-name').value || '我的專案';
    closeModal('scan-modal'); openStage(project); S.running = true;
    S.original = files.map(f => ({ name: f.name, content: f.content, size: f.size }));
    try {
      log('<span class="dim">NetLens 2.0 · 程式碼只在這台電腦上分析，不會上傳</span>');
      const s1 = await runScan(S.original, project, false);
      S.scan1 = s1; S.firstScan = s1; commit(s1, S.original, 'uploaded');
      if (s1.critical + s1.warning === 0) { phase('repair', 'skip'); phase('verify', 'skip'); finishClear(s1); return; }
      S.running = false; $('#stage-close').disabled = false;
      if (await countdown(6)) await repairAndVerify(project);
      else { status(`發現 ${s1.critical + s1.warning} 個風險，準備好就可以讓 AI 修復`, false); actions([['查看檢測報告', 'outline', goReport], ['⚡ AI 修復', 'glow', () => repairAndVerify(project)]]); }
    } catch (err) {
      log(`<span class="bad">✖ ${esc(err.message)}</span>`); status('掃描沒有完成', false);
      actions([['關閉', 'outline', () => { S.running = false; closeStage(); }]]);
    } finally { if (!$('#stage-actions').children.length) actions([['查看檢測報告 →', 'glow', goReport]]); S.running = S.running && false; $('#stage-close').disabled = false; }
  }
  $('#oneclick-scan')?.addEventListener('click', oneClick);

  /* ───────── 清空展示資料 ───────── */
  $('#reset-demo')?.addEventListener('click', () => { if (!S.running) openModal('reset-modal'); });
  $('#reset-confirm')?.addEventListener('click', async () => {
    const btn = $('#reset-confirm'); btn.disabled = true; btn.textContent = '清空中…';
    try {
      await api('/api/reset', { method: 'POST', body: '{}' });
      try { sessionStorage.setItem('netlens-toast', '已清空所有檢測紀錄'); } catch {}
      location.reload();   // 連同畫面上的上傳檔案、修復對照一起清掉
    } catch (err) { btn.disabled = false; btn.textContent = '確定清空'; closeModal('reset-modal'); toast(`清空失敗：${err.message}`); }
  });
  try { const msg = sessionStorage.getItem('netlens-toast'); if (msg) { sessionStorage.removeItem('netlens-toast'); setTimeout(() => toast(msg), 300); } } catch {}
})();
