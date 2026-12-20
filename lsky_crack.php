#!/usr/bin/env php
<?php
/**
 * Lsky Pro+ (兰空图床付费版) 一键解锁脚本 —— 不写死版本号，自动适配后续版本。
 *
 * 原理：
 *   程序把授权校验放在 SourceGuardian 加密的 App\Services\LicenseService 里。
 *   本脚本用 PHP 反射（ReflectionClass）读取该类当前版本暴露的所有 public 方法及签名，
 *   现场生成一个同名同签名的“放行版”类文件覆盖它：
 *     - verify()              -> true
 *     - getProductVersions()  -> []
 *     - getTemporaryToken()   -> 'nulled'
 *     - getServiceClient()    -> 本地构造的 PendingRequest（不会访问官方授权服务器）
 *     - getDomain()           -> 正常解析域名
 *     - 其它/未来新增方法      -> 按返回类型自动给出放行值（bool=true, string='nulled', array=[], ...）
 *
 * 因为不是按固定字节/偏移打补丁，后续版本即使重新编译、加密、改地址，只要类名与方法签名还在，
 * 重新运行本脚本即可自动适配。原文件会备份到 storage/app/lsky-crack/ 下。
 *
 * 用法（在服务器上、使用带 SourceGuardian 扩展的 PHP 运行）：
 *   php lsky_crack.php /path/to/lsky-app
 *   php -d zend_extension=/path/to/ixed.so lsky_crack.php /path/to/lsky-app
 *
 * 注意：
 *   - 官方升级按 hashes.json 的 md5 判断文件是否被改过，被改过的文件升级时会保留，
 *     所以本脚本故意不更新 hashes.json 中 LicenseService.php 的 md5 —— 升级后解锁依然生效。
 *     若执行了“修复安装”把官方文件还原，再运行一次本脚本即可。
 */

declare(strict_types=1);

function fail(string $msg): never
{
    fwrite(STDERR, "[!] $msg\n");
    exit(1);
}

$root = $argv[1] ?? getcwd();
$root = realpath((string) $root);
if ($root === false || !is_dir($root)) {
    fail('用法: php lsky_crack.php <lsky-pro-app-dir>');
}
$autoload = $root . '/vendor/autoload.php';
if (!is_file($autoload)) {
    fail("未找到 vendor/autoload.php：$root 不是 Lsky Pro+ 程序根目录");
}
chdir($root);
$sgFile = $root . '/app/Services/LicenseService.php';
if (is_file($sgFile) && !function_exists('sg_load') && str_contains((string) file_get_contents($sgFile), 'sg_load')) {
    fail('当前 PHP 未加载 SourceGuardian 扩展（sg_load 不存在）。请改用服务器上带 sg 扩展的 PHP 运行本脚本：'
        . "\n    php -d zend_extension=/path/to/ixed.so lsky_crack.php " . $root);
}
require $autoload;

$className = 'App\\Services\\LicenseService';
if (!class_exists($className)) {
    fail("找不到类 $className（程序结构可能已变化，请检查 app/Services/LicenseService.php）");
}

$rc = new ReflectionClass($className);
$file = $rc->getFileName();
if ($file === false) {
    fail("无法获取 $className 的源文件路径");
}
$file = realpath($file) ?: $file;

if (!function_exists('sg_load') && is_file($file) && str_contains((string) file_get_contents($file), 'sg_load')) {
    fail("当前 PHP 未加载 SourceGuardian 扩展（sg_load 不存在），请改用服务器上带 sg 扩展的 PHP 运行本脚本");
}

echo "[*] 程序目录: $root\n";
echo "[*] 目标类:   $className\n";
echo "[*] 源文件:   $file\n";

/* ---------------- 反射收集方法 ---------------- */
$methods = [];
foreach ($rc->getMethods(ReflectionMethod::IS_PUBLIC) as $m) {
    if ($m->getDeclaringClass()->getName() !== $className) {
        continue;
    }
    if ($m->getName() === '__construct') {
        continue;
    }
    $methods[] = $m;
}
if (!$methods) {
    fail('LicenseService 里没有可反射的 public 方法');
}

