<div align="center">

# SkyNulled

**一键解锁工具集合 · 自动适配版本更新**

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)
[![PHP](https://img.shields.io/badge/PHP-%3E%3D%208.3-777BB4?logo=php&logoColor=white)](https://www.php.net/)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Last Commit](https://img.shields.io/github/last-commit/Specia1z/SkyNulled)](https://github.com/Specia1z/SkyNulled/commits/main)
[![Stars](https://img.shields.io/github/stars/Specia1z/SkyNulled?style=flat)](https://github.com/Specia1z/SkyNulled/stargazers)

</div>

---

## 目录

- [项目一览](#项目一览)
- [Lsky Pro+](#lsky-pro)
- [Keepbay](#keepbay)
- [仓库结构](#仓库结构)
- [常见问题](#常见问题)
- [免责声明](#免责声明)
- [License](#license)

---

## 项目一览

| 项目 | 适用版本 | 脚本 | 运行环境 | 说明 |
| --- | --- | --- | --- | --- |
| **Lsky Pro+**（兰空图床付费版） | 2.5.2 及后续版本 | `lsky_crack.php` | PHP 8.3+ / SourceGuardian | 一键解锁安装与授权验证，无需授权密钥 |
| **Keepbay** | 1.1.0 Linux 版及后续版本 | `keepbay_unlock.py` | Linux arm64 / amd64 / Python 3.8+ | 一键解锁授权限制，无需证书、不绑定设备 |

> [!NOTE]
> 本项目只提供解锁脚本，不包含、也不分发任何官方程序本体；请从官方渠道获取对应版本的程序包。

---

## Lsky Pro+

Lsky Pro+ 是基于 Laravel 12 / PHP 8.3+ 的云端相册（图床）程序。
`lsky_crack.php` 对程序根目录一键运行即可完成解锁，并对后续版本更新做了自适应处理。

### 环境要求

| 项目 | 要求 |
| --- | --- |
| PHP | **8.3** 或更高版本 |
| PHP 扩展 | **SourceGuardian**（宝塔面板中的 `sg16` / `ixed`）以及程序官方要求的其它扩展 |
| 目录权限 | 程序根目录可写 |

### 快速开始

1. 获取官方 **Lsky Pro+ 2.5.2** 发布包，并解压到任意目录，例如 `/path/to/lsky-app`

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

4. 访问 `/install` 按官方流程安装：

   - **许可证密钥**填写任意非空字符串（例如 `nulled`）即可通过验证
   - 已安装过的站点执行一次 `php artisan optimize:clear` 后刷新页面即可

### 后续升级

正常升级后解锁状态保持有效；若站点升级后授权状态恢复异常，或执行过后台的
“修复安装”，重新运行一次脚本即可：

```sh
php lsky_crack.php /path/to/lsky-app
php artisan optimize:clear
```

### 实测记录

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

## Keepbay

Keepbay 是基于 Go 编写的本地照片管理程序，提供 Linux arm64 / amd64 版本。
`keepbay_unlock.py` 对程序二进制一键打补丁，输出可直接运行的解锁版，
**不需要证书、不绑定设备**，并自动适配后续重新编译的版本。

### 环境要求

| 项目 | 要求 |
| --- | --- |
| 平台 | Linux **arm64** 或 **amd64** |
| Python | **3.8** 或更高版本（仅使用标准库） |
| 输入文件 | 官方原版 `keepbay` 二进制（未修改过） |

### 快速开始

1. 获取官方 **Keepbay 1.1.0 Linux** 发布包并解压，例如 `/path/to/keepbay`（该路径为目录，内含 `keepbay` 可执行文件和 `lib/`）

2. 克隆本仓库并运行脚本：

   ```sh
   git clone https://github.com/Specia1z/SkyNulled.git
   cd SkyNulled

   python3 keepbay_unlock.py /path/to/keepbay/keepbay -o keepbay.nulled
   chmod +x keepbay.nulled
   ```

   <details>
   <summary>只想用纯特征模式（符号被移除时）？</summary>

   ```sh
   python3 keepbay_unlock.py /path/to/keepbay/keepbay -o keepbay.nulled --aob-only
   ```

   </details>

3. 用输出的 `keepbay.nulled` 替换程序目录里的 `keepbay`（建议先备份原文件），然后按官方方式启动：

   ```sh
   cp /path/to/keepbay/keepbay /path/to/keepbay/keepbay.orig
   cp keepbay.nulled /path/to/keepbay/keepbay
   /path/to/keepbay/keepbay version
   ```

4. 启动服务后登录，在 **设置 → 授权** 中可见 `state: active`、`licensed: true`，
   所有功能均已放开（17 项功能全部允许、用户数不限）。

### 后续升级

程序内置更新会用官方原版覆盖 `keepbay`；对新版二进制重新运行一次脚本即可：

```sh
python3 keepbay_unlock.py /path/to/keepbay/keepbay -o keepbay.nulled
cp keepbay.nulled /path/to/keepbay/keepbay
```

### 实测记录

| 架构 | 检查项 | 结果 |
| --- | --- | :---: |
| arm64 | `keepbay version` / 启动 | ✅ 正常 |
| arm64 | `/api/v1/license` → `state: active, licensed: true` | ✅ |
| arm64 | `/api/v1/edition` → 17 项功能全部允许，`maxUsers: 0` | ✅ |
| arm64 | `POST /api/v1/workflows` | ✅ 201 |
| amd64 | `keepbay version` / 启动 | ✅ 正常 |
| amd64 | `/api/v1/license` → `state: active, licensed: true` | ✅ |
| amd64 | `/api/v1/edition` → 17 项功能全部允许，`maxUsers: 0` | ✅ |
| amd64 | `POST /api/v1/workflows` | ✅ 201 |

两架构实测日志均无授权异常或降级提示。

---

## 仓库结构

```text
SkyNulled/
├── README.md
├── LICENSE            # MITNC-1.0（MIT + NO CLAUDE License）
├── lsky_crack.php     # Lsky Pro+ 一键解锁脚本（PHP）
└── keepbay_unlock.py  # Keepbay 一键解锁脚本（Python）
```

---

## 常见问题

<details>
<summary><b>Lsky：运行脚本提示“当前 PHP 未加载 SourceGuardian 扩展”？</b></summary>

服务器需要安装并在 CLI 中启用 sg 扩展（宝塔 `sg16`），或运行时通过
`-d zend_extension=/path/to/ixed.so` 手动指定 loader。

</details>

<details>
<summary><b>Lsky：安装时提示“无效的授权密钥”？</b></summary>

请确认脚本执行成功、程序目录可写，然后执行 `php artisan optimize:clear` 后重试。

</details>

<details>
<summary><b>Keepbay：运行脚本提示无法定位 / 定位不唯一？</b></summary>

请确认输入的是**官方原版**二进制（未打过补丁），且架构为 Linux arm64 或 amd64。
若符号被改名，可尝试 `--aob-only`；若仍失败，说明该版本改动较大，请提供样本。

</details>

<details>
<summary><b>Keepbay：替换后启动异常？</b></summary>

确认替换的是输出文件并已 `chmod +x`；保留原有 `lib/` 目录不要改动；可随时用备份的 `keepbay.orig` 恢复。

</details>

<details>
<summary><b>升级后解锁失效？</b></summary>

两个项目的脚本都不依赖固定地址，升级后重新运行一次脚本即可。

</details>

---

## 免责声明

> **⚠️ 使用本项目前请仔细阅读以下声明**
>
> - 本项目仅供**学习交流、技术研究与本地测试**使用，**不得用于任何商业用途或非法用途**。
> - 本项目不包含、也不分发任何官方程序本体；官方程序请通过官方渠道获取。
> - 使用本项目所产生的一切直接或间接后果（包括但不限于数据丢失、服务异常、授权纠纷、
>   法律风险等），均由**使用者自行承担**，作者不承担任何责任。
> - 请在下载或使用后 **24 小时内**删除相关文件；如您认可相关软件，请购买正版授权以支持开发者。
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
