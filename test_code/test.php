<?php

class CryptographyTestSuite
{
    /**
     * Insecure Case 1: Direct md5 usage on user input
     */
    public function directMd5Insecure()
    {
        $password = $_POST['password'];
        // ruleid: php-weak-hash-cwe328
        $hash = md5($password);
        return $hash;
    }

    /**
     * Insecure Case 2: Direct sha1 usage on user input
     */
    public function directSha1Insecure()
    {
        $password = $_POST['password'];
        // ruleid: php-weak-hash-cwe328
        $hash = sha1($password);
        return $hash;
    }

    /**
     * Insecure Case 3: Using hash() with weak algorithms
     */
    public function hashInsecure()
    {
        $secret = $_GET['token'];
        // ruleid: php-weak-hash-cwe328
        $hash = hash("md5", $secret);
        return $hash;
    }

    /**
     * Insecure Case 4: Using hash_hmac() with weak algorithms
     */
    public function hmacInsecure($key)
    {
        $secret = $_GET['token'];
        // ruleid: php-weak-hash-cwe328
        $hash = hash_hmac("sha1", $secret, $key);
        return $hash;
    }

    /**
     * Secure Case 1: Using modern secure password hashing (Should NOT match)
     */
    public function passwordHashSecure()
    {
        $password = $_POST['password'];
        $hash = password_hash($password, PASSWORD_BCRYPT);
        return $hash;
    }

    /**
     * Secure Case 2: Using SHA-256 for secure hashing (Should NOT match)
     */
    public function hmacSecure($key)
    {
        $secret = $_GET['token'];
        $hash = hash_hmac("sha256", $secret, $key);
        return $hash;
    }
}