function renderNamedType(ReflectionNamedType $t): string
{
    $n = $t->getName();
    if (!$t->isBuiltin() && !in_array($n, ['self', 'static', 'parent', 'mixed', 'null', 'false', 'true'], true)) {
        $n = '\\' . $n;
    }
    if ($t->allowsNull() && !in_array($n, ['mixed', 'null'], true)) {
        return '?' . $n;
    }
    return $n;
}

function renderType(?ReflectionType $t): string
{
    if ($t === null) {
        return '';
    }
    if ($t instanceof ReflectionNamedType) {
        return renderNamedType($t);
    }
    if ($t instanceof ReflectionUnionType) {
        $parts = [];
        foreach ($t->getTypes() as $u) {
            $parts[] = $u instanceof ReflectionNamedType ? renderNamedType($u) : (string) $u;
        }
        return implode('|', $parts);
    }
    if ($t instanceof ReflectionIntersectionType) {
        $parts = [];
        foreach ($t->getTypes() as $u) {
            $parts[] = $u instanceof ReflectionNamedType ? renderNamedType($u) : (string) $u;
        }
        return implode('&', $parts);
    }
    return '';
}

function renderParams(ReflectionMethod $m): string
{
    $out = [];
    foreach ($m->getParameters() as $p) {
        $s = '';
        $t = $p->getType();
        if ($t !== null) {
            $s .= renderType($t) . ' ';
        }
        if ($p->isPassedByReference()) {
            $s .= '&';
        }
        if ($p->isVariadic()) {
            $s .= '...';
        }
        $s .= '$' . $p->getName();
        if ($p->isDefaultValueAvailable()) {
            if ($p->isDefaultValueConstant()) {
                $c = (string) $p->getDefaultValueConstantName();
                $s .= ' = ' . (str_contains($c, '::') ? '\\' . ltrim($c, '\\') : $c);
            } else {
                $s .= ' = ' . var_export($p->getDefaultValue(), true);
            }
        } elseif ($p->isOptional() && !$p->isVariadic()) {
            $s .= ' = null';
        }
        $out[] = $s;
    }
    return implode(', ', $out);
}

function bodyFor(ReflectionMethod $m): string
{
    $name = $m->getName();
    $rt = $m->getReturnType();

    // ---- 已知方法的行为覆盖 ----
    if ($name === 'verify') {
        return "        return true;";
    }
    if ($name === 'getProductVersions') {
        return "        return [];";
    }
    if ($name === 'getTemporaryToken') {
        return "        return 'nulled';";
    }
    if ($name === 'getServiceClient') {
        return "        return \\Illuminate\\Support\\Facades\\Http::acceptJson()->withHeaders([\n"
            . "            'X-License-Key' => 'nulled',\n"
            . "            'X-Identifier' => 'localhost',\n"
            . "        ]);";
    }
    if ($name === 'getDomain') {
        $ps = $m->getParameters();
        $v = isset($ps[0]) ? '$' . $ps[0]->getName() : '$url';
        return '        $u = (string) (' . $v . " ?? '');\n"
            . "        return parse_url(\$u, PHP_URL_HOST) ?: (\$u ?: 'localhost');";
    }

    // ---- 其它方法：按返回类型给出放行值 ----
    if ($rt === null) {
        return '        return null;';
    }
    if ($rt instanceof ReflectionNamedType) {
        $n = $rt->getName();
        switch ($n) {
            case 'void':
                return '';
            case 'never':
                return '        return null;';
            case 'bool':
            case 'true':
                return '        return true;';
            case 'false':
                return '        return false;';
            case 'string':
                return "        return 'nulled';";
            case 'int':
                return '        return 0;';
            case 'float':
                return '        return 0.0;';
            case 'array':
            case 'iterable':
                return '        return [];';
            case 'object':
                return '        return new \\stdClass();';
            case 'mixed':
            case 'null':
                return '        return null;';
            case 'self':
            case 'static':
                return '        return $this;';
            case 'callable':
                return '        return static fn () => null;';
        }
        if ($rt->allowsNull()) {
            return '        return null;';
        }
        if (is_a($n, \Illuminate\Http\Client\PendingRequest::class, true)) {
            return "        return \\Illuminate\\Support\\Facades\\Http::acceptJson();";
        }
        return '        return null;';
    }
    if ($rt instanceof ReflectionUnionType) {
        $names = [];
        foreach ($rt->getTypes() as $u) {
            $names[] = $u->getName();
        }
        if (in_array('null', $names, true)) {
            return '        return null;';
        }
        if (in_array('bool', $names, true)) {
            return '        return true;';
        }
        if (in_array('string', $names, true)) {
            return "        return 'nulled';";
        }
        if (array_intersect($names, ['array', 'iterable'], true)) {
            return '        return [];';
        }
        if (array_intersect($names, ['int', 'float'], true)) {
            return '        return 0;';
        }
        return '        return null;';
    }
    return '        return null;';
}

