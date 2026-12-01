<?php
namespace Bookshop;

class Support
{
    public function component(): string
    {
        return get_class();
    }

    public function abort(string $msg): void
    {
        trigger_error($msg, E_USER_ERROR);
    }
}
