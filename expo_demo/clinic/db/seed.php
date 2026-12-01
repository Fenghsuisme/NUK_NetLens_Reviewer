<?php

/**
 * Builds web/storage/clinic.sqlite with FICTIONAL demo data.
 * Every name, ID number, phone and address below is randomly generated.
 *
 *   php db/seed.php
 */

declare(strict_types=1);

$root = dirname(__DIR__);
$dbFile = $root . '/web/storage/clinic.sqlite';
@unlink($dbFile);

$pdo = new PDO('sqlite:' . $dbFile, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
$pdo->exec(file_get_contents(__DIR__ . '/schema.sql'));

mt_srand(20261201);
$family = ['陳', '林', '黃', '張', '李', '王', '吳', '劉', '蔡', '楊', '許', '鄭', '謝', '郭', '洪'];
$given = ['怡君', '志豪', '雅婷', '冠宇', '淑芬', '家豪', '佳穎', '俊傑', '宜蓁', '承恩', '美玲', '柏翰', '詩涵', '宗翰', '欣妤', '建志'];
$roads = ['高雄大學路', '藍昌路', '德民路', '楠梓新路', '右昌街', '加昌路', '後昌路', '軍校路'];
$allergy = [null, null, null, 'Penicillin', 'Aspirin', '海鮮', null, 'NSAIDs'];

$insert = $pdo->prepare(
    'INSERT INTO patients (chart_no, name, national_id, birthday, phone, email, address, allergies)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
);
$letters = 'ABEKLST';
for ($i = 1; $i <= 48; $i++) {
    $sex = mt_rand(1, 2);
    $nid = $letters[mt_rand(0, strlen($letters) - 1)] . $sex . str_pad((string) mt_rand(0, 99999999), 8, '0', STR_PAD_LEFT);
    $birthday = sprintf('%04d-%02d-%02d', mt_rand(1950, 2018), mt_rand(1, 12), mt_rand(1, 28));
    $phone = '09' . str_pad((string) mt_rand(0, 99999999), 8, '0', STR_PAD_LEFT);
    $insert->execute([
        sprintf('C%06d', 100 + $i),
        $family[mt_rand(0, count($family) - 1)] . $given[mt_rand(0, count($given) - 1)],
        $nid, $birthday, $phone,
        sprintf('patient%02d@example.com', $i),
        '高雄市楠梓區' . $roads[mt_rand(0, count($roads) - 1)] . mt_rand(1, 700) . '號',
        $allergy[mt_rand(0, count($allergy) - 1)],
    ]);
}

// Known demo accounts (also fictional): one patient used in the walkthrough.
$pdo->exec("UPDATE patients SET name = '王小明', national_id = 'S123456789', birthday = '1998-04-12', phone = '0912345678' WHERE id = 1");

$staff = $pdo->prepare('INSERT INTO staff (username, password_hash, role) VALUES (?, ?, ?)');
$staff->execute(['nurse01', password_hash('demo-nurse-2026', PASSWORD_DEFAULT), 'nurse']);
$staff->execute(['clerk01', password_hash('demo-clerk-2026', PASSWORD_DEFAULT), 'clerk']);

$doctors = ['林志明', '陳怡君', '王建宏'];
$sessions = ['morning' => '09:00', 'afternoon' => '14:00', 'evening' => '18:30'];
$appt = $pdo->prepare(
    'INSERT INTO appointments (patient_id, doctor, visit_date, session, queue_no, status, slot_time) VALUES (?, ?, ?, ?, ?, ?, ?)'
);
$queue = [];
foreach (range(-3, 3) as $offset) {
    $date = date('Y-m-d', strtotime("{$offset} day"));
    for ($k = 0; $k < 9; $k++) {
        $doctor = $doctors[mt_rand(0, 2)];
        $session = array_keys($sessions)[mt_rand(0, 2)];
        $key = "{$doctor}|{$date}|{$session}";
        $queue[$key] = ($queue[$key] ?? 0) + 1;
        $status = $offset < 0 ? 'done' : ($offset === 0 && $k < 3 ? 'checked_in' : 'booked');
        $appt->execute([mt_rand(1, 48), $doctor, $date, $session, $queue[$key], $status, "{$date} {$sessions[$session]}"]);
    }
}
$appt->execute([1, '林志明', date('Y-m-d', strtotime('+1 day')), 'evening', 99, 'booked', date('Y-m-d', strtotime('+1 day')) . ' 18:30']);

// Lab reports: tiny placeholder PDFs.
$reportStmt = $pdo->prepare('INSERT INTO lab_reports (patient_id, title, file_name) VALUES (?, ?, ?)');
$dir = $root . '/web/storage/reports/C000101';
@mkdir($dir, 0775, true);
file_put_contents($dir . '/2026-11-20-cbc.pdf', "%PDF-1.4\n% 杏安診所 檢驗報告（示範）\n%%EOF\n");
$reportStmt->execute([1, '血液常規檢查 CBC', 'C000101/2026-11-20-cbc.pdf']);

echo "seeded {$dbFile}\n";
