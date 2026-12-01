<?php
function label($x) {
    switch ($x) {
        // ruleid: compat-php85-case-semicolon
        case 1;
            return 'one';
        default:
            return 'other';
    }
}
