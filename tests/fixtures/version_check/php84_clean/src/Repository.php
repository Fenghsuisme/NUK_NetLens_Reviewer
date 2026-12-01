<?php
declare(strict_types=1);

namespace App;

final class Repository
{
    public function __construct(private \PDO $db)
    {
    }

    public function find(int $id, Logger|null $logger = null): ?array
    {
        $stmt = $this->db->prepare('SELECT * FROM users WHERE id = :id');
        $stmt->execute(['id' => $id]);
        $row = $stmt->fetch(\PDO::FETCH_ASSOC);
        $logger?->info("find {$id}");
        return $row === false ? null : $row;
    }

    public function healthy(): bool
    {
        return $this->db->query('SELECT 1') !== false;
    }
}
