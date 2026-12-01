<?php
namespace Bookshop;

class PaymentNotify
{
    public function queryGateway(string $url): string
    {
        $ch = curl_init($url);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_TIMEOUT, 10);
        $body = (string) curl_exec($ch);
        curl_close($ch);
        return $body;
    }

    public function isValidOrderId($v): bool
    {
        return is_integer($v) && $v > 0;
    }

    public static function db(string $dsn, string $user, string $pass): \PDO
    {
        return new \PDO($dsn, $user, $pass, [
            \PDO::ATTR_ERRMODE => \PDO::ERRMODE_EXCEPTION,
            \PDO::MYSQL_ATTR_INIT_COMMAND => 'SET NAMES utf8mb4',
        ]);
    }

    public function dedupeKey(object $event): string
    {
        return spl_object_hash($event);
    }

    public function loadGatewayConfig(string $path): array
    {
        try {
            return json_decode(file_get_contents($path), true);
        } finally {
            return [];
        }
    }
}
