<?php
// 咖啡廳會員系統：網站設定
define('SHOP_NAME', '巷口咖啡');
define('OPEN_HOURS', '08:00-20:00');

$databaseHost = 'localhost';
$databaseName = 'shop_demo';
$databaseUser = 'cafe_admin';
$databasePassword = 'DEMO_ONLY_NOT_A_REAL_PASSWORD';

$memberLevels = [
    'normal' => ['label' => '一般會員', 'discount' => 1.0],
    'silver' => ['label' => '銀卡會員', 'discount' => 0.95],
    'gold' => ['label' => '金卡會員', 'discount' => 0.9],
];

function getDatabase(): PDO
{
    global $databaseHost, $databaseName, $databaseUser, $databasePassword;
    static $pdo = null;
    if ($pdo === null) {
        $dsn = "mysql:host={$databaseHost};dbname={$databaseName};charset=utf8mb4";
        $pdo = new PDO($dsn, $databaseUser, $databasePassword, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]);
    }
    return $pdo;
}

function memberDiscount(string $level): float
{
    global $memberLevels;
    return $memberLevels[$level]['discount'] ?? 1.0;
}
