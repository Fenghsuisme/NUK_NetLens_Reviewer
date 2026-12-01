<?php

declare(strict_types=1);

namespace Clinic\Repository;

use PDO;

final class AppointmentRepository
{
    /** Columns the front desk list may be sorted by. */
    private const SORTABLE = ['slot_time', 'doctor', 'status', 'queue_no'];

    public function __construct(private readonly PDO $db)
    {
    }

    public function create(int $patientId, string $doctor, string $date, string $session): int
    {
        $this->db->beginTransaction();
        try {
            $stmt = $this->db->prepare(
                'SELECT COALESCE(MAX(queue_no), 0) + 1 FROM appointments
                  WHERE doctor = :doctor AND visit_date = :date AND session = :session'
            );
            $stmt->execute([':doctor' => $doctor, ':date' => $date, ':session' => $session]);
            $queueNo = (int) $stmt->fetchColumn();

            $insert = $this->db->prepare(
                'INSERT INTO appointments (patient_id, doctor, visit_date, session, queue_no, status, slot_time)
                 VALUES (:pid, :doctor, :date, :session, :q, \'booked\', :slot)'
            );
            $insert->execute([
                ':pid' => $patientId, ':doctor' => $doctor, ':date' => $date,
                ':session' => $session, ':q' => $queueNo, ':slot' => $date . ' ' . self::sessionStart($session),
            ]);
            $id = (int) $this->db->lastInsertId();
            $this->db->commit();
            return $id;
        } catch (\Throwable $e) {
            $this->db->rollBack();
            throw $e;
        }
    }

    /**
     * Public "查詢我的掛號" lookup (website + LINE bot). Patients are not
     * logged in here, so they identify themselves with phone + birthday.
     */
    public function lookupByPhone(string $phone, string $birthday): array
    {
        $stmt = $this->db->prepare(
            "SELECT a.id, a.visit_date, a.session, a.doctor, a.queue_no, a.status,
                    p.name, p.phone, p.birthday, p.national_id, p.address
               FROM appointments a
               JOIN patients p ON p.id = a.patient_id
              WHERE p.phone = :phone AND p.birthday = :birthday
              ORDER BY a.visit_date DESC"
        );
        $stmt->execute([':phone' => $phone, ':birthday' => $birthday]);
        return $stmt->fetchAll();
    }

    /**
     * Today's list for the front desk. $sort / $direction come from the
     * table header links and are checked against a whitelist before use.
     */
    public function listForDate(string $date, string $sort = 'slot_time', string $direction = 'asc'): array
    {
        $column = in_array($sort, self::SORTABLE, true) ? $sort : 'slot_time';
        $dir = strtolower($direction) === 'desc' ? 'DESC' : 'ASC';

        $stmt = $this->db->prepare(
            "SELECT a.*, p.name, p.chart_no
               FROM appointments a JOIN patients p ON p.id = a.patient_id
              WHERE a.visit_date = :date
              ORDER BY a.{$column} {$dir}, a.queue_no ASC"
        );
        $stmt->execute([':date' => $date]);
        return $stmt->fetchAll();
    }

    public function countByStatus(string $date): array
    {
        $stmt = $this->db->prepare('SELECT status, COUNT(*) AS n FROM appointments WHERE visit_date = :date GROUP BY status');
        $stmt->execute([':date' => $date]);
        return array_column($stmt->fetchAll(), 'n', 'status');
    }

    public function cancel(int $appointmentId, int $patientId): bool
    {
        $stmt = $this->db->prepare(
            "UPDATE appointments SET status = 'cancelled'
              WHERE id = :id AND patient_id = :pid AND status = 'booked'"
        );
        $stmt->execute([':id' => $appointmentId, ':pid' => $patientId]);
        return $stmt->rowCount() === 1;
    }

    private static function sessionStart(string $session): string
    {
        return ['morning' => '09:00', 'afternoon' => '14:00', 'evening' => '18:30'][$session] ?? '09:00';
    }
}
