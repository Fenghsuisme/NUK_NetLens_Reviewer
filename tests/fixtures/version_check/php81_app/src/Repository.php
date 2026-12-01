<?php
namespace App;

class Repository
{
    private \mysqli $db;

    public function __construct(\mysqli $db)
    {
        $this->db = $db;
    }


    public function find(int $id, Logger $logger = null): ?array
    {
        $stmt = $this->db->prepare('SELECT * FROM users WHERE id = ?');
        $stmt->bind_param('i', $id);
        $stmt->execute();
        return $stmt->get_result()->fetch_assoc() ?: null;
    }

    public function healthy(): bool
    {

        return mysqli_ping($this->db);
    }

    public static function reportDb(string $dsn): mixed
    {
        $conn = odbc_connect($dsn, 'report', 'report');

        if (!is_resource($conn)) {
            return null;
        }
        return $conn;
    }
}
