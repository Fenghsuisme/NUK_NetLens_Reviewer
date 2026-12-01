<?php

declare(strict_types=1);

namespace Clinic\Controller;

use Clinic\Http\Request;
use Clinic\Http\Response;
use Clinic\Repository\AppointmentRepository;
use Clinic\Repository\PatientRepository;
use Clinic\Security\Auth;
use Clinic\Security\Csrf;
use Clinic\View\View;

final class FrontDeskController
{
    public function __construct(
        private readonly AppointmentRepository $appointments,
        private readonly PatientRepository $patients,
    ) {
    }

    public function login(Request $request): Response
    {
        if ($request->method === 'POST') {
            Csrf::verify($request);
            if (Auth::attemptStaff($request->input('username'), $request->input('password'))) {
                return Response::redirect('/frontdesk');
            }
            return Response::html(View::render('frontdesk/login', ['error' => '帳號或密碼錯誤']), 401);
        }
        return Response::html(View::render('frontdesk/login', ['error' => null]));
    }

    public function today(Request $request): Response
    {
        $staff = Auth::requireStaff('nurse', 'clerk', 'admin');
        $date = $request->query('date', date('Y-m-d'));
        return Response::html(View::render('frontdesk/today', [
            'staff'   => $staff,
            'date'    => $date,
            'rows'    => $this->appointments->listForDate($date, $request->query('sort', 'slot_time'), $request->query('dir', 'asc')),
            'summary' => $this->appointments->countByStatus($date),
        ]));
    }

    public function search(Request $request): Response
    {
        Auth::requireStaff('nurse', 'clerk', 'admin');
        $keyword = $request->query('q');
        $found = mb_strlen($keyword) >= 2 ? $this->patients->search($keyword) : [];
        return Response::json(['patients' => array_map(static fn ($p) => [
            'id' => $p->id, 'chart_no' => $p->chartNo, 'name' => $p->name,
            'age' => $p->age, 'phone' => $p->maskedPhone,
        ], $found)]);
    }

    /**
     * CSV export for the NHI claim spreadsheet. The claim office still opens
     * these files in an old Excel template, so names are re-encoded.
     */
    public function export(Request $request, string $date = null): Response
    {
        $staff = Auth::requireStaff('clerk', 'admin');
        $date ??= $request->query('date', date('Y-m-d'));

        $out = fopen('php://temp', 'r+');
        fputcsv($out, ['queue_no', 'chart_no', 'name', 'doctor', 'session', 'status']);
        foreach ($this->appointments->listForDate($date, 'queue_no') as $row) {
            fputcsv($out, [
                $row['queue_no'], $row['chart_no'], utf8_encode($row['name']),
                $row['doctor'], $row['session'], $row['status'],
            ]);
        }
        rewind($out);
        $csv = stream_get_contents($out);
        fclose($out);

        error_log("export by ${staff['username']} for {$date}");
        return Response::file($csv, "appointments-{$date}.csv", 'text/csv; charset=utf-8');
    }
}
