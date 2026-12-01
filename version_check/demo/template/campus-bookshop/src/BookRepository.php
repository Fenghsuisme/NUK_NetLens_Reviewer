<?php
namespace Bookshop;

class BookRepository
{
    private \mysqli $db;

    public function __construct(\mysqli $db)
    {
        $this->db = $db;
    }

    public function search(string $keyword, Logger $logger = null): array
    {
        $stmt = $this->db->prepare('SELECT id, title, price FROM books WHERE title LIKE ?');
        $like = '%' . $keyword . '%';
        $stmt->bind_param('s', $like);
        $stmt->execute();
        if ($logger !== null) {
            $logger->info('search: ' . $keyword);
        }
        return $stmt->get_result()->fetch_all(MYSQLI_ASSOC);
    }

    public function isAlive(): bool
    {
        return mysqli_ping($this->db);
    }
}
