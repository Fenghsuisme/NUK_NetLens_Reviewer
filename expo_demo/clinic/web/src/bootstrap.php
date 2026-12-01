<?php

declare(strict_types=1);

use Clinic\Support\Env;

define('APP_ROOT', dirname(__DIR__));

// Composer autoload when vendor/ exists; otherwise a PSR-4 fallback so the
// app also runs from a plain checkout (`php -S` during development).
$composer = APP_ROOT . '/vendor/autoload.php';
if (is_file($composer)) {
    require $composer;
} else {
    spl_autoload_register(static function (string $class): void {
        $prefix = 'Clinic\\';
        if (strncmp($class, $prefix, strlen($prefix)) !== 0) {
            return;
        }
        $relative = str_replace('\\', '/', substr($class, strlen($prefix)));
        $file = __DIR__ . '/' . $relative . '.php';
        if (is_file($file)) {
            require $file;
        }
    });
}

Env::load(APP_ROOT . '/.env');

date_default_timezone_set('Asia/Taipei');

if (session_status() === PHP_SESSION_NONE && PHP_SAPI !== 'cli') {
    session_name(Env::get('SESSION_NAME', 'xingan_sid'));
    session_start([
        'cookie_httponly' => true,
        'cookie_samesite' => 'Lax',
        'cookie_secure'   => !empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off',
        'use_strict_mode' => true,
    ]);
}
