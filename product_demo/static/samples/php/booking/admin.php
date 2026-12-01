<?php
function listBookings($db) {
    return $db->query('SELECT name, phone FROM bookings')->fetchAll();
}
