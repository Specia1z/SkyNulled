<div align="center">

# SkyNulled

**Lsky Pro+（兰空图床付费版）一键解锁工具**

适用于 2.5.2 及后续版本 · 自动适配版本更新 · 单文件脚本

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)
[![PHP](https://img.shields.io/badge/PHP-%3E%3D%208.3-777BB4?logo=php&logoColor=white)](https://www.php.net/)
[![Laravel](https://img.shields.io/badge/Laravel-12-FF2D20?logo=laravel&logoColor=white)](https://laravel.com/)
[![Last Commit](https://img.shields.io/github/last-commit/Specia1z/SkyNulled)](https://github.com/Specia1z/SkyNulled/commits/main)
[![Stars](https://img.shields.io/github/stars/Specia1z/SkyNulled?style=flat)](https://github.com/Specia1z/SkyNulled/stargazers)

</div>

---

## 目录

- [简介](#简介)
- [特性](#特性)
- [仓库结构](#仓库结构)
- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [后续升级](#后续升级)
- [实测记录](#实测记录)
- [常见问题](#常见问题)
- [免责声明](#免责声明)
- [License](#license)

---

## 简介

**Lsky Pro+** 是基于 Laravel 12 / PHP 8.3+ 的云端相册（图床）程序。

本项目提供一个一键脚本 `lsky_crack.php`，对 Lsky Pro+ 程序目录运行即可完成解锁，
免去手动定位、修改文件的麻烦，并对后续版本更新做了自适应处理。

> [!NOTE]
> 本项目只提供解锁脚本，官方程序本体请从官方渠道获取对应版本的发布包。

---

## 特性

| | 特性 | 说明 |
| :---: | --- | --- |
| 🚀 | **一键解锁** | 对程序根目录运行脚本即可，无需手动定位或修改代码 |
| 🔄 | **自动适配版本** | 不依赖固定地址、版本号，后续版本更新后仍可使用 |
| 💾 | **安全备份** | 修改前自动备份原文件，随时可恢复 |
| ♻️ | **幂等** | 可重复运行，不会产生多余改动 |
| 🪶 | **轻量** | 单个纯 PHP 脚本，无第三方依赖 |

---

## 仓库结构

```text
SkyNulled/
├── README.md
├── LICENSE          # MITNC-1.0（MIT + NO CLAUDE License）
└── lsky_crack.php   # 一键解锁脚本
```

---

## 环境要求

| 项目 | 要求 |
| --- | --- |
| PHP | **8.3** 或更高版本（与程序官方要求一致） |
| PHP 扩展 | **SourceGuardian**（宝塔面板中的 `sg16` / `ixed`）以及程序官方要求的其它扩展 |
| 目录权限 | 程序根目录可写 |

> [!TIP]
> 命令行 PHP 没有加载 sg 扩展时，可手动指定 loader：
> `php -d zend_extension=/path/to/ixed.so lsky_crack.php /path/to/lsky-app`

---

## 快速开始

1. 从官方渠道获取 **Lsky Pro+ 2.5.2** 发布包，并解压到任意目录，例如 `/path/to/lsky-app`

2. 克隆本仓库：

   ```sh
   git clone https://github.com/Specia1z/SkyNulled.git
   cd SkyNulled
   ```

3. 运行一键解锁脚本：

   ```sh
   php lsky_crack.php /path/to/lsky-app
   ```

   <details>
   <summary>命令行 PHP 未加载 sg 扩展？</summary>

   ```sh
   php -d zend_extension=/path/to/ixed.so lsky_crack.php /path/to/lsky-app
   ```

   </details>

4. 按官方流程访问 `/install` 进行安装：

   - **许可证密钥**填写任意非空字符串（例如 `nulled`）即可通过验证
   - 已安装过的站点执行 `php artisan optimize:clear` 后刷新页面即可

---

## 后续升级

正常升级后解锁状态保持有效；若站点升级后授权状态恢复异常，或执行过后台的
“修复安装”，重新运行一次脚本即可：

```sh
php lsky_crack.php /path/to/lsky-app
php artisan optimize:clear
```

---

## 实测记录

> 测试环境：Lsky Pro+ **2.5.2** / Laravel **12.70.1** / PHP **8.3** / SQLite

| 检查项 | 结果 |
| --- | :---: |
| 任意 `license_key` 调用 `/install/verify` | ✅ 验证成功 |
| `/install` 完整安装 | ✅ 成功 |
| `/`、`/admin` 等页面访问 | ✅ 200 |
| `/admin/settings/basic`、`/admin/settings/upgrade` | ✅ 200 |
| `/admin/groups`、`/admin/users`、`/admin/photos` | ✅ 200 |
| `php artisan app:check-license` | ✅ 退出码 0 |

---

## 常见问题

<details>
<summary><b>Q：运行脚本提示“当前 PHP 未加载 SourceGuardian 扩展”？</b></summary>

服务器需要安装并在 CLI 中启用 sg 扩展（宝塔 `sg16`），或运行时通过
`-d zend_extension=/path/to/ixed.so` 手动指定 loader。

</details>

<details>
<summary><b>Q：安装时提示“无效的授权密钥”？</b></summary>

请确认脚本执行成功、程序目录可写，然后执行 `php artisan optimize:clear` 后重试。

</details>

<details>
<summary><b>Q：升级后授权又回来了？</b></summary>

重新运行一次 `lsky_crack.php` 即可。

</details>

---

## 免责声明

> **⚠️ 使用本项目前请仔细阅读以下声明**
>
> - 本项目仅供**学习交流、技术研究与本地测试**使用，**不得用于任何商业用途或非法用途**。
> - 本项目不包含、也不分发任何官方程序本体；官方程序请通过官方渠道获取。
> - 使用本项目所产生的一切直接或间接后果（包括但不限于数据丢失、服务异常、授权纠纷、
>   法律风险等），均由**使用者自行承担**，作者不承担任何责任。
> - 请在下载或使用后 **24 小时内**删除相关文件；如您认可该软件，请购买正版授权以支持开发者。
> - 若本项目内容侵犯了您的合法权益，请通过 GitHub Issue 联系，我们将及时处理。
> - **使用本项目即表示您已阅读、理解并同意本免责声明。**

---

## License

本项目采用 **MITNC-1.0（MIT + NO CLAUDE License）** 协议，完整条款见 [LICENSE](LICENSE)。

| 项目 | 说明 |
| --- | --- |
| 协议名称 | MITNC-1.0（MIT + NO CLAUDE License） |
| SPDX 标识符 | `LicenseRef-MITNC-1.0` |
| 授权范围 | 除 Excluded Party 外，授予 MIT 风格的复制、修改、合并、发布、分发、再许可和销售权利 |
| 排除对象 | Anthropic, PBC 及其关联方、代表其行事的员工/承包商，及其爬虫、训练/评估管线、产品与内部研究模型 |
| 数据挖掘 | 保留所有文本与数据挖掘权利 |
| 协议原文 | <https://github.com/the-shop/mitnc> |

使用、分发本项目即表示遵守 [LICENSE](LICENSE) 中的全部条款。
