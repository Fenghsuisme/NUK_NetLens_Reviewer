<?php

declare(strict_types=1);

namespace Clinic\Controller;

use Clinic\Http\HttpException;
use Clinic\Http\Request;
use Clinic\Http\Response;
use Clinic\Repository\AppointmentRepository;
use Clinic\Security\Auth;
use Clinic\Security\Csrf;
use Clinic\View\View;

final class AppointmentController
{
    private const DOCTORS = ['林志明' => '家醫科', '陳怡君' => '小兒科', '王建宏' => '耳鼻喉科'];
    private const SESSIONS = ['morning', 'afternoon', 'evening'];

    public function __construct(private readonly AppointmentRepository $appointments)
    {
    }

    public function bookingForm(Request $request): Response
    {
        return Response::html(View::render('booking', [
            'doctors'  => self::DOCTORS,
            'loggedIn' => !empty($_SESSION['patient_id']),
        ]));
    }

    public function book(Request $request): Response
    {
        Csrf::verify($request);
        $patientId = Auth::patientId();

        $doctor = $request->input('doctor');
        $date = $request->input('date');
        $session = $request->input('session');
        if (!array_key_exists($doctor, self::DOCTORS) || !in_array($session, self::SESSIONS, true)) {
            throw new HttpException(422, '請選擇醫師與時段');
        }
        $visit = \DateTimeImmutable::createFromFormat('!Y-m-d', $date);
        if ($visit === false || $visit < new \DateTimeImmutable('today')) {
            throw new HttpException(422, '日期格式錯誤或已過期');
        }

        $id = $this->appointments->create($patientId, $doctor, $visit->format('Y-m-d'), $session);
        return Response::redirect('/portal?booked=' . $id);
    }

    /** GET /api/appointments/lookup?phone=0912345678&birthday=1990-01-01 */
    public function lookup(Request $request): Response
    {
        $phone = $request->query('phone');
        $birthday = $request->query('birthday');
        if ($phone === '' || $birthday === '') {
            throw new HttpException(422, 'phone and birthday are required');
        }

        $rows = $this->appointments->lookupByPhone($phone, $birthday);
        return Response::json([
            'count'        => count($rows),
            'appointments' => $rows,
        ]);
    }

    public function cancel(Request $request): Response
    {
        Csrf::verify($request);
        $ok = $this->appointments->cancel((int) $request->input('id'), Auth::patientId());
        return $ok ? Response::redirect('/portal?cancelled=1') : throw new HttpException(409, '此掛號無法取消');
    }
}
