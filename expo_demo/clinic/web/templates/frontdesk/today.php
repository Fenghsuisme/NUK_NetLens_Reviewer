<section class="card wide">
  <h1><?= $e($date) ?> 看診名單</h1>
  <p>值班：<?= $e($staff['username']) ?>｜已報到 <?= $e($summary['checked_in'] ?? 0) ?>｜候診 <?= $e($summary['booked'] ?? 0) ?>
    ｜<a href="/frontdesk/export?date=<?= $e($date) ?>">匯出 CSV</a></p>
  <table>
    <tr>
      <th><a href="?date=<?= $e($date) ?>&sort=queue_no">號碼</a></th>
      <th>病歷號</th><th>姓名</th>
      <th><a href="?date=<?= $e($date) ?>&sort=doctor">醫師</a></th>
      <th><a href="?date=<?= $e($date) ?>&sort=slot_time">時段</a></th>
      <th><a href="?date=<?= $e($date) ?>&sort=status">狀態</a></th>
    </tr>
    <?php foreach ($rows as $r): ?>
      <tr>
        <td><?= $e($r['queue_no']) ?></td><td><?= $e($r['chart_no']) ?></td><td><?= $e($r['name']) ?></td>
        <td><?= $e($r['doctor']) ?></td><td><?= $e($r['session']) ?></td><td><?= $e($r['status']) ?></td>
      </tr>
    <?php endforeach; ?>
  </table>
</section>
