<?php
namespace Bookshop;

class Member
{
    public $id;
    public $name;
    public $email;

    public function __construct(int $id, string $name, string $email)
    {
        $this->id = $id;
        $this->name = $name;
        $this->email = $email;
    }

    public function markLogin(): void
    {
        $this->lastLoginAt = time();
    }

    public function welcome(): string
    {
        $name = $this->name;
        return "Hi ${name}，歡迎回到二手書市集！";
    }

    public function displayName(): string
    {
        return "{$this->name} <{$this->email}>";
    }
}
