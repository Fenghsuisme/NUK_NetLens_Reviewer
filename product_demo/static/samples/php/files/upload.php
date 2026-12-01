<?php
$uploadDir = __DIR__ . '/uploads/';
$target = $uploadDir . basename($_FILES['file']['name']);
move_uploaded_file($_FILES['file']['tmp_name'], $target);
