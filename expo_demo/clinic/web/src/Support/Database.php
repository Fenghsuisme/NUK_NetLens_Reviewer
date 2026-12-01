<?php

declare(strict_types=1);

namespace Clinic\Support;

use PDO;

final class Database
{
    private static ?PDO $pdo = null;

    public static function connection(): PDO
    {
        if (self::$pdo === null) {
            $path = Env::get('DB_PATH', 'storage/clinic.sqlite');
            if ($path[0] !== '/' && !preg_match('/^[A-Za-z]:[\\\\\/]/', $path)) {
                $path = APP_ROOT . '/' . $path;
            }
            self::$pdo = new PDO('sqlite:' . $path, null, null, [
                PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_EMULATE_PREPARES   => false,
            ]);
            self::$pdo->exec('PRAGMA foreign_keys = ON');
        }
        return self::$pdo;
    }
}
