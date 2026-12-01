<section class="card">
  <h1>櫃台系統登入</h1>
  <?php if ($error): ?><p class="error"><?= $e($error) ?></p><?php endif; ?>
  <form method="post" action="/frontdesk/login">
    <?= \Clinic\Security\Csrf::field() ?>
    <label>帳號 <input name="username" required></label>
    <label>密碼 <input type="password" name="password" required></label>
    <button class="btn">登入</button>
  </form>
</section>
