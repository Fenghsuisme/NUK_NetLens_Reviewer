<?php

declare(strict_types=1);

namespace Clinic\View;

final class View
{
    public static function render(string $template, array $data = []): string
    {
        $file = APP_ROOT . '/templates/' . $template . '.php';
        if (!preg_match('#^[a-z/]+$#', $template) || !is_file($file)) {
            throw new \InvalidArgumentException("Unknown template {$template}");
        }
        $e = static fn (mixed $v): string => htmlspecialchars((string) $v, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
        extract($data, EXTR_SKIP);
        ob_start();
        require APP_ROOT . '/templates/layout_top.php';
        require $file;
        require APP_ROOT . '/templates/layout_bottom.php';
        return (string) ob_get_clean();
    }
}
