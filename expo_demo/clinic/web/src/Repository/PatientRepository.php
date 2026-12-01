<?php

declare(strict_types=1);

namespace Clinic\Repository;

use Clinic\Domain\Patient;
use PDO;

final class PatientRepository
{
    public function __construct(private readonly PDO $db)
    {
    }

    public function find(int $id): ?Patient
    {
        $stmt = $this->db->prepare('SELECT * FROM patients WHERE id = :id');
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();
        return $row ? Patient::fromRow($row) : null;
    }

    /**
     * Front desk search by name / chart number / phone suffix.
     *
     * @return Patient[]
     */
    public function search(string $keyword, int $limit = 20): array
    {
        $stmt = $this->db->prepare(
            'SELECT * FROM patients
              WHERE name LIKE :kw OR chart_no = :exact OR phone LIKE :suffix
              ORDER BY chart_no LIMIT :limit'
        );
        $stmt->bindValue(':kw', '%' . $keyword . '%');
        $stmt->bindValue(':exact', $keyword);
        $stmt->bindValue(':suffix', '%' . $keyword);
        $stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
        $stmt->execute();
        return array_map([Patient::class, 'fromRow'], $stmt->fetchAll());
    }
}
