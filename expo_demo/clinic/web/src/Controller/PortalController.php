<?php

declare(strict_types=1);

namespace Clinic\Controller;

use Clinic\Http\Request;
use Clinic\Http\Response;
use Clinic\Repository\PatientRepository;
use Clinic\Security\Auth;
use Clinic\Security\Csrf;
use Clinic\Support\Database;
use Clinic\View\View;

final class PortalController
{
    public function __construct(private readonly PatientRepository $patients)
    {
    }

    public function login(Request $request): Response
    {
        if ($request->method === 'POST') {
            Csrf::verify($request);
            if (Auth::attemptPatient($request->input('national_id'), $request->input('birthday')) !== null) {
                return Response::redirect('/portal');
            }
            return Response::html(View::render('portal/login', ['error' => '身分證字號或生日不正確']), 401);
        }
        return Response::html(View::render('portal/login', ['error' => null]));
    }

    public function home(Request $request): Response
    {
        $patient = $this->patients->find(Auth::patientId());
        $stmt = Database::connection()->prepare(
            'SELECT * FROM appointments WHERE patient_id = :pid ORDER BY visit_date DESC LIMIT 10'
        );
        $stmt->execute([':pid' => $patient->id]);
        return Response::html(View::render('portal/home', [
            'patient'      => $patient,
            'appointments' => $stmt->fetchAll(),
            'notice'       => $request->query('booked') !== '' ? '掛號完成' : null,
        ]));
    }

    public function logout(Request $request): Response
    {
        Csrf::verify($request);
        Auth::logout();
        return Response::redirect('/');
    }
}
