<?php
namespace App;

class Logger
{
    private array $lines = [];

    public function info(string $msg): void
    {
        $this->lines[] = date('c') . ' ' . $msg;
    }
}
