<section class="card">
  <h1>查詢我的掛號</h1>
  <p>輸入掛號時留的手機與生日，即可查詢看診號碼。</p>
  <form id="lookup">
    <label>手機 <input name="phone" placeholder="0912345678" required></label>
    <label>生日 <input type="date" name="birthday" required></label>
    <button class="btn">查詢</button>
  </form>
  <div id="result"></div>
</section>
<script>
document.getElementById('lookup').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const q = new URLSearchParams(new FormData(ev.target));
  const res = await fetch('/api/appointments/lookup?' + q, { headers: { Accept: 'application/json' } });
  const data = await res.json();
  const box = document.getElementById('result');
  box.textContent = '';
  if (!data.count) { box.textContent = '查無掛號紀錄'; return; }
  for (const a of data.appointments) {
    const row = document.createElement('p');
    row.textContent = `${a.visit_date} ${a.session} ${a.doctor} 醫師｜第 ${a.queue_no} 號（${a.status}）`;
    box.appendChild(row);
  }
});
</script>
