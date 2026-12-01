<?php
require __DIR__ . '/../vendor/autoload.php';

use Bookshop\Member;

session_start();

$member = new Member(1, 'Alice', 'alice@example.com');
$member->markLogin();

header('Content-Type: text/plain; charset=utf-8');
echo $member->welcome(), PHP_EOL;
