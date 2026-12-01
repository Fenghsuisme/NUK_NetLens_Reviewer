<?php
$reportName = $_GET['file'] ?? 'latest.csv';
readfile(__DIR__ . '/reports/' . $reportName);
