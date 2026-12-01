<?php
namespace Bookshop;

class Logger
{
    private array $lines = [];

    public function info(string $msg): void
    {
        $this->lines[] = date('c') . ' ' . $msg;
    }

    public function all(): array
    {
        return $this->lines;
    }
}
