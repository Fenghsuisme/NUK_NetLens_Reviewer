<?php
namespace Bookshop;

class AccountingLink
{
    /** 學校會計系統只提供 ODBC 連線；連不上時回傳 null */
    public static function open(string $dsn)
    {
        $conn = odbc_connect($dsn, 'bookshop', (string) getenv('ACCOUNTING_PASS'));
        if (!is_resource($conn)) {
            return null;
        }
        return $conn;
    }
}
