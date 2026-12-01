<?php
namespace App;

class User
{
    public $name;
    public $email;

    public function __construct(string $name, string $email)
    {
        $this->name = $name;
        $this->email = $email;
    }

    public function login(): void
    {

        $this->lastLogin = time();
    }

    public function greeting(): string
    {
        $name = $this->name;

        return "Hello ${name}, welcome back!";
    }

    public function label(): string
    {
        return "User {$this->name} <{$this->email}>";
    }
}
