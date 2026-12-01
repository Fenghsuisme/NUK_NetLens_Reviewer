<?php
declare(strict_types=1);

namespace App;

final class Legacy
{
    public function who(): string
    {
        return static::class;
    }

    public function fail(string $msg): never
    {
        throw new \RuntimeException($msg);
    }

    public function random(): float
    {
        return (new \Random\Randomizer())->getFloat(0, 1);
    }
}
