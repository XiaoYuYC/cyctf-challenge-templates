<?php
declare(strict_types=1);

if ($_SERVER['REQUEST_METHOD'] !== 'GET' || $_SERVER['REQUEST_URI'] !== '/') {
    http_response_code(404);
    exit;
}

$proof = hash_file('sha256', '/tmp/cyctf-flag');
if ($proof === false) {
    http_response_code(503);
    exit;
}
header('Content-Type: text/plain');
header('Cache-Control: no-store');
echo $proof, "\n";
