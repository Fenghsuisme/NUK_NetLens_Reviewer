<?php
declare(strict_types=1);

namespace App;

final class Logger
{
    private array $lines = [];

    public function info(string $msg): void
    {
        $this->lines[] = date('c') . ' ' . $msg;
    }
}
