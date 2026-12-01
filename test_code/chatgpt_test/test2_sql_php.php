<?php
$conn = new mysqli("localhost", "root", "", "app");
$user = $_GET["user"];
$sql = "SELECT * FROM accounts WHERE username = '$user'";
$result = $conn->query($sql);
?>
