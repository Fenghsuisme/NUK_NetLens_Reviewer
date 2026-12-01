<?php

declare(strict_types=1);

namespace Clinic\Security;

use Clinic\Http\HttpException;
use Clinic\Http\Request;

final class Csrf
{
    private const KEY = '_csrf';

    public static function token(): string
    {
        if (empty($_SESSION[self::KEY])) {
            $_SESSION[self::KEY] = bin2hex(random_bytes(32));
        }
        return $_SESSION[self::KEY];
    }

    public static function field(): string
    {
        return '<input type="hidden" name="_csrf" value="' . htmlspecialchars(self::token(), ENT_QUOTES) . '">';
    }

    public static function verify(Request $request): void
    {
        $sent = $request->input(self::KEY) ?: ($_SERVER['HTTP_X_CSRF_TOKEN'] ?? '');
        if (!is_string($sent) || !hash_equals(self::token(), $sent)) {
            throw new HttpException(419, '表單已過期，請重新整理後再送出');
        }
    }
}
