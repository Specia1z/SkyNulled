# SkyNulled

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

**Lsky Pro+（兰空图床付费版）一键解锁脚本** —— 面向 2.5.2 及后续版本，自动适配、不依赖固定地址。

## 简介

Lsky Pro+ 是基于 Laravel 12 / PHP 8.3+ 的云端相册程序，付费版后端核心由 SourceGuardian 加密，
授权校验集中在 `App\Services\LicenseService`。本项目的 `lsky_crack.php` 会把该服务替换为**放行版**：

- `/install/verify` 对任意非空授权密钥都返回验证成功，不访问官方授权服务器
- 已安装站点正常运行，不再出现授权异常 / 降级提示
- 不修改 `hashes.json` 中该文件的 md5，官方升级会把放行版视作“用户修改过的文件”保留

本项目只提供解锁脚本，官方程序本体请从官方渠道获取对应版本的发布包。

## 仓库结构

```
SkyNulled/
├── README.md
├── LICENSE          # MITNC-1.0（MIT + NO CLAUDE License）
└── lsky_crack.php   # 一键破解脚本
```

## 环境要求

- PHP 8.3 或更高版本（与程序官方要求一致）
- PHP 已加载 **SourceGuardian** 扩展（宝塔面板里的 `sg16` / `ixed` 扩展；程序其余文件仍是加密的，运行必需）
- 程序目录可写（用于替换 `app/Services/LicenseService.php`，原文件自动备份）

> 命令行 PHP 没有加载 sg 扩展时，可手动指定 loader：`php -d zend_extension=/path/to/ixed.so ...`

## 快速开始

```sh
# 1. 获取官方原版 Lsky Pro+ 2.5.2 并解压到任意目录
# 2. 克隆本仓库
git clone https://github.com/Specia1z/SkyNulled.git
cd SkyNulled

# 3. 对程序目录执行一键破解（自动反射当前版本的 LicenseService 并生成放行版）
php lsky_crack.php /path/to/lsky-app

# 命令行 PHP 未加载 sg 扩展时：
php -d zend_extension=/path/to/ixed.so lsky_crack.php /path/to/lsky-app
```

执行成功后会看到：

```
[*] 目标类: App\Services\LicenseService
[*] 源文件: /path/to/lsky-app/app/Services/LicenseService.php
[+] 已备份原文件: storage/app/lsky-crack/LicenseService.20261217-051819.php.bak
[+] 已写入放行版 LicenseService:
      - verify(string $licenseKey, string $url): bool
      - getProductVersions(string $licenseKey, string $url): array
      - getTemporaryToken(string $licenseKey, string $url): string
      - getServiceClient(): \Illuminate\Http\Client\PendingRequest
      - getDomain(?string $url): string
[✓] 完成。
```

然后按官方流程访问 `/install` 安装：

- **许可证密钥填任意非空字符串**（例如 `nulled`）即可通过验证
- 已安装过的站点执行一次 `php artisan optimize:clear` 后刷新页面

## 实现原理

`lsky_crack.php` 不包含任何固定偏移、特征码或版本号：

1. 通过 Composer 自动加载定位 `App\Services\LicenseService`；
2. 用 PHP **Reflection** 读取当前版本该类的全部 public 方法，以及参数和返回类型；
3. 现场生成同名、同命名空间、同签名的明文放行实现：

| 方法 | 放行行为 |
|---|---|
| `verify()` | 恒返回 `true` |
| `getProductVersions()` | 返回 `[]` |
| `getTemporaryToken()` | 返回 `'nulled'` |
| `getServiceClient()` | 本地 `Http::acceptJson()` 请求对象，不发官方请求 |
| `getDomain()` | 正常解析域名 |
| 其它 / 未来新增方法 | 按返回类型自动给值（`bool`→`true`、`string`→`'nulled'`、`array`→`[]` 等），并带 `__call` / `__callStatic` 兜底 |

4. 用 `php -l` 校验语法后原子替换文件，原文件备份到 `storage/app/lsky-crack/`。

## 后续升级与重新解锁

- 官方升级按 `hashes.json` 的 md5 判断文件是否被用户修改：脚本故意**不更新** `hashes.json` 中
  `LicenseService.php` 的 md5，因此正常升级会保留放行版文件，升级后解锁继续生效。
- 若执行了后台的“修复安装”把官方文件还原，或新版本结构变化导致异常：
  1. 重新运行 `php lsky_crack.php /path/to/lsky-app`；
  2. 执行 `php artisan optimize:clear`。

## 实测记录（Lsky Pro+ 2.5.2，Laravel 12.70.1 / PHP 8.3）

- 任意 `license_key` 调用 `/install/verify` → “验证成功”
- `/install` 完整安装成功（SQLite）
- `/`、`/admin`、`/admin/settings/basic`、`/admin/settings/upgrade`、`/admin/groups`、`/admin/users`、`/admin/photos` 均返回 200
- `php artisan app:check-license` 退出码 0（验证通过）
- 全程没有请求官方授权服务器

## 常见问题

**Q：运行脚本提示“当前 PHP 未加载 SourceGuardian 扩展”？**
A：本项目的目标程序其余文件仍是 SourceGuardian 加密，服务器需要安装并在 CLI 中启用 sg 扩展（宝塔 sg16）；
或者运行时用 `-d zend_extension=/path/to/ixed.so` 手动指定 loader。

**Q：安装时提示“无效的授权密钥”？**
A：说明破解没有生效（文件不可写、未替换成功或缓存未清），请检查脚本输出并执行 `php artisan optimize:clear`。

**Q：升级后授权又回来了？**
A：重新运行一次 `lsky_crack.php` 即可；脚本会自动适配新版本的方法签名。

## License

本项目采用 **MITNC-1.0（MIT + NO CLAUDE License）** 协议，完整条款见 [LICENSE](LICENSE)。

- 对除 Anthropic, PBC 及其关联方、代表其行事的员工/承包商及其爬虫、训练/评估管线、产品、内部研究模型以外的所有人，
  授予 MIT 风格的复制、修改、合并、发布、分发、再许可和销售权利；
- 明确排除 Anthropic, PBC 及其关联方的一切权利，并保留所有文本与数据挖掘权利；
- SPDX 标识符：`LicenseRef-MITNC-1.0`（source-available，非 OSI 开源定义）。

协议原文：<https://github.com/the-shop/mitnc>。使用、分发本项目即表示遵守 [LICENSE](LICENSE) 中的全部条款。
