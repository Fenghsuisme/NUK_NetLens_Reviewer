<?php
$username = $_GET['username'] ?? '';
$query = "SELECT * FROM bookings WHERE username = '$username'";
$result = $pdo->query($query);
