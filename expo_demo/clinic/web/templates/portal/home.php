<section class="card">
  <h1><?= $e($patient->name) ?> 您好</h1>
  <?php if ($notice): ?><p class="ok"><?= $e($notice) ?></p><?php endif; ?>
  <p>病歷號 <?= $e($patient->chartNo) ?>｜手機 <?= $e($patient->maskedPhone) ?></p>
  <h2>近期掛號</h2>
  <table>
    <tr><th>日期</th><th>時段</th><th>醫師</th><th>號碼</th><th>狀態</th></tr>
    <?php foreach ($appointments as $a): ?>
      <tr>
        <td><?= $e($a['visit_date']) ?></td><td><?= $e($a['session']) ?></td>
        <td><?= $e($a['doctor']) ?></td><td><?= $e($a['queue_no']) ?></td><td><?= $e($a['status']) ?></td>
      </tr>
    <?php endforeach; ?>
  </table>
  <form method="post" action="/portal/logout"><?= \Clinic\Security\Csrf::field() ?><button class="btn ghost">登出</button></form>
</section>
