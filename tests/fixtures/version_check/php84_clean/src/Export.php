<?php
declare(strict_types=1);

namespace App;

final class Export
{
    public function toLatin1(string $s): string
    {
        return mb_convert_encoding($s, 'ISO-8859-1', 'UTF-8');
    }

    public function writeCsv(string $path, array $rows): void
    {
        $fh = fopen($path, 'w');
        foreach ($rows as $row) {
            fputcsv($fh, $row, ',', '"', '');
        }
        fclose($fh);
    }

    public function parseLine(string $line): array
    {
        return str_getcsv($line, ',', '"', '');
    }
}
