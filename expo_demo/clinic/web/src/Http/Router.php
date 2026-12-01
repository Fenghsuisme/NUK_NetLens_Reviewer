<?php

declare(strict_types=1);

namespace Clinic\Http;

final class Router
{
    /** @var array<string, array<string, callable>> */
    private array $routes = [];

    public function get(string $path, callable $handler): void
    {
        $this->routes['GET'][$path] = $handler;
    }

    public function post(string $path, callable $handler): void
    {
        $this->routes['POST'][$path] = $handler;
    }

    public function dispatch(Request $request): Response
    {
        $handler = $this->routes[$request->method][$request->path] ?? null;
        if ($handler === null) {
            return $request->wantsJson()
                ? Response::json(['error' => 'not_found'], 404)
                : Response::html('<h1>404</h1>', 404);
        }
        try {
            return $handler($request);
        } catch (HttpException $e) {
            return $request->wantsJson()
                ? Response::json(['error' => $e->getMessage()], $e->status)
                : Response::html('<h1>' . htmlspecialchars($e->getMessage()) . '</h1>', $e->status);
        }
    }
}
