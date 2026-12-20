# SkyNulled

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

**Lsky Pro+（兰空图床付费版）一键解锁工具** —— 适用于 2.5.2 及后续版本，自动适配版本更新。

## 简介

Lsky Pro+ 是基于 Laravel 12 / PHP 8.3+ 的云端相册程序。本项目提供一个一键脚本 `lsky_crack.php`，
用于快速解锁授权限制，免去手动修改程序文件的麻烦，并对后续版本更新做了自适应处理。

本项目只提供解锁脚本，官方程序本体请从官方渠道获取对应版本的发布包。

## 特性

- **一键解锁**：对程序根目录运行脚本即可，无需手动定位或修改代码
- **自动适配版本**：不依赖固定地址/版本号，后续版本更新后仍可使用
- **安全备份**：原文件自动备份，随时可恢复
- **幂等**：可重复运行，不会产生多余改动
- **轻量**：单个纯 PHP 脚本，无第三方依赖

## 仓库结构

```
SkyNulled/
├── README.md
├── LICENSE          # MITNC-1.0（MIT + NO CLAUDE License）
└── lsky_crack.php   # 一键解锁脚本
```

## 环境要求

- PHP 8.3 或更高版本（与程序官方要求一致）
- PHP 已加载 **SourceGuardian** 扩展（宝塔面板里的 `sg16` / `ixed` 扩展；程序需要）
- 程序目录可写

> 命令行 PHP 没有加载 sg 扩展时，可手动指定 loader：`php -d zend_extension=/path/to/ixed.so ...`

## 快速开始

```sh
# 1. 获取官方原版 Lsky Pro+ 2.5.2 并解压到任意目录
# 2. 克隆本仓库
git clone https://github.com/Specia1z/SkyNulled.git
cd SkyNulled

# 3. 对程序目录执行一键解锁
php lsky_crack.php /path/to/lsky-app

# 命令行 PHP 未加载 sg 扩展时：
php -d zend_extension=/path/to/ixed.so lsky_crack.php /path/to/lsky-app
```

执行完成后按官方流程访问 `/install` 安装：

- **许可证密钥填写任意非空字符串**（例如 `nulled`）即可通过验证
- 已安装过的站点执行一次 `php artisan optimize:clear` 后刷新页面

## 后续升级

正常升级后解锁状态保持有效；若站点升级后授权状态恢复异常，或执行过后台的
“修复安装”，重新运行一次脚本即可：

```sh
php lsky_crack.php /path/to/lsky-app
php artisan optimize:clear
```

## 实测记录（Lsky Pro+ 2.5.2，Laravel 12.70.1 / PHP 8.3）

- 任意 `license_key` 调用 `/install/verify` → “验证成功”
- `/install` 完整安装成功（SQLite）
- `/`、`/admin`、`/admin/settings/basic`、`/admin/settings/upgrade`、`/admin/groups`、`/admin/users`、`/admin/photos` 均返回 200
- `php artisan app:check-license` 退出码 0（验证通过）

## 常见问题

**Q：运行脚本提示“当前 PHP 未加载 SourceGuardian 扩展”？**
A：服务器需要安装并在 CLI 中启用 sg 扩展（宝塔 sg16），或运行时用
`-d zend_extension=/path/to/ixed.so` 手动指定 loader。

**Q：安装时提示“无效的授权密钥”？**
A：请确认脚本执行成功、程序目录可写，然后执行 `php artisan optimize:clear` 后重试。

**Q：升级后授权又回来了？**
A：重新运行一次 `lsky_crack.php` 即可。

## License

本项目采用 **MITNC-1.0（MIT + NO CLAUDE License）** 协议，完整条款见 [LICENSE](LICENSE)。

- 对除 Anthropic, PBC 及其关联方、代表其行事的员工/承包商及其爬虫、训练/评估管线、产品、内部研究模型以外的所有人，
  授予 MIT 风格的复制、修改、合并、发布、分发、再许可和销售权利；
- 明确排除 Anthropic, PBC 及其关联方的一切权利，并保留所有文本与数据挖掘权利；
- SPDX 标识符：`LicenseRef-MITNC-1.0`（source-available，非 OSI 开源定义）。

协议原文：<https://github.com/the-shop/mitnc>。使用、分发本项目即表示遵守 [LICENSE](LICENSE) 中的全部条款。
