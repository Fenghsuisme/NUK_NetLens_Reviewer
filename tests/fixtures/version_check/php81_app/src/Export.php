<?php
namespace App;

class Export
{
    public function toLatin1(string $s): string
    {

        return utf8_decode($s);
    }

    public function writeCsv(string $path, array $rows): void
    {
        $fh = fopen($path, 'w');
        foreach ($rows as $row) {

            fputcsv($fh, $row);
        }
        fclose($fh);
    }
}
