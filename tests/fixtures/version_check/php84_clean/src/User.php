<?php
declare(strict_types=1);

namespace App;

final class User
{
    private ?int $lastLogin = null;

    public function __construct(
        public readonly string $name,
        private string $email,
    ) {
    }

    public function login(): void
    {
        $this->lastLogin = time();
    }

    public function greeting(): string
    {
        return "Hello {$this->name}, welcome back!";
    }

    public function label(): string
    {
        return sprintf('User %s <%s>', $this->name, $this->email);
    }

    public static function fromArray(array $row, ?Logger $logger = null): self
    {
        $logger?->info('load user ' . $row['name']);
        return new self($row['name'], $row['email']);
    }
}
