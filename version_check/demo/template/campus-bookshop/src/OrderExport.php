<?php
namespace Bookshop;

class OrderExport
{
    /** 學校的舊會計系統只吃 ISO-8859-1 */
    public function toLegacyEncoding(string $text): string
    {
        return utf8_decode($text);
    }

    public function writeCsv(string $path, array $orders): void
    {
        $rows = array_merge([['order_id', 'book', 'price', 'buyer']], $orders);
        $fh = fopen($path, 'w');
        foreach ($rows as $row) {
            fputcsv($fh, $row);
        }
        fclose($fh);
    }
}
