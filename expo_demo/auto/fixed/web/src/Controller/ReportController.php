<?php

declare(strict_types=1);

namespace Clinic\Controller;

use Clinic\Http\HttpException;
use Clinic\Http\Request;
use Clinic\Http\Response;
use Clinic\Security\Auth;
use Clinic\Support\Database;

/**
 * Lab report downloads for logged-in patients. PDFs are rendered by the
 * notify service into storage/reports/<chart_no>/.
 */
final class ReportController
{
    private string $reportDir;

    public function __construct()
    {
        $this->reportDir = APP_ROOT . '/storage/reports/';
    }

    public function index(Request $request): Response
    {
        $patientId = Auth::patientId();
        $stmt = Database::connection()->prepare(
            'SELECT r.id, r.title, r.file_name, r.created_at, p.chart_no
               FROM lab_reports r JOIN patients p ON p.id = r.patient_id
              WHERE r.patient_id = :pid ORDER BY r.created_at DESC'
        );
        $stmt->execute([':pid' => $patientId]);
        return Response::json(['reports' => $stmt->fetchAll()]);
    }

    /** GET /reports/download?file=C000123/2026-11-20-cbc.pdf */
    public function download(Request $request): Response
    {
        Auth::patientId();
        $file = $_GET['file'] ?? '';
        if ($file === '') {
            throw new HttpException(422, '缺少檔案名稱');
        }

        // 防止路徑遊走：解析真實路徑，必須落在報告資料夾內
        $base = realpath($this->reportDir);
        $real = realpath($this->reportDir . $file);
        if ($base === false || $real === false || !str_starts_with($real, $base . DIRECTORY_SEPARATOR)) {
            throw new HttpException(404, '找不到報告');
        }
        if (!is_file($real)) {
            throw new HttpException(404, '找不到報告');
        }
        return Response::file(file_get_contents($real), basename($real), 'application/pdf');
    }
}
