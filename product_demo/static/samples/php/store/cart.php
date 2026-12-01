<?php
// 咖啡廳會員系統：購物車頁面（由 AI 協助產生）
require_once __DIR__ . '/config.php';
session_start();

$menu = [
    'latte' => ['name' => '拿鐵', 'price' => 120],
    'americano' => ['name' => '美式咖啡', 'price' => 90],
    'cheesecake' => ['name' => '重乳酪蛋糕', 'price' => 150],
];

if (!isset($_SESSION['cart'])) {
    $_SESSION['cart'] = [];
}

function addItem(array &$cart, array $menu, string $code, int $qty): void
{
    if (!isset($menu[$code]) || $qty < 1 || $qty > 10) {
        return;
    }
    $cart[$code] = ($cart[$code] ?? 0) + $qty;
}

function cartTotal(array $cart, array $menu): int
{
    $total = 0;
    foreach ($cart as $code => $qty) {
        $total += $menu[$code]['price'] * $qty;
    }
    return $total;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    addItem($_SESSION['cart'], $menu, $_POST['code'] ?? '', (int)($_POST['qty'] ?? 1));
}

$item = $_GET['item'] ?? '';
$total = cartTotal($_SESSION['cart'], $menu);
?>
<!doctype html>
<html lang="zh-Hant">
<head><meta charset="utf-8"><title><?= htmlspecialchars(SHOP_NAME, ENT_QUOTES, 'UTF-8') ?> 購物車</title></head>
<body>
<?php echo "<h1>Cart item: $item</h1>"; ?>
<ul>
<?php foreach ($_SESSION['cart'] as $code => $qty): ?>
    <li><?= htmlspecialchars($menu[$code]['name'], ENT_QUOTES, 'UTF-8') ?> × <?= (int)$qty ?></li>
<?php endforeach; ?>
</ul>
<p>合計：NT$ <?= number_format($total) ?></p>
</body>
</html>
