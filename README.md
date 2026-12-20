# SkyNulled

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

针对 **Lsky Pro+**、**Keepbay** 与 **Novaix** 的本地解锁脚本集合。脚本不依赖固定地址或版本号，程序更新后重新运行即可继续使用。

## 目录

- [项目](#项目)
- [Lsky Pro+](#lsky-pro)
- [Keepbay](#keepbay)
- [Novaix](#novaix)
- [目录结构](#目录结构)
- [常见问题](#常见问题)
- [免责声明](#免责声明)
- [License](#license)

## 项目

| 项目 | 脚本 | 适用版本 | 运行环境 |
| --- | --- | --- | --- |
| Lsky Pro+（兰空图床付费版） | `lsky_crack.php` | 2.5.2 及后续版本 | PHP 8.3+、SourceGuardian 扩展 |
| Keepbay（Linux 版） | `keepbay_unlock.py` | 1.1.0 及后续版本 | Linux arm64 / amd64、Python 3.8+ |
| Novaix（IDC 管理系统） | `novaix_unlock.py` | 0.6.2 及后续版本 | Linux amd64、Python 3.8+ |

本项目仅提供解锁脚本，不包含任何官方程序文件；请从官方渠道获取对应版本的程序包。

## Lsky Pro+

### 环境要求

- PHP 8.3 或更高版本
- PHP 已加载 SourceGuardian 扩展（宝塔面板中的 `sg16` / `ixed`）
- 满足程序官方要求的其它扩展与环境
- 程序根目录可写

### 使用方法

1. 将官方 Lsky Pro+ 2.5.2 发布包解压至 `/path/to/lsky-app`。

2. 克隆仓库并运行脚本：

   ```sh
   git clone https://github.com/Specia1z/SkyNulled.git
   cd SkyNulled
   php lsky_crack.php /path/to/lsky-app
   ```

   命令行 PHP 未加载 SourceGuardian 扩展时，手动指定 loader：

   ```sh
   php -d zend_extension=/path/to/ixed.so lsky_crack.php /path/to/lsky-app
   ```

3. 访问 `/install` 按官方流程安装。许可证密钥填写任意非空字符串（例如 `nulled`）即可通过验证。

4. 若站点已安装，执行 `php artisan optimize:clear` 后刷新页面。

### 升级后

正常升级后脚本效果通常保持有效。若升级后授权状态出现异常，或执行过后台的“修复安装”，重新运行脚本并清理缓存：

```sh
php lsky_crack.php /path/to/lsky-app
php artisan optimize:clear
```

## Keepbay

### 环境要求

- Linux arm64 或 amd64
- Python 3.8 或更高版本（仅使用标准库）
- 官方原版 `keepbay` 二进制

### 使用方法

1. 将官方 Keepbay 1.1.0 Linux 发布包解压至 `/path/to/keepbay`。

2. 生成解锁版二进制：

   ```sh
   git clone https://github.com/Specia1z/SkyNulled.git
   cd SkyNulled
   python3 keepbay_unlock.py /path/to/keepbay/keepbay -o keepbay.nulled
   chmod +x keepbay.nulled
   ```

   若符号信息被移除，可尝试纯特征模式：

   ```sh
   python3 keepbay_unlock.py /path/to/keepbay/keepbay -o keepbay.nulled --aob-only
   ```

3. 备份并替换原文件：

   ```sh
   cp /path/to/keepbay/keepbay /path/to/keepbay/keepbay.orig
   cp keepbay.nulled /path/to/keepbay/keepbay
   ```

4. 按官方方式启动服务，登录后可在 **设置 → 授权** 中查看状态。

### 升级后

程序内置更新会用官方原版覆盖 `keepbay`。升级后重新运行脚本生成并替换即可：

```sh
python3 keepbay_unlock.py /path/to/keepbay/keepbay -o keepbay.nulled
cp keepbay.nulled /path/to/keepbay/keepbay
```

## Novaix

### 环境要求

- Linux amd64
- Python 3.8 或更高版本（仅使用标准库）
- 官方原版 `novaix` 二进制

### 使用方法

1. 将官方 Novaix 发布包解压至 `/path/to/novaix`。

2. 生成解锁版二进制：

   ```sh
   git clone https://github.com/Specia1z/SkyNulled.git
   cd SkyNulled
   python3 novaix_unlock.py /path/to/novaix/novaix -o novaix.nulled
   chmod +x novaix.nulled
   ```

   若符号信息被移除，可尝试纯特征模式：

   ```sh
   python3 novaix_unlock.py /path/to/novaix/novaix -o novaix.nulled --aob-only
   ```

3. 备份并替换原文件：

   ```sh
   cp /path/to/novaix/novaix /path/to/novaix/novaix.orig
   cp novaix.nulled /path/to/novaix/novaix
   ```

4. 按官方方式启动服务，登录管理后台后在系统设置中查看授权状态。

### 升级后

程序内置更新会用官方原版覆盖 `novaix`。升级后重新运行脚本生成并替换即可：

```sh
python3 novaix_unlock.py /path/to/novaix/novaix -o novaix.nulled
cp novaix.nulled /path/to/novaix/novaix
```

## 目录结构

```text
SkyNulled/
├── README.md
├── LICENSE            # MITNC-1.0（MIT + NO CLAUDE License）
├── lsky_crack.php     # Lsky Pro+ 解锁脚本（PHP）
├── keepbay_unlock.py  # Keepbay 解锁脚本（Python）
└── novaix_unlock.py   # Novaix 解锁脚本（Python）
```

## 常见问题

### Lsky Pro+ 提示“当前 PHP 未加载 SourceGuardian 扩展”

服务器需要在 CLI 中启用 sg 扩展（宝塔 `sg16`），或运行时通过
`-d zend_extension=/path/to/ixed.so` 指定 loader。

### Lsky Pro+ 安装时提示“无效的授权密钥”

确认脚本执行成功且程序目录可写，然后执行 `php artisan optimize:clear` 后重试。

### Keepbay 提示无法定位目标

确认输入的是官方原版二进制，且架构为 Linux arm64 或 amd64。若符号被改名，可尝试 `--aob-only`；
若仍失败，说明该版本与当前支持的版本差异较大。

### Keepbay 替换后无法启动

确认已对输出文件执行 `chmod +x`，并保持程序目录中的 `lib` 等文件不变；如有问题可恢复备份的 `keepbay.orig`。

### Novaix 提示无法定位目标

确认输入的是官方原版二进制，且架构为 Linux amd64。若符号被改名，可尝试 `--aob-only`；若仍失败，说明该版本与当前支持的版本差异较大。

## 免责声明

> **使用本项目前请仔细阅读以下声明**
>
> - 本项目仅供**学习交流、技术研究与本地测试**使用，**不得用于任何商业用途或非法用途**。
> - 本项目不包含、也不分发任何官方程序本体；官方程序请通过官方渠道获取。
> - 使用本项目所产生的一切直接或间接后果（包括但不限于数据丢失、服务异常、授权纠纷、
>   法律风险等），均由**使用者自行承担**，作者不承担任何责任。
> - 请在下载或使用后 **24 小时内**删除相关文件；如您认可相关软件，请购买正版授权以支持开发者。
> - 若本项目内容侵犯了您的合法权益，请通过 GitHub Issue 联系，我们将及时处理。
> - **使用本项目即表示您已阅读、理解并同意本免责声明。**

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
