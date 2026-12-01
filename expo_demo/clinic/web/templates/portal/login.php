<section class="card">
  <h1>病患專區登入</h1>
  <?php if ($error): ?><p class="error"><?= $e($error) ?></p><?php endif; ?>
  <form method="post" action="/portal/login">
    <?= \Clinic\Security\Csrf::field() ?>
    <label>身分證字號 <input name="national_id" autocomplete="off" required></label>
    <label>生日 <input type="date" name="birthday" required></label>
    <button class="btn">登入</button>
  </form>
</section>
