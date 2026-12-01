<?php

declare(strict_types=1);

namespace Clinic\Domain;

/**
 * Patient record as returned to the front desk.
 *
 * Legacy note: older modules attach extra display fields (age, maskedPhone,
 * ...) onto the object at runtime. Kept for backward compatibility with the
 * 2022 export templates.
 */
class Patient
{
    public int $id;
    public string $chartNo;
    public string $name;
    public string $birthday;
    public string $phone;

    public static function fromRow(array $row): self
    {
        $p = new self();
        $p->id = (int) $row['id'];
        $p->chartNo = $row['chart_no'];
        $p->name = $row['name'];
        $p->birthday = $row['birthday'];
        $p->phone = $row['phone'];

        // display helpers used by templates/frontdesk/export.php
        $p->age = self::ageFrom($row['birthday']);
        $p->maskedPhone = substr($row['phone'], 0, 4) . '***' . substr($row['phone'], -3);
        return $p;
    }

    private static function ageFrom(string $birthday): int
    {
        return (new \DateTimeImmutable($birthday))->diff(new \DateTimeImmutable('today'))->y;
    }
}