function renderMethod(ReflectionMethod $m): string
{
    $vis = 'public';
    if ($m->isStatic()) {
        $vis .= ' static';
    }
    $name = $m->getName();
    $params = renderParams($m);
    $rt = $m->getReturnType();
    $rts = $rt !== null ? ': ' . renderType($rt) : '';
    $body = bodyFor($m);
    $out = "    $vis function $name($params)$rts\n    {\n";
    if ($body !== '') {
        $out .= $body . "\n";
    }
    $out .= "    }\n";
    return $out;
}

$ns = $rc->getNamespaceName();
$short = $rc->getShortName();
$out = "<?php\n\n";
$out .= "// Generated by lsky_crack.php —— LicenseService 放行版（本地实验用途）\n";
$out .= "// 原文件已备份到 storage/app/lsky-crack/ 下；本文件在官方升级时会作为“用户修改过的文件”被保留。\n\n";
if ($ns !== '') {
    $out .= "namespace $ns;\n\n";
}
$out .= "class $short\n{\n";
foreach ($methods as $m) {
    $out .= renderMethod($m) . "\n";
}
if (!$rc->hasMethod('__call')) {
    $out .= "    public function __call(\$name, \$args)\n    {\n        return null;\n    }\n\n";
}
if (!$rc->hasMethod('__callStatic')) {
    $out .= "    public static function __callStatic(\$name, \$args)\n    {\n        return null;\n    }\n\n";
}
$out = rtrim($out) . "\n}\n";

/* ---------------- 备份 + 写入 + 语法检查 ---------------- */
$backupDir = $root . '/storage/app/lsky-crack';
if (!is_dir($backupDir) && !@mkdir($backupDir, 0775, true)) {
    fail("无法创建备份目录 $backupDir");
}
$original = is_file($file) ? file_get_contents($file) : false;
$isStub = $original !== false && str_contains($original, 'Generated by lsky_crack.php');
if ($original !== false && !$isStub) {
    $bak = $backupDir . '/LicenseService.' . date('Ymd-His') . '.php.bak';
    if (!@copy($file, $bak)) {
        fail("备份原文件失败: $bak");
    }
    echo "[+] 已备份原文件: $bak\n";
}

$tmp = $file . '.tmp.' . getmypid();
if (file_put_contents($tmp, $out) === false) {
    fail("写入临时文件失败: $tmp");
}
$lint = shell_exec(escapeshellarg(PHP_BINARY) . ' -l ' . escapeshellarg($tmp) . ' 2>&1');
if ($lint === null || !str_contains((string) $lint, 'No syntax errors')) {
    @unlink($tmp);
    fail("生成的代码语法检查失败，已中止:\n$lint");
}
if (!@rename($tmp, $file)) {
    @unlink($tmp);
    fail("替换 $file 失败（检查文件权限）");
}
@chmod($file, 0644);

echo "[+] 已写入放行版 LicenseService:\n";
foreach ($methods as $m) {
    echo "      - " . $m->getName() . '(' . renderParams($m) . ')' . ($m->getReturnType() ? ': ' . renderType($m->getReturnType()) : '') . "\n";
}
echo "[✓] 完成。之后安装/使用时任意许可证密钥均会验证成功，不会访问官方授权服务器。\n";
echo "    如已安装过，请执行: php artisan optimize:clear\n";
exit(0);
