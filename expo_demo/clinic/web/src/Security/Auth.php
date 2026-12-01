<?php

declare(strict_types=1);

namespace Clinic\Security;

use Clinic\Http\HttpException;
use Clinic\Support\Database;

/**
 * Session based auth for two kinds of users: patients (portal) and staff
 * (front desk). Staff accounts carry a role used for route guards.
 */
final class Auth
{
    public static function attemptStaff(string $username, string $password): bool
    {
        $stmt = Database::connection()->prepare(
            'SELECT id, username, password_hash, role FROM staff WHERE username = :u AND active = 1'
        );
        $stmt->execute([':u' => $username]);
        $staff = $stmt->fetch();
        if (!$staff || !password_verify($password, $staff['password_hash'])) {
            return false;
        }
        session_regenerate_id(true);
        $_SESSION['staff'] = ['id' => (int) $staff['id'], 'username' => $staff['username'], 'role' => $staff['role']];
        return true;
    }

    public static function attemptPatient(string $nationalId, string $birthday): ?int
    {
        $stmt = Database::connection()->prepare(
            'SELECT id FROM patients WHERE national_id = :nid AND birthday = :bd'
        );
        $stmt->execute([':nid' => strtoupper($nationalId), ':bd' => $birthday]);
        $id = $stmt->fetchColumn();
        if ($id === false) {
            return null;
        }
        session_regenerate_id(true);
        $_SESSION['patient_id'] = (int) $id;
        return (int) $id;
    }

    public static function patientId(): int
    {
        if (empty($_SESSION['patient_id'])) {
            throw new HttpException(401, '請先登入病患專區');
        }
        return (int) $_SESSION['patient_id'];
    }

    public static function requireStaff(string ...$roles): array
    {
        $staff = $_SESSION['staff'] ?? null;
        if ($staff === null) {
            throw new HttpException(401, '請先登入櫃台系統');
        }
        if ($roles !== [] && !in_array($staff['role'], $roles, true)) {
            throw new HttpException(403, '權限不足');
        }
        return $staff;
    }

    public static function logout(): void
    {
        $_SESSION = [];
        session_regenerate_id(true);
    }
}
