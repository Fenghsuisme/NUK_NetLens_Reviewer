<?php
namespace App;

class Http
{
    public function fetch(string $url): string
    {
        $ch = curl_init($url);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        $body = (string) curl_exec($ch);
        curl_close($ch);
        return $body;
    }

    public function isId($v): bool
    {
        return is_integer($v);
    }

    public static function connect(string $dsn, string $user, string $pass): \PDO
    {
        return new \PDO($dsn, $user, $pass, [
            \PDO::ATTR_ERRMODE => \PDO::ERRMODE_EXCEPTION,
            \PDO::MYSQL_ATTR_INIT_COMMAND => 'SET NAMES utf8mb4',
        ]);
    }

    public function cacheKey(object $o): string
    {
        return spl_object_hash($o);
    }

    public function load(string $path): array
    {
        try {
            return json_decode(file_get_contents($path), true);
        } finally {
            return [];
        }
    }
}
