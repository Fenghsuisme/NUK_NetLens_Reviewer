<section class="card">
  <h1>線上掛號</h1>
  <?php if (!$loggedIn): ?>
    <p>請先 <a href="/portal/login">登入病患專區</a> 再掛號。</p>
  <?php else: ?>
  <form method="post" action="/booking">
    <?= \Clinic\Security\Csrf::field() ?>
    <label>醫師
      <select name="doctor">
        <?php foreach ($doctors as $name => $dept): ?>
          <option value="<?= $e($name) ?>"><?= $e($name) ?>（<?= $e($dept) ?>）</option>
        <?php endforeach; ?>
      </select>
    </label>
    <label>日期 <input type="date" name="date" required></label>
    <label>時段
      <select name="session">
        <option value="morning">早診 09:00</option>
        <option value="afternoon">午診 14:00</option>
        <option value="evening">晚診 18:30</option>
      </select>
    </label>
    <button class="btn">送出掛號</button>
  </form>
  <?php endif; ?>
</section>
