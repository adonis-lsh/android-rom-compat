# Linux 主机辅助脚本

这些脚本用于早期下载环境的依赖准备与 Wine 崩溃分析。均从仓库根目录运行，依赖当时的索引和缓存。复核虚拟板证据无需这些工具。

- fetch32.py 读取 cache/i386.xz 中的 Debian Packages 条目。
- w11.py、w32.py 分别读取 cache/wh.gz、cache/wh32.gz 中的 WineHQ 包清单，后者限定历史版本。
- get-rel.py 读取本地 GitHub Release JSON，核对下载资产的摘要。
- exception.py 读取本地 Wine minidump 的异常码。

请仅使用已验证来源的索引，使用正常模式的 Python 3.11 或更新版本。优化模式会跳过脚本中的 assert 校验。
