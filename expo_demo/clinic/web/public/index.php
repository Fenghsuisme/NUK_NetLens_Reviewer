<?php

declare(strict_types=1);

// `php -S` serves real files (assets) directly.
if (PHP_SAPI === 'cli-server' && is_file(__DIR__ . parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH))) {
    return false;
}

require dirname(__DIR__) . '/src/bootstrap.php';

use Clinic\Controller\AppointmentController;
use Clinic\Controller\FrontDeskController;
use Clinic\Controller\PortalController;
use Clinic\Controller\ReportController;
use Clinic\Http\Request;
use Clinic\Http\Response;
use Clinic\Http\Router;
use Clinic\Repository\AppointmentRepository;
use Clinic\Repository\PatientRepository;
use Clinic\Support\Database;
use Clinic\View\View;

$db = Database::connection();
$appointments = new AppointmentRepository($db);
$patients = new PatientRepository($db);

$booking = new AppointmentController($appointments);
$portal = new PortalController($patients);
$frontdesk = new FrontDeskController($appointments, $patients);
$reports = new ReportController();

$router = new Router();
$router->get('/', static fn () => Response::html(View::render('home')));
$router->get('/health', static fn () => Response::json(['status' => 'ok', 'php' => PHP_VERSION]));

$router->get('/booking', [$booking, 'bookingForm']);
$router->post('/booking', [$booking, 'book']);
$router->get('/lookup', static fn () => Response::html(View::render('lookup')));
$router->get('/api/appointments/lookup', [$booking, 'lookup']);
$router->post('/portal/cancel', [$booking, 'cancel']);

$router->get('/portal/login', [$portal, 'login']);
$router->post('/portal/login', [$portal, 'login']);
$router->get('/portal', [$portal, 'home']);
$router->post('/portal/logout', [$portal, 'logout']);
$router->get('/api/reports', [$reports, 'index']);
$router->get('/reports/download', [$reports, 'download']);

$router->get('/frontdesk/login', [$frontdesk, 'login']);
$router->post('/frontdesk/login', [$frontdesk, 'login']);
$router->get('/frontdesk', [$frontdesk, 'today']);
$router->get('/api/frontdesk/patients', [$frontdesk, 'search']);
$router->get('/frontdesk/export', [$frontdesk, 'export']);

$router->dispatch(Request::fromGlobals())->send();
