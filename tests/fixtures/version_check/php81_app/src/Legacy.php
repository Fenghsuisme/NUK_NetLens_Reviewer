<?php
namespace App;

class Legacy
{
    public function who(): string
    {

        return get_class();
    }

    public function fail(string $msg): void
    {

        trigger_error($msg, E_USER_ERROR);
    }
}
