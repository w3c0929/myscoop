# myscoop 项目进展

## 项目概述

个人 Scoop Bucket 仓库，收集 Windows 软件制作便携安装包。

```powershell
scoop bucket add myscoop https://github.com/w3c0929/myscoop.git
```

GitHub: https://github.com/w3c0929/myscoop

## 当前状态（截至 2027-01-02）

- **收录软件总数**: 214 款
- **本地维护（自托管 Release）**: 86 款
- **第三方官方（引用原项目 Release）**: 128 款

## 脚本能力（myscoop-update.py 最新）

- `--add <仓库链接> [--name 应用名]`：仓库模式一键收录（信息/评分/架构/autoupdate 模板自动生成）
  - **`--more`**：主程序 + cudart 运行时配对合并收录——同架构同 CUDA 版本成对生成 url/hash 数组（Scoop 依次解压合并到同一目录），同架构多 CUDA 版本取最高（13.3 > 12.4），cudart 文件名保持写死与 tag 解耦；无配对回退常规流程（示例：prllama / llama.cpp Prism fork）
  - **`--dl`**：生成 json 后**必须下载**（清空 API digest 强制实测下载重算 hash）自动探测补全——zip/7z 列 exe 交互选主程序（`--select 编号|exe名` 免交互，列表去重+编号）；exe（portable/setup 统一）Inno/NSIS 解包探测内部主程序并自动补 pre_install（cherry 实测 102 exe）；msi 实测下载回填 hash；多架构自动下载 64bit 主架构
  - autoupdate 模板：文件名中非语义 tag 子串自动模板化为 `$version`（防下版 404）
  - **单 exe 版本名资产 → 固定 bin（2026-11-25，`_portable_rename_fields`）**：资产名含版本号（如 `arke-0.9.1.exe`）时 `bin`/`shortcuts` 自动用去版本固定名（`arke.exe`）+ `pre_install` 通配重命名（`arke*.exe`）；原先写死版本名，autoupdate 升版后 shim/快捷方式失配（`sync_bin_version` 只覆盖 CI 更新路径，客户端 `scoop install app@版本` 仍坏）。多架构各自不同资产名时跳过；`--dl` 探测出 Inno/NSIS 内部主程序时以探测结果为准；`--add --dl` 重跑先清掉上次生成的旧脚本（`_is_portable_rename_script`）防阻塞 NSIS 解包分支。回归测试 `tools/test_guards.py`
  - 资产判定：x86_64/amd64 正确判 64bit（修复含 x86 子串误判），i686/i386 → 32bit；平台裸二进制（.arm/.x86_64/.s390x 等无 .exe 跨平台产物）与无扩展名校验文件（SHA256SUMS）不再混入 Windows 资产
- `--add <直链|下载页|模板>`：直链/下载页/模板新增强（含 Inno/NSIS 探测、--fill-bin URL 模式）
- `--installer-mode`：注册型软件存量清单迁移 installer 模式
- `--all` / 单清单更新：GitHub API digest 免下载更新；CI 每 4 小时由外部定时器调用 workflow_dispatch 触发，GitHub 自身 cron 每天 1 次兜底；**资产守卫**：latest 无可下载 Windows 资产（如 monorepo 子包噪音 tag，assets 为空）时回退 releases 列表取带资产者，全架构匹配失败则跳过不写入
  - **更新后自动同步 README**（2026-10-12，`sync_readme_after_update` 内置）：版本列（第三方表=清单 version）+ 创建列（git 首次提交日期）+ 更新列（**本次真正变更的清单取当天**——随后即提交，与提交日一致；其余取最近提交日期）；幂等、`--dry-run` 不写、异常只警告。原先需单独跑 `tools/sync_readme_versions.py`（CI 用其内联副本），现本地一条 `--all` 到位；与 CI 内联步骤逻辑等价 → **CI 行为不变**（其内联步骤变幂等空操作）。首次实跑修正了 4 处 README 落后（zhiyiime 1.4.2 / anclicker 1.4.9 / bongocat 2.3.0 / kvninfer 创建日）
  - **hash 漂移自愈**（2026-11-25，`heal_hash_drift`）：版本未变但上游重传了同版本资产（digest 变化，如 finch 1.8.2 发布后次日重传）时，按 GitHub API digest 自动修正清单 hash；多架构逐架构按 URL 文件名匹配，数组型 url（--more）/无 digest/资产缺失的架构跳过；与 URL 构建号漂移自愈同走"版本未变"分支，写盘并计入"已更新"（finch 实测：注入旧 hash → 自动自愈回 `ef0abda8…`，再跑幂等）
- **配对资产自动更新**（`--more` 生成的数组型 url/hash，如 prllama）：`_update_pair_block` 逐项 `$version` 替换 → `match_asset` → 回写同下标 url/hash；cudart 项（名不含版本）强制精确匹配，防跨 CUDA 版本误配。数组走独立分支，标量清单行为不变（回归测试 `tools/test_pair_update.py`）
- **收录预检（`--add`，与更新共用 `pick_effective_release`）**：只取"非 draft/untagged + 含 Windows 资产"的**最新** release——**只按资产判定，不看 prerelease/rc**；最新版若是零资产空 release 会自动往下探到最近带 Windows 资产的（如 kvllama `v0.17.0` 空 → 取 `v0.16.0-rc3-prism.3`）；全无则打印候选表后跳过、不写文件。archived/fork 默认警告（`--allow-archived` 静音）；直链/`--from`/`--fill-bin` 只提示不阻断（回归测试 `tools/test_effective_release.py`）
- **便携资产不做 installer 模式**（`_is_portable_asset`）：`--dl` 的 NSIS 分支里，资产名明示 portable（`-portable`/`_portable` 段）时，即便描述命中"输入法/驱动"等注册型关键词也不套 `installer` 模式，改走 `NSIS_PRE_INSTALL` 7z 解包——否则 Scoop 把便携 exe 当安装器执行（`/S /D=$dir` 不识别）→ 程序被直接启动、`$dir` 无 bin 目标 → 建 shim 失败（修 `xtranslate`；实测解包产出 `Xtranslate.exe` 可达；回归测试 `tools/test_guards.py`）
- **installer 模式卸载脚本三级回退 + 自管理式安装器支持**（2026-10-12，`_uninstall_script`）：`post_uninstall` 不再只找 `$dir\unins*.exe`——① `$dir\unins*.exe` ② 注册表 `Uninstall` 键搜索（`InstallLocation`/`InstallBaseLocation`/`DisplayIcon` 含应用名 → 定位 `unins*.exe` RunAs 运行；Inno 的 `unins000.exe` 与 NSIS 的 `uninstall.exe` 同被 `unins*` 覆盖）③ 找不到则打印提示（防静默空转）。**自管理式安装器自动判定**（`self_managing_installer_fields` + `probe_nsis_exes` 返回标记）：NSIS 载荷含 `*installer-helper.exe`（如 zhiyi 的 `zhiyi-installer-helper.exe`）时——自动不建 bin/shortcuts（免提示）+ 生成 **script 形态 installer**（`RunAs` 提权 + `/D=$persist_dir\<应用名>`：persist 下**全新稳定**目录；1.4.0 起安装器尊重 `/D`，指向**已存在**目录会直接 exit 1——Scoop args 形态的 `/D=$dir`（已存在且含安装器副本）正是 1.4.0 安装失败的根因，实测复现 exit 1/1.1s，改 script 形态实测通过）。手动场景探针处仍可输入 **`0`**（不建 bin/shortcuts；`--select 0` 免交互；zip 路径同样支持）——三层防占位回填：清模板占位 + `merge_existing_manifest(drop=…)` 阻止旧占位合并 + `_bin_skipped` 标记阻止 `--dl` finally 恢复。教训：`Uninstall\<AppName>` 键**仅成功安装后才写入**（早期失败安装时不存在，曾误判"网友卸载脚本不成立"）；`Start-Process -Wait` 会等**整个进程树**——安装器启动的常驻服务进程会让它"假挂起"（用 `$p.WaitForExit()` 只等直接进程）；**`/D` 目标必须装前清空**（2026-10-12 补）——script 形态只解决**首次安装**，**更新/重装**时 `/D=$persist_dir\zhiyiime` 已存在（上次安装残留）→ 安装器照样 exit 1（症状：`scoop update zhiyiime` 每次必失败，卸载后仍失败）→ 清单在装前加 `if (Test-Path "$persist_dir\zhiyiime") { Remove-Item "$persist_dir\zhiyiime" -Recurse -Force }`（persist 只装程序文件、用户配置与学习数据在 `%USERPROFILE%\zhiyi`，删除安全；重装由安装器重建）；**占用时改名绕过**（同日再补）——残留目录里的 `zhiyi_tsf_x64.dll` / `zhiyi-resources.dll` 常被 explorer 等进程加载 → `Remove-Item` 报 Access denied（**管理员也删不掉**：是文件锁不是权限）→ 脚本改「先删；删不掉则 `Rename-Item` 成 `<app>.busy-<时间戳>`」（Windows 允许重命名正在使用的 DLL 所在目录，**实测通过**），装完再清残留；`self_managing_installer_fields` 生成器同步带上这三步
  - **升级先停服务（2026-10-14，参考 zhiyuime.json 形态）**：清理前加三步——① 注册表 InstallLocation 下旧版 `*-installer-helper.exe force-stop-server`（优雅停服务；不存在或不支持该子命令则静默跳过）② 兜底 `Get-Process | Where-Object { $_.Path -like "$persist_dir\*" } | Stop-Process -Force`（杀掉所有从 persist 运行的进程，**通用**：不依赖进程名/注册表键名）③ `Start-Sleep -Milliseconds 800`；停服务后多数情况**直接删即可**（rename 仅作兜底）；`post_uninstall`（`_uninstall_script`）同样先停服务，注册表搜索补 **HKCU**（自管理式安装器写 HKCU 的情形）；装后再**校验注册表 InstallLocation**（未变则黄字警告"安装可能没生效"）。zhiyiime.json 与生成器均已切换为该形态
- **资产筛选加固**：`is_windows_asset` 排除源码包（`-source`/`-src` 独立段）、脚本（`.ps1/.sh/.bat/.cmd/.py` 等）、校验/元数据；**校验和文件的其他写法**（`*.SHA256SUMS`/`*.sha512sums`/`*.md5sums`/`*.checksums`/`*.digest`/`*.sums`，正则大小写不敏感）也排除——原后缀匹配只覆盖 `.sum`/`.sha256`，`…x64.SHA256SUMS` 会漏且带 x64 时得 +2 分，可能被当成主资产（修 `vtracer`；回归测试 `tools/test_guards.py`）；generic 兜底仅限可安装包（防源码包被兜底进缺失架构）；`description` 为 null 时回退；`--add` 检测同一 checkver 来源重复（防重复收录/上游改名）；`arch_url_hash` 支持数组型 url（配对清单取主资产）
- **"隐身"的 macOS/Linux 资产排除（`foreign_platform_assets`，两条规则叠加）**：① 权威——release 含 `latest-mac.yml` / `latest-linux.yml`（electron-builder 平台清单）时解析其列出的文件名排除；② 启发式——与同名 `.dmg` 成对的 `.zip`（去扩展名后相同）视为 macOS。接入两个判断点：`--add` 的 Windows 候选筛选 + `_release_has_windows_asset`（资产守卫，防"只发 mac 包"的 release 被误判为有 Windows 资产）。教训：`freellmapi` 的 `-x64.zip`/`-arm64.zip` 实为 macOS 包（名字无 mac 标记）被当 Windows 资产 → `--dl` 探测"未发现 exe"、真 Windows 包 `-win.zip` 被兜底塞进 32bit。影响实测：47 个 GitHub-release 型清单全扫，仅 freellmapi 受影响、0 误伤
- **一致性校验 `--check`**：校验 README 两表行数之和 == `bucket/` 清单数、逐条一一对应、`progress.md` 计数一致，**外加表格结构**（数据行须紧随分隔行之后、序号须 1..N 连续）；不一致非零退出（已挂 CI）。结构校验补旧盲点：只数行数时"新行插到表头之前"与"序号 | 0 |"都会被漏过（`_parse_readme_table`，回归测试 `tools/test_check_struct.py`）。`--all` 逐文件异常打印 traceback + 汇总并以非零退出码报告（不再静默）；`fetch_json` 支持 `GH_TOKEN`/`GITHUB_TOKEN` 并对 429/5xx 退避重试（回归测试 `tools/test_guards.py`）
- **清单编码（BOM）防线**（2026-10-14）：`bucket/*.json` 必须 **UTF-8 无 BOM**——BOM 会让 Python 工具链报 `Unexpected UTF-8 BOM (decode using utf-8-sig)` → **CI 报异常**（`[异常] zhiyuime.json` → `##[error]`；教训：commit `9e1be96` 给 zhiyuime.json 带了 BOM）。`myscoop-update.py` **读取端统一 `utf-8-sig`**（11 处：`read_text` / `open(..., "r")` / `json.load(open(...))`，容忍 BOM），**写入端保持 `utf-8`（不写 BOM）**。实测：带 BOM 文件跑 `--dry-run` 不再报错
- **静态 latest 直链 + 文本正则 checkver**：安装包不在 GitHub Release 且只有免版本别名时（如 dsh），`checkver` 用 `url`+`regex` 取版本（**显式 url+regex 优先走文本分支**，即使 url 是 GitHub API）；`autoupdate.url` 写静态直链，版本变化时原样下载重算 hash、**内容未变不提升版本**（防幽灵更新）；`fetch_text` 支持 GitHub token（回归测试 `tools/test_static_au.py`）；**网络层重试（2026-11-25）**：连接重置/SSL 握手超时等 `URLError`/`TimeoutError`/`OSError` 与 429/5xx 退避重试 2 次（`2**attempt` 秒），单次超时 60s→30s，HTTPError（4xx/404）不重试立即抛出——CI（境外）抓国内站点偶发 `handshake operation timed out`（pixpin 告警）可自愈
- **NSIS 双层探测修复**：`probe_nsis_exes` 只要存在 `app-*.7z` 就二次解包并**只用内层 exe**（内层为空则留空），排除 7z/卸载/更新器/vc_redist 等助手 exe，并**优先根级 exe**（滤掉 resources 下依赖）——修 `dsh` 把 7z 助手 `dsh-7za.exe` 当主程序导致建 shim 失败（实测该安装器现得到单候选 `DeepSeek Harness.exe`）
- **GPU 资产优先级**：`score_asset` 非 N 卡专用（**HIP/ROCm/Radeon**）**降一级（-4）**，通用 x64 包优先——优先级为 NVIDIA 通用(+8) > 指定 CUDA(+6) > 通用包(0) > 非 N 卡(-4)；降级≠排除，仅当上游只发非 N 卡包时才选中（修 `strata` 选中 `strata-windows-x64-hip.zip`；回归测试 `tools/test_guards.py`）
- **CLI / 裸二进制降级**：`score_asset` 名字含独立段 `cli`/`msvc`/`gnu` 的资产 **-20（低于 installer 档 -10）**，排到安装器之后——GUI 应用常同时发 CLI 包/裸二进制与安装器，前者不是桌面应用的替代品（修 `bdl` 曾选中 `bdl-cli-…zip`、`vtracer` 曾选中 `vtracer-x86_64-pc-windows-msvc.zip` 把 GUI 装成命令行工具）；降级≠排除，全 bucket 扫描仅 `moonup`（唯一候选）与 `beellama-cpp`（`bin` 字段，非资产名）命中，均无功能影响
- **源码包（拼音标记）降级**（2026-10-12）：`score_asset` 名字含独立段 `daima`/`yuanma` 的资产同样 **-20**（中文项目用拼音命名源码包，与 `-source`/`-src` 同义），**只降级不排除**——上游仅发源码包时仍兜底选中（与 `is_windows_asset` 对 `src`/`source` 的排除策略不同）。教训：`anclicker` 的 `AnClicker-v1.5.2-win-DaiMa.zip` 与 `AnClicker-v1.5.2-win.zip` 同为 5 分、平手后按列表顺序被选中；回归测试 `tools/test_guards.py` 6b 段
- **GitHub 下载镜像加速（2026-10-18 改为按速度选源）**：`download_to` 对 GitHub release 资产优先走镜像。**逐个候选测速**：在 `MYSCOOP_MIRROR_WINDOW`（默认 **3 秒**）内实测速度 ≥ `MYSCOOP_MIRROR_MIN_SPEED_MB`（默认 **1MB/s**）才采用并接着写完剩余字节；不达标 → **立即放弃该镜像**（断开、目标文件重写）→ 换下一个；**全部不达标/不可达 → 兜底直链**（原 URL、不测速）。测速与下载同连接（达标续写不浪费）；窗口自请求发出计时（含连接/首字节延迟）；测速阶段读超时收紧到 窗口+1s（防"连上但卡住"镜像拖满 timeout）。实测：`hk.gh-proxy.org` 测速 0.10–0.25MB/s 被判不达标 → 换源直链（~5MB/s）✓；阈值调 0 时第一个镜像即通过 ✓。**旧逻辑（已弃）**：只做 1KB range 探**可达**（8s 超时）→ 选中"第一个能连上"的镜像，哪怕它很慢。列表来源：环境变量 `MYSCOOP_GH_MIRRORS` > Scoop config.json 的 `aria2-mirrors`（与 download.ps1 补丁同一套）。**拼接方式仅支持一种**：镜像前缀 + 完整 `https://github.com/…` URL；git 克隆加速器（`gitclone.com` 等）不代理 release 路径（实测 404/500），勿加。2026-10-10 实测 31 项 → 去重 + 删 5 个死/类别不符镜像 → 24 项；测速工具 `tools/mirror_speed.py`（本地专用）
- **修"多架构 zip 清单下载两遍"（2026-10-18）**：`--add --dl` 的 zip 路径先由 `fill_bin_manifest` 下载探测，收尾时又调 `finalize_direct_manifest`；而 finalize **只认顶层 `hash`** 判断是否需要下载，多架构清单按设计**不写顶层 hash**（hash 在各架构块）→ finalize 判定"无 hash"→ **又下一遍**（实测 evanocr 178MB 下了两次）。修法：`finalize_direct_manifest` 新增 `assume_digest=None` 参数，4 个 zip 收尾调用点传入本次实测 digest → finalize 校验 `.dl_cache` 缓存包 hash 一致后**复用缓存、跳过下载**（新增分支只插在"下载段"内、**不改动 zip 探测/扁平化判定代码**，其余 4 个不传参的调用路径逐行不变）。实测：evanocr 改后输出 `[缓存] 使用已有压缩包…` + `[复用] 使用已下载的缓存包…（跳过重复下载）`，**全程无第二次 `[下载]`**，且 `[hash] 与 64bit 架构 hash 一致 (OK)`、bin/探测照常；单架构 `filee` 回归走原 `[跳过下载] 模板已含 hash` 分支、行为不变。
- **收录 evanocr（duyuanfu/evan-ocr 1.2.0，2026-10-18）**：截贴图 OCR 神器，`evan-v1.2.0-windows-x64.zip`（178MB，`bin=evan.exe`）。**资产匹配教训**：上游该 tag 只有 **x64 主程序** + 一个跨架构 **latex 插件包**（`evan-plugin-latex-ocr.zip`，156MB，文件名无平台标记）→ 脚本"generic 兜底填缺失架构"把**插件包塞进了 32bit/arm64**（等于"装 32bit 得到的是 latex 插件"）；已改回**单架构**（顶层 url/hash/bin/shortcuts，不写 architecture）。同类风险：多资产仓库里"非主程序的辅助包"被兜底进空缺架构——**收录后须核对各架构 url 是否都指向主程序**。
- **`download.ps1`（Scoop 端）同步测速换源（2026-10-18）**：`Get-GitHubMirrorUrl` 从"1KB range 探可达"改为**逐个候选测速**——系统 curl `-r 0-4194303`（最多 4MB，≥ 阈值×窗口）+ `--max-time $window` + `-w "%{http_code} %{speed_download}"`，**状态码 2xx/3xx 且速度 ≥ 1MB/s**（`MYSCOOP_MIRROR_MIN_SPEED_MB`，窗口 `MYSCOOP_MIRROR_WINDOW` 默认 3s）才返回该镜像；否则换下一个；**全部不达标兜底直链**。两个调用点（`Start-Download` 默认下载器 / aria2 urlstxt）共用同一函数，自动受益。**与脚本侧差异**：PS 侧测速与真实下载是两次独立请求（不能像 `download_to` 那样同连接续写），故最多重下 4MB。实测：hk 镜像 1.2s 下完 4MB（≈3.3MB/s）→ 达标采用 ✓；阈值设 0 → 首个镜像即返回 ✓；非 GitHub 链接不动 ✓。`patches\v0.5.3\`（冻结旧基线）保持不动。
- **镜像残缺导致 hash 校验失败（2026-10-18）**：用户 `scoop update` anclicker 1.6.7 报 `Hash check failed`（Expected `77f628c0…` / Actual `9eb42cd4…`），且下载显示 `(-1 B)`、**无进度条**。取证：清单 hash = **上游 GitHub digest 完全一致**（清单没错）；直链 `206` + `Content-Length 636608236`；镜像 `git.yylx.win` `200`（忽略 Range）、**无 Content-Length**、实际只给 **537,588,567 字节**（19.7MB/s×30s=590MB > 537MB，说明是**响应自然结束**而非超时截断，且两次独立下载同一残缺 hash）。**根因：该镜像缓存的文件本身残缺 + 不返回 Content-Length**（后者同时导致 scoop 无进度条）。修法：**坏镜像只「提示 + 换下一个」，不删镜像**（镜像可能自己修好；用户明确要求）——两侧同款护栏：`Get-GitHubMirrorUrl`（PS，`curl -sIL` 查头）与 `download_to`（Python，新增 `_mirror_probe_head`）在测速前先查 HEAD，① 不可达/非 2xx ② **无 `Content-Length`** → 打印 `[镜像] <域名> … → 换下一个` 并 `continue`。`git.yylx.win` **保留在 `aria2-mirrors` 里**（24 个）。实测：PS 侧列表 `[yylx, hk]` → 输出 `[镜像] https://git.yylx.win 未提供 Content-Length（无进度条、且可能残缺）→ 换下一个`，hk 测速不达标 → 兜底直链 ✓；Python 侧判据 `_mirror_probe_head`：yylx `ok=True cl=None`（跳过）/ hk `cl=636608236`（通过）/ 不存在域名 `ok=False`（跳过）✓。**判据速记：无 Content-Length = 无进度条 + 可能残缺**。
    **下载前提示所用镜像（2026-10-18）**：`Get-GitHubMirrorUrl` 选定后打印 `[镜像] 使用 hk.gh-proxy.org 加速下载（测速 5.87 MB/s）` —— 该输出发生在 `Start-Download`/aria2 调用之前，正好显示在**进度条上方**，用户一眼知道本次走哪个镜像；无可用镜像时打印 `[镜像] 无可用镜像，改用直链下载`；跳过提示统一为域名格式（实测：`invalid-mirror.example.com 未提供 Content-Length…` → `使用 hk.gh-proxy.org 加速下载（测速 37.06 MB/s）` ✓）。**两侧文案对齐（同日）**：`myscoop-update.py` 的 `download_to` 也改为同款四句 —— 使用提示 `[镜像] 使用 <域名> 加速下载（测速 N MB/s）`（原为 "测速 … → 使用 <完整URL>"）、新增"全部失败 → `[镜像] 无可用镜像，改用直链下载`"；未配镜像时不出任何 `[镜像]` 行。实测三场景：① 坏+好镜像 → 跳过坏 + 使用好 ✓ ② 只有坏镜像 → 跳过 + 改用直链 ✓ ③ 无镜像配置 → 无 `[镜像]` 行 ✓（小文件 63KB 在窗口内下完即视为达标）。
- **收录 egolite（ego lite AI Agent 浏览器，2026-10-20）**：Chromium 内核，可导入 Chrome 数据，让 Agent 在隔离 Space 做网页自动化。**官方无完整安装包**——官网只提供 13MB **Web 安装器**（运行后在线下载，且文件名带随机串），GitHub release 资产 `ego-browser-v2.1.0.zip` 仅 **226KB**（更新包，不是浏览器本体）。做法：把已安装目录 `C:\Program Files\Citro Labs\ego lite\Application` 打包（610MB → 7z **191MB**）→ 上传自托管 release **`vEgoLite`**（固定 tag、资产名含版本，遵循「一个 release 多版本资产」策略）→ 清单为 7z 便携：顶层 = `ego.exe`（4.3MB 启动器）+ `chrome_proxy.exe` + `chrome.VisualElementsManifest.xml` + `<Chromium 版本>\`（内含 chrome.dll 323MB 等），`bin=[[ego.exe, egolite]]`。**便携性验证**：复制到临时目录后 `ego.exe` 可独立启动（Chromium 日志正常）。**无 checkver**（没有固定下载源），升级需重新安装 → 重新打包 → 上传同一 release 并更新 version/url/hash。用户数据在 `%LOCALAPPDATA%\ego lite`（与官方安装版一致）。
- **新增 `sync-chrome-to-ego.bat` / `.ps1`（2026-10-20）**：Chrome → ego lite **单向**数据同步（书签 / Cookie / 历史 / 密码 / 表单 + `Local State` 解密密钥；**不复制 `Preferences`**，避免覆盖 ego 自身界面设置）。起因：便携版 Chrome **没有安装注册**，ego 自带的"导入 Chrome 数据"识别不到（Chrome 数据其实就在默认路径 `%LOCALAPPDATA%\Google\Chrome\User Data`）；**symlink 方案不可行**——① Chromium 保存文件是"临时文件 + rename"，会**替换链接本身**（每次存书签就断链）② `Cookies`/`History`/`Login Data` 是 SQLite，运行时加锁 + WAL，双进程共用会损坏。脚本能力：强制两个浏览器退出（`-Force` 可跳过，自动化用）、自动备份 ego 数据（保留最近 `-KeepBackups`，默认 3）、逐项复制并核对（源不存在则跳过）、支持多 profile。实测：进程检测拒绝 ✓；临时目录验证复制/备份/覆盖旧值 ✓；本机实际迁移成功 —— Cookie **951 条**、历史 **12,161 条**，SQLite `integrity_check=ok`；备份 `User Data.bak-20261020141214`。
    **账号书签的坑（2026-10-20 实测）**：用户 `chrome://bookmarks` 有书签，但同步脚本复制后 ego 里没有。取证：Chrome `Default\Bookmarks` 最后修改 **2026/10/2**（18 天未更新、1034 字节空结构），而 `Default\Sync Data` 的 `.ldb` 在 **2026/10/20 14:38** 仍活跃写入；`Local State` 里 `gaia_id` 存在（已登录账号）→ **书签是"账号书签"，只存在同步数据库、不写入本地 `Bookmarks` 文件**，文件级复制/本脚本**天然拿不到**。正确做法：Chrome `chrome://bookmarks` → ⋮ → **导出书签（HTML）** → ego 的 `ego://bookmarks` → **导入书签**。已在 README 的 sync 章节标注该限制。
    **书签护栏 + 覆盖事故（2026-10-20）**：用户先用 Chrome 导出 HTML → **ego 导入 1054 个书签**，随后跑 `sync-chrome-to-ego.bat` → 脚本把 Chrome 本地**空** `Bookmarks` 覆盖了过去，**导入的书签全丢**。救回：bat 运行前会自动备份 ego 数据（`%LOCALAPPDATA%\Citro Labs\ego\User Data.bak-<ts>`，保留最近 3 个）→ 最近的 `bak-20261020144733` 里含 1054 个书签（453KB），已复制回 `Default\Bookmarks` 恢复 ✓。**修法**：复制前先解析 Chrome `Bookmarks` 的书签数（`Get-BookmarkCount`），**为 0 则跳过并提示**（"可能是账号书签；请用 HTML 导出/导入"），只有确实有书签才覆盖 ego。实测两场景：空 → ego 书签保留 ✓；有 → 正常复制 ✓。**教训：任何"整文件覆盖"的迁移都必须先判断源是否为空/有效，不能盲目覆盖。**
    **扩展不可迁移（2026-10-20 实测）**：Chrome 有 22 个用户扩展。尝试复制 `Default\Extensions\*` + 替换 `Default\Secure Preferences`（扩展注册与 HMAC 都在此）→ **启动 ego 后扩展记录 31→3 条**（只剩 ego 自带 + Chromium PDF Viewer + IDM），即 **Chromium 的 HMAC 完整性校验不认跨浏览器配置**（密钥绑定浏览器/机器），无效条目被直接丢弃 → 已从 `User Data.bak-ext-20261020150540` **镜像回滚**。**结论：扩展配置不可移植（安全设计），只能重装** —— 在 ego 的扩展页逐个从 Chrome 网上应用店安装（已生成 22 个扩展的商店链接）；备选是开发者模式"加载已解压的扩展程序"（手动、无商店更新、ID 可能变）。可迁移的只有数据文件（书签/Cookie/历史/密码/表单）。
    **扩展迁移的可行路径（2026-10-20 实测成功）**：① 复制配置 ✗（HMAC 启用，`Secure Preferences` 被丢弃且扩展文件被删）；② `--load-extension=<22 个原始长路径>` ✗ **只成功 1 个**（路径含中文/空格/过长）；③ **成功方法**：把 22 个扩展复制到持久目录 `D:\scoop\persist\egolite-exts\<NN-名称>`（Scoop 卸载不删）→ 用 **junction** 建纯 ASCII 短路径 `D:\scoop\persist\egolite-ext\ext01..22`（`mklink /J`）→ **分批**（5 个 + 17 个）用 `ego.exe --disable-extensions-except=<批>,... --load-extension=<批>,...` 启动 → 扩展以 **location=8（COMMAND_LINE）** 写入 `Secure Preferences`。**⚠️ 这里曾误判**：只看配置文件就断言"持久化"，实际 **UI/正常启动（无参数）时并不加载**（用户反馈"重启就消失"才发现）。**最终方案（2026-10-20）**：由 **`sync-chrome-extensions.bat` 每次启动时拼接全部扩展路径并带 `--load-extension`**（开始菜单快捷方式也已写入参数）→ 点一次 bat 即完成全部 22 个加载 ✓；实测 `location=8: 22`、扩展页正常显示。另一条路是扩展页「加载未打包」（`location=4` 才真正持久），但文件对话框**一次只能选一个目录**、无法批量（已手动加载 6 个验证 `location=4` 有效）。IDM（loc=3）会自动恢复，UI 弹"已添加 IDM… 启用扩展程序"属正常。注意：扩展 ID 保留商店 ID；Chrome 更新扩展版本后跑一次 ps1 重新同步；`ego://extensions` 常驻"开发者模式扩展"提示条。
- **脚本合并为一键 + 安装自动启动（2026-10-20，用户实测通过）**：`sync-chrome-to-ego.bat` 整合原两个脚本，顺序执行 —— ①**数据同步**（书签/Cookie/历史/密码/表单，含自动备份 + 书签护栏）②**扩展同步**（复制到 `egolite-exts` + 重建 ASCII junction `egolite-ext\ext01..`）③**启动 ego 并加载全部扩展**（`--load-extension`）。**Chrome 运行中自动跳过数据同步**（文件锁）只做扩展 + 启动。旧 `sync-chrome-extensions.bat/.ps1` 已删除。`egolite.json` 新增 **`post_install: Start-Process "$dir\ego.exe"` → 安装后自动启动**（实测 scoop 卸载重装后 ego 进程自动拉起 ✓）。**bat 注释/输出全部英文** —— cmd 按 ANSI 解析 UTF-8 文件里的中文注释会导致 `'n' is not recognized`、乱码行被当命令（已修复）。
- **收录 uuyc（网易UU远程 4.43.1，2026-10-20）**：官方直链（网易 CDN）NSIS 安装包 → 7z 解包 + **拍平 `$_37_` 载荷** → `bin=GameViewer.exe`（29MB 主程序；`aria2c.exe` 等组件自动排除）；替换原「本地维护」表里的 4.30.1 旧条目（第三方表置顶）。**自动更新已实现（稳定版方案）**：① `checkver` 用官方 `dl-infos` 接口 `https://api.nrd.nie.163.com/api/v1/release/dl-infos?channel=gwqd`，正则取 **key=1（Windows）的稳定版本号**；② `url` 用**固定 CDN 直链**（无签名、无灰度）；③ `autoupdate.url` 走下载接口 `.../release/dl/1?channel=gwqd`（302 到安装包）。**坑**：下载接口在灰度发布期会**随机返回新旧两个版本**（实测 4.43.0/4.43.1 各半），所以版本判定必须用 dl-infos 的 key=1，不能用 302 Location。**工具同步增强**：`myscoop-update.py` 新增 **`checkver.script` 支持**（`_update_by_script`：运行 PowerShell 取版本、可配 regex 提取、版本变化后按 autoupdate 模板下载重算 hash），实测 uuyc 的 dry-run 正确（当前无更新 / 模拟 4.42.0 → 检测到 4.43.0）。
    **清理**：uuyc 改走第三方官方源后，删除旧自托管 release `v4.30.1`（名称「远程桌面 UU远程 4.30.1」，资产 `uuyc-4.30.1.exe`）及其标签（本地 + 远端均已删除）。
- **miaomi 改为 NSIS 解包便携（2026-10-23）**：原清单只下载 exe + `post_install` 启动安装器，需用户手动点。实测为 NSIS 打包的 Tauri 应用（`nsis_tauri_utils.dll`），7z 直接解包得到 **Clash Verge 套壳**（`clash-verge.exe` + `verge-mihomo.exe` + `resources/`）。改为 `pre_install` 解包并拍平到 `$dir` + `bin=clash-verge.exe` + 快捷方式，删除 `post_install`；`scoop install` 实测成功。做法沉淀为「模式 5a」。
- **收录 sdkm（0.5.2，2026-10-24）**：官方 zip release 内仅 `.sdkm\sdkm.exe`，`extract_dir=".sdkm"` 拍平后 `bin=sdkm.exe`；`post_install` 用 `Start-Process -Verb RunAs -Wait` 自动执行 **`sdkm init --force`**（`init` 必须管理员：写 HKLM 系统 PATH + 建符号链接；`--force` 用于跳过「非专用目录」交互确认，否则安装会卡在输入提示）；失败仅告警不中断安装。**`persist: "store"` 持久化已安装的 SDK**，升级不丢；config.toml 随版本重建。`post_install` 在 `persist_data` 之后执行，故 init 写入的 store 直接落在 persist 目录。**已知副作用**：init 会把当前版本目录写进系统 PATH，升级后残留旧路径（Scoop shim 已提供 sdkm 命令，可按需清理）。同目录残缺草稿 `sdkmate.json` 已删除。
- **netcatty 清单修正（1.1.86，2026-10-25）**：原清单直接把 `Netcatty-<ver>-portable-win-x64.exe` 当 `bin`/快捷方式 —— ①该 exe 是 **electron-builder 的 NSIS 自解压包装**（`$PLUGINSDIR\app-64.7z`，127MB），每次启动都向 temp 解压，慢且占空间；②文件名含版本号，`autoupdate` 升版后 `bin` 仍指向旧名 → shim 失效。改为 `pre_install` 双层解包（外层 NSIS → 内层 `app-64.7z`）拍平到 `$dir`，删除包装 exe，`bin`/快捷方式用稳定的 `Netcatty.exe`。**配置持久化**：上游 `electron/portableData.cjs` 检测到 **exe 同目录存在 `data`** 时把 `userData`/`sessionData` 都指过去 → `pre_install` 创建 `$dir\data` + `persist: "data"`，配置落在 `D:\scoop\persist\netcatty\data`。已在沙箱实测双层解包（Netcatty.exe + resources 齐全）并用 `portableData.cjs` 单元验证重定向返回 `userData/sessionData → <dir>\data`。旧数据仍在 `%APPDATA%\netcatty`，需手动迁移（退出程序后复制到 persist\data）。
- **amcfy-music「无法匹配」修复（1.2.15，2026-10-25）**：上游从 1.2.15 起**同时改了资产前缀和后缀**——`Amcfy.Music_1.2.11.10024-windows.zip` → `Amcfy.Music-Windows-amd64_1.2.15+10044.zip`。旧 autoupdate 模板 `Amcfy.Music_$version-windows.zip` 解析不到；前缀重选公共前缀只到 `amcfy.music`（11 字符，未过 12 字符 + 分隔符护栏），后缀重选公共后缀只有 `.zip`（未过 15 字符），故报「无法匹配」。修复：url/autoupdate 换成新命名，并保留**构建号 +10044 在模板里**（`..._$version+10044.zip`）——`match_asset` 的数字归一化（`[\d.]+`→VER，含 `+build` 段）可命中后续版本，`refresh_build_in_template` 会自动把模板构建号刷成新值（方案A，模板保活）。已用「1.2.14 + 旧构建号 10038」模拟带版本+构建号双漂移，实测正确升到 1.2.15 并把模板刷新为 +10044。zip 内单文件 `Amcfy Music-amd64_<ver>+<build>.exe` 仍被 `pre_install` 的 `Amcfy Music*.exe` 通配改名，无需调整。
- **静态直链「hash 相同但版本已变」的版本提升（uuyc 4.44.0，2026-10-26）**：uuyc 的下载接口是**静态 latest 直链**（`dl/1`，302 到当前安装包），上游把 API 版本号从 4.43.1 提到 4.44.0，但安装包字节完全相同（sha256 仍为 `4f1b86d7…`）。原逻辑对静态直链有「幽灵更新」护栏：hash 未变即不提升版本；结果每次检查都会重新下载 88MB 只为确认同一个 hash，永远无法收敛。新增**清单级开关 `checkver.hash_unchanged_bump: true`**：开启后，静态直链 hash 相同也照常提升版本（url/hash 保持不变）；未开启的清单（如 dsh）仍保留原护栏。已给 uuyc 开启并升到 4.44.0，第二次运行确认 0 更新、无下载。脚本两处静态分支（`_update_by_text` / `_update_by_script`）均已支持。
- **uuyc 便携版不可行 → 改 installer 模式（2026-10-21）**：解包版主程序 `GameViewer.exe` 启动即退出（exit -1）。诊断：缺 `GameViewerService` 服务（官方安装器 `sc create`，`binPath=...GameViewerService.exe --service`，LocalSystem 自动启动）、缺 `config/bin/plugins` 运行目录、虚拟驱动未安装（`DriverHelper <uuycinput|nevaudio> ready` 可补齐；补完后 PnP 设备 OK 但主程序仍 exit -1 → 服务/配置才是关键）。官方安装版启动正常（窗口 + Server/Healthd/Service 进程）。→ 清单改 **installer 模式**：`installer.args=["/S"]`（安装器**固定装到 `C:\Program Files\Netease\GameViewer`，忽略 /D**）+ `post_uninstall` 先停服务再调官方 `Uninstall.exe /S`。**实测**：`scoop install` 后服务 Running、程序正常；`scoop uninstall` **卸载干净** （服务 / 程序目录 / 驱动设备 UUYCInput+nevaudio / 用户数据目录均无残留）。**教训：带系统服务/内核驱动的软件不要用 7z 解包做便携版**（解包 ≠ 安装后的完整布局）。
- **SwitchHosts 无法检测更新（2026-10-21）**：用户此前用**本地清单文件**（`D:\scoop\workspace\switchhosts.json`）安装 → `scoop-install.json` 无 `bucket` 字段、`scoop list` 显示 `<auto-generated>`。Scoop 的 `scoop update <app>` **只对比安装时清单副本**（5.1.0），**不回退到 bucket**（5.1.1）→ 永远检测不到更新。修复：`scoop uninstall switchhosts` + `scoop install switchhosts`（走 myscoop bucket）→ `scoop-install.json` 变为 `"bucket": "myscoop"`、装上 5.1.1，`scoop status` 恢复正常。**教训：一律用 `scoop install <app>`（bucket 来源）安装；用本地 JSON 文件安装会脱离 bucket，之后无法自动检测更新。**
- **`checkver.tag_regex`（GitHub 分支可选 tag 过滤，首选）**：`{"github": …}` 再加 `tag_regex` → 在 releases 列表里按 tag 形态选 release（可含 prerelease），**捕获组即版本**（`^aivault-v([\d.]+)$` → `0.3.0`，自动去产品前缀）。覆盖三场景：多产品共仓 / tag 命名特殊或方案变更（`windows-v*`→`v*`）/ 跟 beta·rc（`^v([\d.]+(?:-(?:beta|rc)\.\d+)?)$`）。**仍走 GitHub 分支 → API digest 免下载**（实测 qingjian `0.1.4→0.1.5-beta.1`、updist `0.3.0→0.3.1` 均无 `[下载]` 行、hash 与上游 digest 一致）。已迁移 `updist`/`qingjian`；文本正则分支只在"包不在 GitHub Release"（如 dsh）时用
- **`find_duplicate_source` 增强**：也扫描 `checkver.url` 的 API 形式（归一 `/repos/` 段）——修"改用文本正则后重复来源检测失效"的副作用；`updist` 迁回 `checkver.github` 后该项也恢复
- **前缀重选 + tag_regex 资产守卫**（2026-10-12，修 CI 两个"无法匹配"）：① `tag_regex` 分支补齐**资产守卫**（最新匹配 tag 空资产 → 回退下一个匹配且有资产的 tag，与常规分支对称）；② 新增 `repick_by_prefix` **第三重匹配**——资产名含每版变化的非数字标记（构建 sha：`ui-938c2f1`→`ui-ae48ec0`）时数字归一化失效，按**公共前缀最长**重选并 `refresh_filename_in_template` 刷新模板文件名（护栏：同扩展名家族 + 前缀≥12 且止于 `-_./` + 唯一最优 + 架构一致）。实测：`kvninfer` sha 漂移自动重选 rtx40 资产 + 模板刷新 ✓；`anclicker` 改名（多候选平手/平台过滤）被安全拒绝 ✓
- **后缀骨架重选（`repick_by_suffix`，第四重，2026-10-15）**：上游**调整产品前缀段**（增删非版本标记，如 `cherry` 2.1.6 去 `-CN`）时前三重全失败——按**与旧名公共后缀最长**重选。护栏：同扩展名家族 + 公共后缀 ≥15 字符且首字符是分隔符（不截断词中）+ 唯一最优 + 架构一致；命中后 `refresh_filename_in_template` 刷模板。**模板刷新同步增强**："版本段 → `$version`"配对形态（`…CN-$version-…` → `…$version-…`），否则含具体版本的旧名在模板里找不到（cherry 首轮实测模板未刷新即此因）。实测：cherry.json 还原成"2.1.4 + `-CN` 模板"坏状态 → 跑更新自动修回，**与人工修正逐字一致**（`git diff` 空）；回归 `tools/test_guards.py` 6c 段（含平手/后缀过短/架构不一致拒绝）
- **解包类清单入口路径修复**（2026-10-15）：`sunpack`（Inno Setup + 嵌入式 Python）真实入口在 **`bin\sunpack.exe`**（根目录 `sunpack-runtime.exe` 是 21MB 的 Python 运行时，非入口），原清单写 `bin: "sunpack.exe"` → shim 失败（`Can't shim 'sunpack.exe': File doesn't exist`）；改 `bin\\sunpack.exe`（shortcuts 同步）后 `scoop install` shim 成功。教训：解包类（Inno/NSIS/Tauri）清单写 `bin` 前**先列解包目录（含子目录）确认入口真实路径**。另：上游 v1.1.8 只有 x64/arm64 两个 setup.exe（无便携包），清单选 x64 正确
- **根因与工具修复（同日）**：问题出在 `--dl` 的探测函数——`probe_installer_exes`（Inno 静默安装探测）与 `probe_nsis_exes`（7z 解包探测）都用 `p.name` **只取文件名**，子目录入口（`bin\sunpack.exe`）被写成顶级 `bin=sunpack.exe` → shim 失败。两处改为 **`str(p.relative_to(root))` 相对路径**（顶层即文件名，子目录形如 `bin\xxx.exe`；排序键同步改为"有无子目录 + 小写名"）。实跑 `--add https://github.com/Qinjingxue/Sunpack.git --name sunpack --dl --select "bin\sunpack.exe"` 验证：探测输出 `bin=bin\sunpack.exe`，重新生成的清单与手工修正**逐字一致**（`git diff` 空）
- **注册型 installer 模式不建 bin/shortcuts**（2026-10-15）：Inno + 注册型（输入法/驱动/右键菜单）自动采用 installer 模式（真安装）时**必须置 `skip_bin = True`**——安装后安装器自删、应用本体不在 `$dir`，写 bin 会让 scoop 建 shim 失败。教训：`msime`（水杉输入法）的 bin 被写成 `MetasequoiaIME_Setup_v0.10.1.exe`（安装器名）并被 merge 从旧清单保留 → `Can't shim …: File doesn't exist`。修复（`finalize_direct_manifest` 注册型分支加 `skip_bin = True`，走既有"清模板 + drop 阻止 merge 带回"机制）后重跑 `--add --dl`：产出无 bin/shortcuts（`[跳过] 0：不建立 bin/shortcuts`）✓
- **cherry 资产改名适配**（2026-10-15）：上游 2.1.6 起去掉资产名里的 `-CN` 段（`Cherry-Studio-CN-2.1.4-win-x64-portable.exe` → `Cherry-Studio-2.1.6-win-x64-portable.exe`），清单 autoupdate 模板同步去 `-CN` 并升到 2.1.6（hash 取 API digest）——dry-run 验证匹配成功（"共 0 个可更新"）。**repick_by_prefix 未介入是正确的**：`-win-x64-portable.exe` 与 `-win-x64-setup.exe` 的共同前缀平手（均止于 `Cherry-Studio-`），"唯一最优"护栏正确拒绝——命名结构变化属人工确认场景（同 anclicker 改名案例）
- **清单修复**：**`kvllama` → `kvninfer`**（上游拆双产品线：llamacpp 线已无 sm89 构建、v0.17.0 空 release；改跟 ninfer 线 `tag_regex ^v([\d.]+-ninfer-rc\d+)$` + rtx40-sm89 资产 + `pre_install` 拍平 sha 顶层目录 + `bin=workers/ninfer/ninfer-kvmem-server.exe`；notes 注明 .ninfer 模型需另备、路径必须纯英文）。**`anclicker`**：上游 v1.4.0 起资产改名 `-windows-x64.zip`→`-Portable.zip`（Squirrel 便携布局：根 `An Clicker.exe` 启动器 + `current/` 本体），清单改 url/hash/bin（A/B 实测旧命名无法匹配、新命名正确更新）。**`anclicker` 1.6.3 布局再变**（2026-10-17）：上游弃 Squirrel 壳，zip 根变为 `AnClicker/` 子目录直装（另有 `旧版数据迁移工具/`（仅 .cmd/.txt，无需 shim）、`平台使用说明.md`、`BUILD-MANIFEST.json`），入口 = `AnClicker\AnClicker.exe`（8.4MB）→ 旧 `bin: "An Clicker.exe"` 报 `Can't shim 'An Clicker.exe': File doesn't exist`（`scoop update` 自动升级到 1.6.3 时触发）；改 `bin` + `shortcuts` 为 `AnClicker\AnClicker.exe` 后 `scoop uninstall`/`install` 实测成功（`anclicker.exe` → `current\AnClicker\AnClicker.exe`，`Get-Command anclicker` 正常）。注：`scoop reset` **不会**应用新清单（用的是安装时副本），必须重装
- **输入法类清单：装完即可用、且绝不动别人的输入法（`qingjian` 青简，2026-10-17）**：TSF 输入法安装器只做**系统级注册**——`HKLM\SOFTWARE\Microsoft\CTF\TIP\{4FDCA82D-E923-49BF-9E75-BB906B93B8BB}`（`Enable=1`）+ `HKLM\SOFTWARE\Classes\CLSID\{…}\InprocServer32` → `D:\scoop\apps\qingjian\<ver>\qingjian_tsf-<ver>.dll`；但**输入法登记是每用户的**（TSF 走 `HKCU\Control Panel\International\User Profile\<语言>`，IMM32 走 `HKCU\Keyboard Layout\Preload`），安装器没把它加进去，而 `ctfmon`（TSF 宿主）**只在登录时枚举一次** → 装完语言栏里没有「青简」、打不出字，**必须重启**。
    **⚠️ 事故教训：登记必须用 `InstallLayoutOrTip`（增量），绝不能用 `Set-WinUserLanguageList`（全量覆盖）**——首轮修复用了 `Get-/Set-WinUserLanguageList -Force`，它按 WinRT 语言列表**重写整个用户输入法配置**，把**不在该列表里的输入法一并清除**：用户的 **zhiyuime 知语输入法**（IMM32 型，`HKCU\Keyboard Layout\Preload` 的 `E0200804`，另有 `User Profile\zh-Hans` 键）当场从语言栏消失。正确写法（`post_install`）：`Add-Type` P/Invoke `input.dll` 的 `InstallLayoutOrTip('0804:{CLSID}{PROFILE}', 0)`（**只添加、幂等**，实测调用后 `Preload` 未被动过），再重启 ctfmon（`Stop-Process -Name ctfmon -Force` + `Start-Process "$env:SystemRoot\System32\ctfmon.exe"`）强制重新枚举。
    **恢复（关键：必须走 TSF 登记，改 Preload 无效）**：被误删的输入法要用 `InstallLayoutOrTip('0804:{其CLSID}{其PROFILE}', 0)` 登记，**不要手工改 `HKCU\Keyboard Layout\Preload`**——Preload 只是兼容层，系统以 `User Profile`（TSF）为准会把它覆盖回去（实测：手工补回 zhiyuime 的 `E0200804` 后重启 ctfmon 即被抹掉，用户仍找不到）；用 `InstallLayoutOrTip` 登记 zhiyuime 的 tag `{94F5F388-9732-439E-A73F-EBC4E6F4A64B}{A549BE94-7073-440D-B293-ACF8820A527B}` 后，系统**自动同步** Preload（出现 `2 = e0200804`）且 ctfmon 重启后仍保留 ✓。**zhiyuime.json 已同步补 `post_install`**（与 qingjian 同法），避免今后更新后再次消失。取证：`reg query "HKLM\SOFTWARE\Microsoft\CTF\TIP" /s /f "知语输入法" /d`（得 CLSID `{94F5F388-9732-439E-A73F-EBC4E6F4A64B}` + PROFILE `{A549BE94-7073-440D-B293-ACF8820A527B}`）、`reg query "HKCU\Keyboard Layout\Preload"`、`Get-WinUserLanguageList`
    **共存与清理保证（2026-10-17 补，回答"两输入法会不会互相冲突"）**：两清单的 `post_uninstall` 均已补齐 —— ① **先停 ctfmon**（释放 IME/DLL 占用，否则卸载器删文件失败）② 枚举 `HKCU\Control Panel\International\User Profile` **各语言子键**定向 `Remove-ItemProperty` **自己的 tag**（绝不碰对方）③ 跑卸载器 ④ 重启 ctfmon。登记用**增量** `InstallLayoutOrTip`、清理只删**自己**那一项 ⇒ 两输入法的**安装 / 升级 / 卸载任意组合互不干扰**（升级路径由 scoop 先跑 post_uninstall 覆盖；ctfmon 重启幂等、共享操作无害）。**工具**：`myscoop-update.py --ime-hooks [关键词]` 扫描本机已注册的 TSF 输入法并输出**可直接粘贴**的登记/清理钩子（实测输出与两清单现有内容**逐字一致**；无关键词=摘要列表，带关键词=完整钩子）。边界：tag 是硬编码（上游改 CLSID 则失效但不破坏，用 `--ime-hooks` 一键重生成）。
    **收录自动化（2026-10-17 追加）**：`--add --dl` 判定 IME 类时**自动写入** `post_install`/`post_uninstall` 钩子（不再需要手工粘贴）—— tag 两条来源：① **Inno 探测安装回滚前**读注册表抓取（`InprocServer32` 指向本次临时安装目录者即本次注册，`_capture_probe_ime_tags`）；② 自管理式/NSIS（探测不真装）按 app 名匹配本机已注册项（`find_ime_tip_for_app`）。两级都拿不到 → 打印提示（装一次后跑 `--ime-hooks <关键词>`）。**非 IME 清单不受影响**（关键词未命中直接 None）。单测：qingjian/zhiyuime 命中正确 tag、cherry/sunpack 返回 None（不误加）、未装过的 IME 返回 None、捕获逻辑用本机青简 DLL 路径模拟探测目录成功抓到 tag；`--check` 与 `--ime-hooks` 回归正常。**未做**：Inno 分支"回滚前抓取"的端到端实测（实测会真装/卸一个输入法，可能影响本机已装那套的系统级注册）。
    **卸载卡死修复 + pre_uninstall（2026-10-17 实测驱动）**：用户 `scoop uninstall qingjian` 报两连击——① `qingjian-server` 在跑 → scoop 进程检查中止；② 杀掉后 `Couldn't remove 'D:\scoop\apps\qingjian\0.2.1'; it may be in use.`（**TSF DLL 被锁**）→ 卸载中止、`post_uninstall` 不执行、`scoop` 状态变 `Install failed`。根因：**清理钩子放在了 `post_uninstall`（第104行，删目录之后）**，而 scoop 顺序是 `pre_uninstall`(64) → 进程检查(67) → 卸载器(79) → `Remove-Item $dir`(96) → post(104)。修法：两清单改为 **`pre_uninstall`（16 条）**——停 ctfmon → 杀 `$dir`/`$persist_dir` 进程 → 卸载器三级回退 → 删自己的 tag → `Remove-Item $dir`，**失败则 `Move-Item` 到 `$persist_dir\<app>.busy-<ts>`**（实测 `Remove-Item` 因锁失败但同卷 `Move-Item` 成功；锁**不在** `$dir` 进程里——`Get-Process` 查无仍删不掉，锁在已加载该 IME DLL 的其他进程）；`post_uninstall` 只留"重启 ctfmon"。**zhiyuime 同样残留**（用户手动卸载后：空 `LanguageProfile\0x00000804` 键 + `User Profile` 悬空 tag），已一并清理 + 补 `pre_uninstall`。`--ime-hooks`/清单**逐字一致**校验通过（16 条 pre_uninstall）；残留清理：删 HKCU tag、删 `CTF\TIP\{CLSID}` 残留键、`apps\<app>` 空目录删除以重置 `Install failed`（persist 的 `.busy-*` 因锁残留，重启后可删）。

## Scoop 库补丁与版本分发（symlink.bat）

- **三件套部署（软链接 + 拷贝混合）**：`manifest.ps1`（bucketlist 桶优先级）+ `download.ps1`（GitHub 镜像加速）以**软链接**部署到 `D:\scoop\apps\scoop\current\lib\`；`config.json`（数据）以**镜像拷贝**部署到 `~\.config\scoop\`——原因：Scoop 自身会重写 config.json（`scoop config` 写入、更新时写 `last_update`），会把软链接删掉重建为普通文件 → 链接失效；拷贝则每次运行 symlink.bat 重新同步为仓库版本（源为权威）。`symlink.bat`（需管理员）分三段：①库文件软链接 ②config.json 镜像拷贝 ③仓库 .bat → shims 链接；Scoop 自更新重建 current 后需重跑一次。
- **多基线版本分发（数据驱动）**：Scoop v0.6.0 大改 `manifest.ps1`——`Get-Manifest` 的桶遍历抽到新函数 `Find-AppBucket`（`$buckets` 变量消失），旧补丁直接失效；`download.ps1` 的镜像补丁 3 处插入点未变（仅需重挂到新基线）。现维护：**仓库根 = 最新基线**（版本号记录在 `patches\baseline.txt`），**`patches\<版本>\` = 该版本冻结补丁**（现有 `patches\v0.5.3`）。
- **分发逻辑**：`git describe --tags --abbrev=0` 取 Scoop 版本 → 版本==基线 → 根补丁；`patches\<版本>\` 存在 → 专用补丁；否则 → 根补丁 + 警告（Scoop 比补丁新）；git 不可用/无标签 → 根 + 警告。实测四分支：v0.6.0→根、v0.5.3→专用、v0.9.9→根+警告、无 git→根+警告（沙盒脚本 + 假 tag 仓库）。**已废弃特征嗅探判据**（`Get-PEMachine` / 更早的 `buckets.ps1`）——判据函数每版本都要重新研究，且 `buckets.ps1` 在 v0.5.3 也存在曾致误判；版本号匹配无需研究。
- **Scoop 大版本更新维护三步（symlink.bat 零改动）**：① 根补丁两个文件复制到 `patches\<旧基线>\` 冻结 ② 用新官方文件重建根补丁 ③ 改 `patches\baseline.txt` 为新版本号。
- **编码**：补丁 ps1 = UTF-8 **带 BOM** + CRLF（PS 5.1 无 BOM 按 GBK 读，中文注释乱码）；`symlink.bat` = UTF-8 **无 BOM** + CRLF + 开头 `chcp 65001`（bat 加 BOM 会使首行 `@echo off` 失效）。
- **验证方法**：功能复验 `Find-AppBucket cc-switch` → 选中 myscoop/4.0.8（bucketlist 生效，无补丁时首个是 extras）、`Get-GitHubMirrorUrl` → 返回镜像 URL；分发分支用沙盒脚本（git 路径指向假 tag 仓库、目标路径替换为临时目录，不触碰真实 Scoop）。

- **收录 MiniDock 2.0.0（2026-10-28）**：极简 Windows dock 栏，官方单 exe release（`MiniDock.exe`，bin + 快捷方式，checkver/autoupdate）。**注意 v2.0.0 是 prerelease**：`checkver.github` 取最新稳定版会落到 tag `MiniDock`（release 名 v1.3.0），实测 dry-run 会把 version 改成 `MiniDock`；已改为 `checkver.url` 指向 `releases` 列表 + regex `"tag_name":\s*"v([\d.]+)"`（取最新 vX.Y.Z，含 prerelease），`autoupdate` 仍用 `v$version`。dry-run 确认 0 更新；hash 与上游 digest 一致（c4f175…）。**（2026-10-28 晚：该 v2.0.0 prerelease 已被作者撤下，清单已更新至稳定版 1.4.0，见下）**

- **MiniDock 更新至 1.4.0（2026-10-28）**：作者发布稳定版 v1.4.0（tag `v1.4.0`），并撤下先前的 v2.0.0 prerelease；清单同步 version/url/hash（`9971db46…`），checkver 的 `releases` 列表 regex 现在自然取 1.4.0。实测 `scoop download minidock` hash 通过。

- **收录 INPHIC HUB 1.0.1.24（2026-10-28）**：Inno Setup 安装器（安装器仅复制文件/建快捷方式，无服务或驱动安装）解包组装便携 7z（`INPHIC.exe` + DLL + Data + pic）；自托管 release `v1.0.1.24-inphic`，资产 `inphic-1.0.1.24-portable.7z`；实测解包后直接启动正常。配置位于程序 `Data` 目录（`CONFIG.ini` + `ms_1..10\pro.data`），已加 `persist: "Data"`（落到 `D:\scoop\persist\inphic\Data`，升级不丢）。

- **收录 MiHome-Windows 0.4.0（2026-10-28）**：米家设备 Windows 桌面控制端（基于 mijiaAPI 的图形界面，扫码登录后本地查看/控制设备）；官方 portable zip release，`extract_dir=MiHome-Windows`，`bin=MiHome-Windows.exe` + 快捷方式；hash 与上游 digest 一致（7c2c38…）。

- **2345pic 增加 post_install 关联注册（2026-10-29）**：安装后自动执行 `2345PicLoader.exe -installReg`（仅 HKCU，无需管理员；实测退出 0、无推广子进程），注册 95 种图片格式 ProgID，并把 .jpg 默认关联到 `2345PicViewer.exe`；其它格式受 Windows 10/11 限制需手动在“默认应用 → 按文件类型”选择（notes 已说明）。用户配置在 `%APPDATA%\2345Pic`，Scoop 升级/重装不丢，无需 persist。

- **覆盖 extras 的 inno-setup 7.1.1（2026-10-29）**：innounp 2.71.2 / innoextract 1.9 均不支持 Inno Setup 7.x 解包（innounp 报 "setup files corrupted"）；myscoop 新增同名清单覆盖 extras，改用 installer 静默安装（`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /NOICONS /DIR=$dir`），`post_uninstall` 调用 unins000.exe 清理。实测安装成功：ISCC/ISSigTool shim + ISIDE 快捷方式正常，`scoop list` 来源为 myscoop。

- **收录 BrimDeck 1.2.2（2026-10-29）**：Windows 11 灵动岛（AI 编程工具额度/用量、音乐控制等）；官方多架构 release，x64 用 portable zip（extract_dir=BrimDeck），32bit/arm64 用 Setup.exe；bin=BrimDeck.exe + 快捷方式；用户已实测。

- **wechat 改为第三方官方（2026-10-30）**：复制 extras 的 4.2.0.9 清单到 myscoop（checkver 指向 cscnk52/wechat-windows-versions）；删除旧自托管 release `v4.1.11-wechat`（含资产与标签）；修复 installer 的 `InstallPath` 写法（`New-Item`→`New-ItemProperty`）与 uninstaller 缺少 `-ErrorAction SilentlyContinue`（旧版卸载时微信自己的卸载器已删 Wexin 键，Scoop 再删属性报路径不存在）；README 从本地表迁移到第三方表（本地 87→86，第三方 68→69，总数 155 不变）。

- **收录 EditHere 0.12.3（2026-10-30）**：截图/标注并直接让 AI 调整布局；官方仅提供 Windows x64 zip，原清单把 32bit/arm64 映射到 `EditHere-web-agent.zip`（纯文档包，无 exe），已改为仅 64bit；`bin=EditHere.exe`，hash `d15e4b0c…`；实测 `scoop download edithere` hash 通过。

- **收录 DashBeam 0.7.2（2026-10-31）**：近距离/跨网络文件分享工具；官方多架构 portable zip（x64 用 `extract_dir=DashBeam`，arm64 由 `pre_install` 拍平），`bin=DashBeam.exe` + 快捷方式；用户已实测。

- **收录 XL Translator 10.4.0（2026-10-31）**：大模型文档翻译工具（Excel / Word / PDF / CAD，双语对照 + 翻译记忆库）；官方 Windows x64 NSIS 安装器，`pre_install` 7z 解包拍平，`bin=translator.exe` + 快捷方式；hash `39a2b5…` 与上游 digest 一致。

- **更新脚本资产匹配修复（2026-10-31）**：① `match_asset`/`handle_build_drift` 等未剥离 `#/rename` 片段，导致 wechat 4.2.0.12 被判“无匹配资产”、更新后又丢失 `#/dl.7z` 与 autoupdate；新增 `url_filename_clean`（去 #/? 再解码）与 `_with_fragment`（回写真实 URL 时保留片段）。② inno-setup 的 checkver 原为 GitHub API 全 URL + jsonpath，脚本报“无法解析 repo 地址”，改为 `checkver.url` + regex。③ minidock 上游资产改名 `MiniDock_v1.6.0.exe`，清单更新并加 pre_install 改名为稳定 `MiniDock.exe`（hash/改名实测通过）。④ kvninfer 上游改为 KVMem/NInfer 统一包（v0.19.1，`kvmem-v0.19.1-windows-x64-nvidia-40-unified.zip`），清单切到稳定版，bin 仍为 `workers/ninfer/ninfer-kvmem-server.exe`。⑤ wechat 更新至 4.2.0.12（保留 #/dl.7z 与 autoupdate）。

- **winsdk 优化（2026-11-02）**：原清单只下载 `windowsappruntimeinstall-x64.exe`，无 `post_install`，装完需手动双击；已补 `post_install` 自动执行 `--quiet` 静默安装（实测非管理员 exit 0），并补全 description/homepage/license/notes。`scoop uninstall + install` 实测 post_install 正常。注意：`windowsappruntime.json`（本地维护）与 winsdk 指向同一运行时，存在重复收录。

- **winsdk 升至 2.6.4 + 移除重复 windowsappruntime（2026-11-02）**：winsdk 更新到 2.6.4（hash `9bf9c28b…`），checkver 改为 GitHub API tag + regex，autoupdate 用 `$majorVersion.$minorVersion/$version` 生成 aka.ms 路径，支持 `scoop install winsdk@2.4.0 / @2.6.4` 指定版本；删除本地 `windowsappruntime.json` 与自托管 release `v2.4.0`（同一运行时重复收录）。`myscoop-update.py` 新增 `$majorVersion/$minorVersion/$patchVersion/$underscoreVersion/$cleanVersion` 替换。

- **magpie 改名 magpiee（2026-11-03）**：原实验 fork 清单 `magpie.json` → `magpiee.json`，避免与后续要加入的另一个 Magpie 项目同名冲突；description/快捷键改为 Magpiee（主程序仍为 `Magpie.exe`），README 安装命令 `scoop install magpiee` 同步。计数不变（157/72/85）。

- **收录 Magpie（yetone/magpie）0.1.2738（2026-11-03）**：AI 模型路由/切换工具（Codex 用 DeepSeek、Claude Code 用 Kimi 等）；多架构官方 release（amd64/arm64），补上 arm64 hash，`pre_install` 统一改名为 `magpie.exe`，bin/快捷方式指向它。与已有的 `magpiee`（SAOG0721/Magpie 游戏缩放实验 fork）是两个不同项目。

- **magpiee shim 改名（2026-11-03）**：magpiee 与 yetone/magpie 的 bin 都是 `Magpie.exe`/`magpie.exe`，Windows 不区分大小写 → 同一个 `magpie.exe` shim 互相覆盖。magpiee 改为 `bin: [["Magpie.exe","magpiee"]]`（Scoop 自动补 .exe），重装后 shim `magpiee.exe` 指向 magpiee，`magpie.exe` 指向 yetone/magpie，互不冲突。

- **收录 Rust-Frp 0.7.4（2026-11-04）**：Rust 版 FRP（兼容 Go 原版 frp），官方 zip 内含 `frpc.exe` / `frps.exe` / 示例 toml；清单 `bin=frpc.exe` + 快捷方式，hash 校验通过。

- **rustfrp shim 改名 rustfrpc.exe（2026-11-04）**：rustfrp 的 `frpc.exe` 与 frp 包的 `frpc` shim 同名（覆盖警告）；清单改为 `bin: [["frpc.exe","rustfrpc"]]`，重装后 `rustfrpc.exe → rustfrp`，并 `scoop reset frp` 恢复 `frpc.exe → frp`。README 同步。

- **rustfrp 配置照搬 frp 方式（2026-11-04）**：`persist = ["frpc.toml","frps.toml"]`，安装时把包内示例配置直接持久化到 `D:\scoop\persist
ustfrp`，不再生成 `client.toml`，也不复制/共用 frp 的配置。`bin` 为 `rustfrpc`/`rustfrps`（避免与 frp 的 `frpc`/`frps` shim 冲突）；实测重装后两个配置均 Persisting，`rustfrpc verify -c frpc.toml` 通过。

- **修 winsdk 2.6.5 hash 校验失败（2026-11-05）**：清单顶层 `url` 写成了字面量 `$majorVersion.$minorVersion` —— Scoop **下载阶段不替换这两个变量**（只有 autoupdate 重写清单时才替换），真正请求 aka.ms 得到的是 HTML 错误页（实测 14870 字节、首字节 `<!doctype`，sha256 `487ba831…` 与报错 Actual 一致）→ 必然 hash 失败。修复：顶层 `url` 改为具体地址 `https://aka.ms/windowsappsdk/2.6/2.6.5/windowsappruntimeinstall-x64.exe`，`hash` 改为实测 `908e9a8e…`（该地址下到 PE32+ 安装包约 125MB，两次下载哈希一致；上游 GitHub release v2.6.5 无资产，只能走 aka.ms）。`autoupdate` 保留 `$majorVersion.$minorVersion/$version` 模板，下次版本变化时由工具替换生成具体地址。

- **收录 Oink 0.3.2（2026-11-05）**：跨 Mac/PC 的键鼠、触控板、剪贴板、拖放与音频共享工具；官方仅提供 Windows x64 MSI（`Oink-0.3.2-93-windows-x64.msi`），清单按 MSI 手动安装模式：`pre_install` 从 Scoop 缓存复制原始 MSI，`post_install` 启动安装向导、用户自选目录；hash 与上游 API digest 一致（`c7d240…`）。README 第三方表置顶并全表重编号（1..75），计数 159→160、第三方 74→75（本地 85 不变）。

- **收录 LibreDWG 0.14.8829（2026-11-05）**：GNU LibreDWG —— 免费开源的 DWG 文件读写 C 库（GPL-3.0），附带 dwgread / dwg2dxf / dxf2dwg / dwggrep / dwglayers 等命令行工具。上游同时发布稳定版 0.14 与 nightly（0.14.NNNN，prerelease），清单跟 nightly，多架构 zip（win32/win64，arm64 沿用 win32）。本次仅补充 `bin`（11 个根目录 CLI：dwg2dxf / dwg2SVG / dwgbmp / dwggrep / dwglayers / dwgread / dwgrewrite / dwgwrite / dxf2dwg / dxfread / dxfwrite），未改动 checkver/architecture/hash。README 第三方表置顶并全表重编号（1..76），计数 160→161、第三方 75→76（本地 85 不变）。**注意**：checkver 仍是 `github` latest（只返回稳定版 0.14），后续 `--all` 存在把 nightly 降级为 0.14 的风险，待确认是否改为 `tag_regex ^(\d+\.\d+\.\d+)$`。

- **收录 NOIR 0.2.6（2026-11-05）**：手机隐私审计工具（桌面端）：用 adb 扫描 Android 应用的权限、上报端点与数据流向，并给出可回滚的处置；官方 Windows portable zip，包内顶层目录 `NOIR`，`bin`/`shortcuts` 指向 `NOIR/NOIR.exe`（用户已验证）。README 第三方表置顶并全表重编号（1..77），计数 161→162、第三方 76→77（本地 85 不变）。

- **bandizip6 改为自托管便携包 + 自动注册右键菜单（2026-11-05）**：原清单为模式 6（下载安装器 exe + post_install 启动，需手动点安装）。改为从已安装的 6.18 Build 26084 目录打包 7z（`config.ini` 设 `is_portable=1`，冒烟测试可独立启动），上传到既有 release `v6.18`（资产 `Bandizip-6.18-portable.7z`，sha256 `06dec976…`，已核对 GitHub digest 一致）。清单改为：`bin`=Bandizip.exe/bc.exe、shortcuts、`persist=config.ini`；`post_install` 按《Bandizip右键菜单注册说明》对 `bdzshl64.dll`/`bdzshl32.dll` 执行 regsvr32 注册右键菜单（HKLM，需管理员权限）；`pre_uninstall` 反注册，并先核对 `InprocServer32` 是否指向本版本目录，避免升级「装新→卸旧」时误删新版本刚写的注册项。README 增补「模式 5c」说明、模式 6 示例改用 idm；计数不变（162/77/85）。

- **bandizip6 右键菜单“看似未注册”排查（2026-11-05）**：用户重装后按文档查 HKLM 为空，误以为未注册。实测：Bandizip 6.18 的 `bdzshl64/32.dll` 经 `regsvr32` 是**按用户写入 HKCU**（64 位 `HKCU\Software\Classes\CLSID\{5B69…}\InprocServer32`、32 位 `HKCU\Software\Classes\WOW6432Node\CLSID\...`），挂载点在 `HKCU\Software\Classes\*\shellex\ContextMenuHandlers\AABdzCtx`（另有 Directory/Drive），CLSID 可正常 CoCreate；HKLM 始终为空——文档里 HKLM 那份是安装器用别的机制写的。结论：HKCU 注册有效且**不影响其他 Windows 用户**；Win11 旧式扩展需在右键 →“显示更多选项”查看。**修正清单 bug**：`pre_uninstall` 原先核对 HKLM（永远为空 → 卸载不反注册），已改为核对 HKCU（含 WOW6432Node）；notes / README 模式 5c / SKILL 规则 25 同步更正。便携包 `config.ini` 经检查不含任何本机路径/用户名，注册项为安装时按本机 `$dir` 生成、不随包分发。

- **bandizip6 右键菜单彻底修复：提权 Explorer 只认 HKLM + 中文语言（2026-11-05）**：用户重装后 HKCU 注册项齐全但菜单仍不出现。定位：本机 UAC 关闭（EnableLUA=0），**Explorer 提权运行，只加载 HKLM 注册的 Shell 扩展**；而 Bandizip 6.18 的 `regsvr32` 只写 HKCU。做法：post_install 在 regsvr32 后用 `reg copy` 把 CLSID 与 6 个挂载点（`*` / `Directory` / `Directory\Background` / `Drive` 的 ContextMenuHandlers + Directory/Drive 的 DragDropHandlers）同步到 HKLM（需管理员；**全机器范围**）；pre_uninstall 核对 HKCU/HKLM 的 `InprocServer32` 指向本版本后再反注册 / `reg delete`。语言：Shell 扩展读 `config.ini` 的 `default_language`（为空→英文回退），post_install 若为空则设为 `SimpChinese`，实测菜单变中文。README 模式 5c / SKILL 规则 25 同步。

- **bandizip6 增加“基础文件关联”（2026-11-05）**：按用户要求，安装时为常用压缩格式（zip/zipx/7z/rar/tar/gz/tgz/bz2/tbz/tbz2/xz/txz/lzh/lha/alz/egg/cab）建立 ProgID `Bandizip.<ext>`（`shell\open\command` → `"$dir\Bandizip.exe" "%1"`）、设置 `.ext` 默认值、写入 `OpenWithProgids`，并注册 `HKCU\Software\Bandizip\Capabilities\FileAssociations` + `RegisteredApplications`，使 Bandizip 出现在“默认应用/打开方式”；pre_uninstall 清理（按 ApplicationIcon 路径守卫）。实测：**.zip/.rar（已有 UserChoice）直接绑定 Bandizip**；**`.7z`/`.tar` 等无 UserChoice 的扩展名仍返回 `OpenWith.exe`（首次打开弹选择框）**——Win10/11 的 UserChoice 保护，无法在不绕过它的前提下静默改默认；选一次 Bandizip 后即固定。`OpenWithProgids` 必须写成**值**（REG_SZ 空值），写成子键无效（踩过）。

- **bandizip6 卸载卡死 + regsvr32 异步 bug 修复（2026-11-05）**：用户 `scoop uninstall` 报 `Couldn't remove '...6.18'; it may be in use`（`bdzshl64.dll` 被 Explorer 加载），随后重装 `Can't shim 'Bandizip.exe': File doesn't exist`。两处根因：① **`regsvr32` 是 GUI 程序，PowerShell 不等待** → post_install 里随后的 `reg copy HKCU→HKLM` 抢跑，HKLM 始终为空（提权 Explorer 下右键菜单失效）；改为 `Start-Process -Wait`（含 32 位与 `/u` 反注册）。② 卸载时 Explorer 仍加载 DLL → Scoop 的 `Remove-Item $dir` 失败；pre_uninstall 末尾加兜底：先 `Remove-Item $dir`，失败则 `Move-Item` 改名到 `$dir.busy-<时间戳>`（同卷重命名绕过文件锁）。实测完整「卸载 → 重装」：卸载干净无报错、重装后 HKLM CLSID/handler、HKCU 关联、中文均正确。遗留 `apps\bandizip6.busy-*`（含被锁 DLL）可重启 Explorer/系统后删除。

- **bandizip6 遗留锁文件自动清理（2026-11-05）**：参考 `zhiyuime.json` 的处理方式——`pre_uninstall` 删不掉目录时改为移动到 `$persist_dir\bandizip6.busy-<时间戳>`；新增 **`pre_install`** 自动清理 `$persist_dir` 与 `apps`（旧位置）下的 `bandizip6.busy-*`。Explorer 重启/系统重启后文件锁释放，下次安装即自动删除，无需手动清理。

- **bandizip6 / zhiyuime 卸载改为“条件重启 Explorer”（2026-11-05）**：`pre_uninstall` 先直接 `Remove-Item $dir`；**只有删除失败（DLL / TSF 输入法 DLL 被进程加载锁住）才** `Stop-Process explorer` → 重新拉起 → 等待 → 重试删除；仍失败再 `Move-Item` 改名到 persist 的 `*.busy-<时间戳>`（bandizip6 还会在 `pre_install` 清理遗留 busy）。这样平时卸载不打扰，只有锁住时才重启资源管理器（会关闭已打开的文件夹窗口，系统自动重建）。两清单的 `pre_uninstall` 语法校验与 `--check` 均通过。

- **修复 minidock / dsh 远端更新报错（2026-11-05）**：① **minidock 1.7.0**：上游把资产名从 `MiniDock_v1.7.0.exe` 改成 **`MiniDock.exe`**（去掉版本号），而清单 `autoupdate` 仍是 `MiniDock_v$version.exe`；且 `checkver` 用 `url+regex`（文本正则分支，**不做资产匹配**），于是把版本代进旧模板 → 404。修复：升到 1.7.0（url/hash 对应 `MiniDock.exe`，sha256 `6a1c53c6…`），`autoupdate` 改为 `.../v$version/MiniDock.exe`，`checkver` 改为 **`github` + `tag_regex ^v([\d.]+)$`**（走 GitHub 分支，带资产匹配与 API digest，未来再改名也不会 404；`pre_install` 仅在文件名不同时改名，避免同名 Rename 报错）。dry-run 确认 0 更新。② **dsh**：报 `Connection reset by peer` 是**瞬时网络错误**（静态 latest 直链本身 200 可用，约 293MB），并非版本替换错误——该清单 URL 是静态 latest、版本只来自 checkver。重跑更新成功：0.2.1-rc.5 → **0.2.2-rc.1**，新 hash `830947f8…`。README 版本列由脚本自动同步。

- **myscoop 覆盖 foxmail（2026-11-07）**：用户 `scoop update foxmail` 报 hash 失败（Expected `2d407165…` / Actual `7f434402…`）。定位为 **nju 镜像滞后**：镜像 extras 仍是 `7.2.25.586`（hash `2d407165…`），而官网实际文件已是 587（实测 sha256 `7f434402…`，官方 extras 已同步为 `7.2.25.587`/`7f434402…`）。解决：在 myscoop 新增 `foxmail.json`（取自官方 587 清单，`url`/`hash`/`checkver.script`/`pre_install`/`persist` 原样），靠 bucket 优先级覆盖 extras。**注意**：`Get-Manifest` 对已安装应用优先使用安装时记录的桶（此例为 extras），所以现有安装需 `scoop uninstall foxmail` 后 `scoop install myscoop/foxmail` 重装一次才会切到 myscoop。README 第三方表置顶并全表重编号（1..78），计数 162→163、第三方 77→78（本地 85 不变）。

- **修 CI #88 推送冲突（2026-11-07）**：run 42103450561（定时 20:26:50）与同分钟的 workflow_dispatch（20:26:40）重叠；推送前 `git pull --rebase origin main || true` 在 progress.md「提交历史」块冲突，`|| true` 吞掉了 rebase 失败，仓库停在冲突态 → `git push` non-fast-forward 失败。修复：① 顶层增加 `concurrency: {group: auto-update, cancel-in-progress: false}` 串行化运行；② 把「更新 progress.md 提交历史」移到**拉取（rebase）之后**，基于最新 git log 生成；③ 推送改为失败自动 `pull --rebase` 重试 3 次，冲突则明确 `::error` 停止（不再用 `|| true` 掩盖）。

- **收录 OmniGet 0.15.0（2026-11-07）**：开源下载管理器（课程 Udemy/Hotmart、YouTube、音乐及 1800+ 站点，Tauri 2 + Rust + Svelte）。上游 Windows 只有 `omniget_0.15.0_x64-portable.exe`（sha256 `a83655b4…`）；清单修正为**仅 64bit**——原 32bit/arm64 错指向 `omniget-chrome-extension-*.zip`（浏览器扩展，不是 Windows 程序）；并用 `pre_install` 把带版本号的 exe 改名为稳定的 `omniget.exe`（避免升级后 bin/shortcuts 失效）。README 第三方表置顶并全表重编号（1..79），计数 163→164、第三方 78→79（本地 85 不变）。

- **收录 Win顺 (WinShun) 0.22.0（2026-11-07）**：文件、文件夹与内容即时搜索工具；官方 Windows x64 portable zip（sha256 `e09488a2…`，与上游 digest 一致），`extract_dir=WinShun`、`bin=bin\ws.exe`、`persist=data`。修正：`checkver` 从 Scoop 简写字符串 `"github"` 改为 `{"github": ...}`（本项目更新脚本对字符串会 `.get()` 报错，夜间更新会异常），`hash` 补 `sha256:` 前缀。`pre_uninstall` 用 `$cmd -eq 'uninstall'` 区分更新/卸载——实测 PowerShell 动态作用域下 Scoop 的 `$cmd` 可见，守卫有效。README 第三方表置顶并全表重编号（1..80），计数 164→165、第三方 79→80（本地 85 不变）。

- **收录 TodoCue 0.10.0（2026-11-07）**：本地优先的任务管理客户端（原生 UI + CLI + MCP，供 AI Agent 使用）；官方 Windows 多架构 NSIS setup（x64 `91a2ab23…` / arm64 `3fa9eb1c…`，均与上游 digest 一致），`pre_install` 7z 解包拍平，`bin`/快捷方式 `todocue-desktop.exe`。**修正**：原清单 arm64 缺 hash，已从上游 API digest 补上。README 第三方表置顶并全表重编号（1..81），计数 165→166、第三方 80→81（本地 85 不变）。

- **收录 LiveZoom 0.2.1（2026-11-08）**：直播用的屏幕平滑放大工具（Windows 版，中键放大/平滑跟随）；官方 x64 portable zip（`livezoom_win.exe`，sha256 `dbdc99c6…`，与上游一致）。**修正**：原清单版本写成 `windows-v0.2.0` 且 `autoupdate` 直接用 `$version`，会把 `windows-v` 前缀带进资产名（`LiveZoom-windows-v0.2.1-...` → 404）；已改用 `tag_regex ^windows-v([\d.]+)$` 提取纯版本号，`autoupdate` 用 `windows-v$version`，并升到最新 0.2.1。README 第三方表置顶并全表重编号（1..82），计数 166→167、第三方 81→82（本地 85 不变）。

- **bandizip6 改回“下载安装器 + 手动安装”模式（2026-11-08）**：便携 7z 方案（`is_portable=1` + 自行注册右键/关联）安装后发现功能缺失较多，按用户要求还原为最初模式 6：`url`=自托管 `Bandizip-6.18.exe`，`post_install` 启动安装器、由用户手动完成安装。已移除 `bin`/`shortcuts`/`persist`、HKCU/HKLM Shell 扩展注册、文件关联、语言与锁文件清理等全部便携化逻辑；README 本地表类型改回“单 exe 手动安装”、目录注释改回模式 6，模式 5c 段落标注为技术记录（无当前示例）。计数不变（167/82/85）。

- **CI 增加异常推送企业微信（2026-11-09）**：参考 `w3c0929/webhook-receiver` 的做法——更新/校验步骤把输出 `tee` 到 `/tmp/update.log`、`/tmp/check.log`；新增末尾 `if: always()` 步骤，提取各 json 的 `[警告]`/`[错误]`/`[跳过]`、Traceback 与汇总行，拼成文本 POST 到 `secrets.WECHAT_WEBHOOK_URL`（企业微信机器人）。Webhook URL **只从 GitHub Secret 读取**（不写入仓库/日志；未配置自动跳过），内容按企业微信 2048 字节上限截断（保留前 30 条），推送失败不影响 job。另给「异常汇总」步骤补 `exit 1`，确保更新/校验异常时 job 变红。YAML 已用 js-yaml 校验通过。

- **修 CI 中 foxmail 的 checkver.script 被跳过（2026-11-09）**：企业微信通知出现 `[跳过] foxmail.json: checkver.script 执行失败: No such file or directory: 'powershell'`。原因：GitHub Ubuntu runner 只提供 `pwsh`（PowerShell 7），而 `myscoop-update.py` 的 `_update_by_script` 固定调用 `powershell`。实测 foxmail 脚本在 pwsh 7 下能正常解析 302 最终地址（`FoxmailSetup_7.2.25.587.exe`）。修复：workflow 在更新前创建 `powershell -> pwsh` 软链接（仅当 powershell 不存在时），并打印版本/提示。仅影响 CI 自动检测，不影响安装与其它清单。

- **镜像测速重构（2026-10-27，download.ps1）**：原实现用 `curl.exe` 测速，环境差异会导致“测 h2、下 h1.1”（本机 PowerShell 的 `curl.exe` 是 WinGet 的 h2 构建，Git Bash 下是 Git 的无 h2 构建），且 curl 与 .NET 下载栈速度差异可达数倍（实测 SUSTech 31 vs 2 MB/s）。改为**同栈 WebRequest 探测**：Range GET 8MB，3 次采样（1.2s/次）取中位数；PS 5.1 同步 `Read` + `ReadWriteTimeout`，pwsh 7 `ReadAsync` + `CancellationTokenSource`（避免 pending read / 流阻塞）。排名缓存升级为 `%LOCALAPPDATA%\myscoop\mirror-rank.json` v2（EWMA/fails/cooldown，键=镜像基址；自动迁移旧 `mirror-cache.json`）；10 分钟内有新鲜冠军走热路径（0 探测），否则冷启动 3 候选（缓存冠军+2 探索位）。下载阶段按排名尝试；**实际资产验证失败或报错才换源**，新增 10s 无数据停顿保护（`MYSCOOP_STALL_TIMEOUT_MS` 可覆盖，测试用 3s）。**实测**：真实 `scoop download amcfy-music`（aria2 关/开）均成功、hash 正确；停顿保护下 7.5s 完成切换；非 GitHub URL（uuyc）不探测直接下载、hash 正确；PS5.1/pwsh7 冷/热路径、代理环境开/关均通过。**aria2**：路径共用排名，但不做下载期换源（需改 input-file 多 URI 才能多源）。**Python 未统一**：`myscoop-update.py` 仍用 urllib + `mirror-cache.json`（自洽、HTTP/1.1），可选后续“只读共享”（方案 B）。`patches\v0.5.3\` 冻结旧补丁不动。

- **镜像选择修正（2026-10-27，cloudflared 实测）**：热路径盲信旧 EWMA（cdn 58 MB/s 来自别的资产）→ 直接选 cdn，但 cloudflared 在该镜像 0 MB/s；冷路径三候选全 <1MB/s 仍选最不差的 hk（SSL 失败），且候选没包含真正快的 acmsz。修复：① 所有存活缓存镜像按 EWMA 排序（不再只放冠军+config 顺序）；② 下载前对实际资产做 1.2s/4MB 同栈验证（固定 1MB/s 底线），失败即跳过并降权（EWMA→≤2、fails+1，3 次冷却 30 分钟）；③ 原始直链始终作为最后兜底；④ 成功下载后 fails 清零。实测：cloudflared 第 1 次 10.6s（cdn 验证失败→acmsz），第 2 次 6.5s（直接 acmsz），hash 均正确。

- **收录 VMware Workstation 26H1 + 修工具两处（2026-11-09）**：`--add` 发现拿到的不是最新（25H2 而非 26H1）。排查：GitHub REST `releases` 列表漏掉 latest `26H1`（已知索引问题；`/releases/latest` 与 GraphQL 均可见，唯 REST 列表缺；该 release 作者也非仓库 owner）。工具修复（低风险）：① `--add` 在 REST 列表之外合并 `/releases/latest`；② `is_windows_asset` 增加排除 `.bundle`（Linux 安装包）。扫描确认：现有 167 个清单中仅 vmware 用 `.bundle`，其余不受影响。清单修正：原生成结果是 64bit=Linux `.bundle`、32bit/arm64=Windows `.exe`（全错）；改为**仅 x64 单 exe**（26H1u1-25688693，hash `3d775c3c…`），去掉随版本失效的 versioned `bin`/快捷方式，改为 `post_install` 自动启动安装器、手动完成。README 第三方表置顶并全表重编号（1..83），计数 167→168、第三方 82→83（本地 85 不变）。

- **收录 WhoShitsonMyC 1.1.8（2026-11-09）**：磁盘空间变化对比轻量小工具；官方单 exe（`wsmc-v1.1.8.exe`，sha256 `9f9e8988…`，与上游一致）。**修正**：原清单 `bin`/快捷方式用了带版本号的文件名（升级后失效），已加 `pre_install` 改名为稳定的 `wsmc.exe`，`bin`/`shortcuts` 指向它。README 第三方表置顶并全表重编号（1..84），计数 168→169、第三方 83→84（本地 85 不变）。

- **收录 ELYTerminal 0.2.3（2026-11-09）**：基于 GPUI 与 Ely 组件的终端；官方多架构便携 zip（x64 / arm64），`bin`/快捷方式 `elyterminal.exe`（用户已实测）。README 第三方表置顶并全表重编号（1..85），计数 169→170、第三方 84→85（本地 85 不变）。

- **收录 AltSnap 1.68（2026-11-10）**：按住 Alt 拖动窗口（AltDrag 的维护延续版）；自建/镜像仓库 release 的便携 zip（`AltSnap1.68bin_x64.zip`），`bin`/快捷方式 `AltSnap.exe`，`persist=AltSnap.ini`。`hash` 补成 `sha256:` 前缀（值不变；用户已实测）。README 第三方表置顶并全表重编号（1..86），计数 170→171、第三方 85→86（本地 85 不变）。

- **AltSnap 1.68 同版本资产多次重传（2026-11-10）**：`AltSnap1.68bin_x64.zip` 同日被上游多次重传，hash `28106e14…` → `4a596c7b…` → `77332fe9…` → `08893308…` → `410c044c…` → `7e1f5f1f…` → `35939d25…`（均与上游 digest 核对一致）；版本/URL 不变。

- **CI 告警补充清单名（2026-11-10）**：企业微信通知出现无文件名的 `[警告] 无法匹配`，无法定位是哪个清单。修复 `myscoop-update.py`：`_update_by_github` 的资产匹配失败改为 `[警告] {manifest_path.name}: 无法匹配（架构 {arch}）`；配对资产未匹配（架构/平铺两处）也带清单名（`_update_pair_block` 新增 `label` 参数，调用处传 `manifest_path.name`）。今后 `--all` 的警告都会带 json 名。

- **CI 提示补充清单名（2026-11-10）**：延续 `[警告]` 补名字，`myscoop-update.py` 里所有 `[提示]` 也带上对应清单名/json：更新路径用 `manifest_path.name`（内容未变提升版本、架构清空等）；`--add`/`--fill-bin`/`--exe-name`/`--fill-bin URL` 用 `app_name`（预发布提示新增 `name` 参数，调用处传 app_name）；`probe_exe` 调整为先确定 app_name 再输出。注意：企业微信通知目前仍只提取 `[警告]/[错误]/[跳过]/[异常]`，`[提示]` 只在 Actions 日志中可见；如需也推送可再加。

- **企业微信通知纳入 [提示]（2026-11-10）**：workflow 的提取正则由 `[警告]/[错误]/[跳过]/[异常]` 扩展为包含 `[提示]`；配合上一轮脚本改动，所有提示都带 json/app 名。README CI 章节同步。

- **收录 Snow Shot 1.5.4（2026-11-11）**：截图/标注/钉图/OCR 工具；官方 x64 便携 zip（`snow-shot-1.5.4-windows-x64-portable.zip`，sha256 `21ce96ba…`，与上游 digest 一致），`bin=bin\snow_shot.exe`、`persist=bin\portable`。**修正**：原清单把 API URL 放在 `checkver.github`（本项目脚本报「无法解析 repo 地址」而跳过），改为 `checkver.url`（jsonpath/regex 保留）；`hash` 补 `sha256:` 前缀；并把版本从 1.5.3 升到最新稳定 1.5.4。另：`config.json` 的 aria2 镜像顺序调整（`gh-proxy.org` 提前）一并提交。

- **snowshot 清单更新：仓库迁移到 mg-chao/snow-shot + 增加 arm64（2026-11-11）**：上游改用独立仓库 `mg-chao/snow-shot`，tag 形态 `vX.Y.Z_snow-shot`；新增 arm64 资产（digest `67007d95…`，与上游一致）。**修正**：若沿用 tag 作 version（`1.5.4_snow-shot`），autoupdate 资产名会多出 `_snow-shot` → 404；改为纯版本 `1.5.4` + `checkver.tag_regex ^v([\d.]+)_snow-shot$`，autoupdate tag 用 `v$version_snow-shot`、资产名用 `$version`。README 链接改为新仓库、类型改为多架构。

- **filee 更新到 2.5.1（仓库迁到 w3c0929/Filee）（2026-11-11）**：清单 version/url/hash 更新为 2.5.1（`Filee-2.5.1-win-Portable.zip`，sha256 `272ceb1f…`，与上游 digest 一致），checkver/autoupdate 指向 `w3c0929/Filee`。README 链接/版本/日期同步。

- **修 CI minidock 崩溃 + 更新到 2.6.3（2026-11-12）**：CI 报 `[异常] minidock.json: cannot access local variable 'arch'`——上一轮给「无法匹配」加 `（架构 {arch}）` 时，那行位于**平铺清单分支**，`arch` 未定义。修复：平铺分支去掉 `{arch}`；架构分支在 `to_del.append(arch)` 前补带清单名+架构的警告。同时 minidock 上游资产改名（`MiniDock.exe` → `MiniDock-2.6.3.exe`）导致匹配失败，清单已更新到 **2.6.3**（`MiniDock-$version.exe`，hash `fe5620…`，与上游 digest 一致）。README 同步。

- **dsh 切换到官方 nightly 渠道（2026-11-12）**：APP 的 `resources/app-update.yml` 显示内部更新渠道为 `provider: generic` + `https://download.deepseek.com/dsh-desk/feeds/win-x64/` + `channel: nightly`；`nightly.yml` 已指向 **0.2.2-rc.2**（`deepseek-harness-0.2.2-rc.2-win-x64.exe`，299,659,528B，sha512 与 APP 的 pending 文件一致）。此前清单用的静态 `dsh-latest` 是另一渠道（仍 rc.1），所以出现“版本变了但 sha256 相同”。清单改用 nightly 版本化直链：version/url/hash 更新为 rc.2（sha256 `7e252865…`），checkver 抓 `nightly.yml` 的 version，autoupdate 用 `deepseek-harness-$version-win-x64.exe`。

- **winshun 更新到 0.26.0（仓库迁到 w3c0929/WinShun）（2026-11-12）**：homepage/checkver/autoupdate 与 url/hash 全部切到 `w3c0929/WinShun`；版本 0.26.0（`WinShun-0.26.0-x64-portable.zip`，sha256 `9bc78a2f…`，与上游 digest 一致）。README 链接/版本同步。

- **winshun 0.26.0 → 0.26.1（2026-11-12）**：url/hash 更新为 0.26.1（`WinShun-0.26.1-x64-portable.zip`，sha256 `3e49f79e…`，与上游 digest 一致）。README 版本同步。

- **winshun 0.26.1 → 0.26.2（2026-11-12）**：url/hash 更新为 0.26.2（`WinShun-0.26.2-x64-portable.zip`，sha256 `0593ed59…`，与上游 digest 一致）。README 版本同步。

- **收录 Argus 0.4.0（2026-11-12）**：现代 Windows 任务管理器（Rust + GPUI）；官方单 exe（`Argus_0.4.0_x64.exe`，sha256 `eef111d4…`，与上游 digest 一致）。**修正**：原清单 `bin`/快捷方式用了带版本号的文件名（升级后失效），已加 `pre_install` 改名为稳定的 `Argus.exe`，`bin`/`shortcuts` 指向它。README 第三方表置顶并全表重编号（1..88），计数 172→173、第三方 87→88（本地 85 不变）。

- **修 uuyc 4.47.0 hash 校验失败（2026-11-13）**：清单 version 被旧 `dl-infos + hash_unchanged_bump` 提前提到 4.47.0，但 hash 仍是 4.46.0 的 `f7bef416…`；上游随后把同版本安装包换成真实 4.47.0（重定向 `UURemote_Setup_4.47.0.5146_...`，实测 sha256 `fb2d24a4…`），同版本不再触发检查 → Scoop 校验失败。修复：hash 改为实测 `fb2d24a4…`；checkver 改为跟随下载接口 302 最终地址解析版本（`UURemote_Setup_(x.y.z)`），移除 `hash_unchanged_bump`，避免版本与内容脱节。dl-infos 接口当前反而显示 4.45.1（滞后），不再使用。

- **winshun 0.26.2 → 0.26.3（2026-11-13）**：url/hash 更新为 0.26.3（`WinShun-0.26.3-x64-portable.zip`，sha256 `df612a6b…`，与上游 digest 一致）。README 版本/日期同步。

- **myscoop 覆盖 q-dir（修 extras 12.84 解压 bug）（2026-11-15）**：extras 官方清单用全局 extract_dir="Q-Dir"，但 12.84 的 64bit zip 只有根目录 Q-Dir_x64.exe（32bit 才有 Q-Dir\ 目录）→ 64bit 解压报 "Could not find 'Q-Dir'! (error 16)"。在 myscoop 新增 q-dir.json：64bit 不设 extract_dir，32bit 在 architecture.32bit 内设 extract_dir="Q-Dir"（Scoop extract_dir 支持架构级）；64bit 在 pre_install 创建 start.qdr/Q-Dir.ini/Favoriten 占位保证 persist。已从 myscoop 重装验证（12.84 安装成功，旧持久配置保留）。README 第三方表置顶并全表重编号（1..89），计数 173→174、第三方 88→89（本地 85 不变）。

- **q-dir 配置“失效”根因与修复（2026-11-15）**：现象：每次启动在 C:/Users/Public 生成 Q-Dir_x64.exe/start.qdr，设置像没保存。实测定位：Scoop 的 current\Q-Dir_x64.exe（约 2.16MB，NotSigned）是便携版启动器，启动后把真正的签名版（约 1.95MB，Nenad Hrg/SoftwareOK 签名）释放到 C:/Users/Public/Q-Dir_x64.exe 并以子进程运行，约 60 秒后启动器自身退出（T+15s 可见父子两进程，T+60s 只剩 Public）。用户最终操作的是 Public 副本，而 Public 目录没有 Q-Dir.ini，因此设置改动写不回 persist → 表现为“配置不生效”。修复：清单新增 post_install，在 C:/Users/Public/Q-Dir.ini 建符号链接指向 $persist_dir\Q-Dir.ini（C: 与 D: 不同卷，硬链接不能跨卷，只能用符号链接），Public 副本即读写同一份配置；pre_uninstall 清理该链接与 Public 副本。已实测关闭时 persist Q-Dir.ini 的 mtime 更新且内容（UTF-16LE、Start=0 等）完好。另：start.qdr 在 [Options] Start=7 时会写到 Public，故建议 Start=0。

- **卸载 q-dir 并清理仓库（2026-11-15）**：用户决定移除 q-dir。`scoop uninstall q-dir`（apps/persist 均已清除）；删除 `bucket/q-dir.json`；README 第三方表移除该行并重编号（89→88），计数 174→173、第三方 89→88（本地 85 不变）。另：删 q-dir 文件夹时被 `C:\ProgramData\Microsoft\DeviceSync\...\py_client_dsv2.py`（伪装微软目录的远控 agent：连公网 8.210.69.51:9876，HKCU 自启动 DeviceSyncUpdate_b2，websockets+AES+屏幕串流/黑屏插件）占用目录句柄；已结束进程、移除自启动项、删除 DeviceSync 目录，复查无其它 Run/计划任务/WMI 持久化、无 C2 连接。证据存 `%TEMP%\devicesync_evidence.txt`。

- **新增收录 windinput（清风输入法）（2026-11-17）**：0.132.0 官方便携 zip（`WindInput-Portable-0.132.0.zip`）。它是 TSF 输入法，便携版靠 `wind_portable.exe -start`（注册 TSF + 自启 + 起服务）与 `-stop`（停服务 + 移自启 + 注销）完成安装/卸载，只解压不注册时语言栏里看不到。清单三处关键修复：① **`Start-Process -Wait` 会等整个进程树**，而 `wind_input.exe` 是常驻服务 → post_install 永久挂起、Scoop 报 `Install failed`；改用 `-PassThru` + `WaitForExit(120000)`。② Scoop 的 `$dir` 是版本目录（`0.132.0`），而进程路径走 `current` 软链 → pre_uninstall 按 `*\apps\windinput\*` 杀进程，否则报 `instances still running`。③ `wind_portable -stop` 从版本目录运行**不注销**（TIP/CLSID/用户 tag 全残留）→ 改用 `current\wind_portable.exe` 执行。另：`persist` 为 `userdata`（3KB 配置）；`localdata` 是词典缓存（152MB，可再生）不持久化；`autoupdate.hash` 取官方 `.zip.sha256` 资产。实测整轮：安装自动注册（就地部署，DLL 指向 `current\wind_tsf.dll`，不写 System32）、语言栏与知语并存、卸载后 TIP/CLSID/User Profile tag/自启项全清、无残留进程，知语输入法全程未受影响。

- **anclicker 下载源改为官方 CDN（2026-11-17）**：上游把 2.1GB 本体放到 `https://updates.ytsoftware.cn/an-clicker/win-x64/AnClicker-v$version-win.zip`，GitHub release 只保留 `.zip.sha256`（不放本体）。包结构也变了：旧 DaiMa 包是 `AnClicker\AnClicker.exe` 子目录，新包是 Squirrel/Velopack 布局（根 `AnClicker.exe` 启动器 458KB + `current\AnClicker.exe` 本体 9MB + `Update.exe` + `.portable` + `Data\`）。清单：url/hash 换新源，`bin`/`shortcuts` 改为根目录 `AnClicker.exe`（随包说明要求，current 不可单独移动），新增 `persist: Data`（用户数据），`autoupdate.hash` 取 CDN 的 `.sha256`；`checkver` 仍用 GitHub（CDN 无 RELEASES/latest.json）。包体约 2.1GB，解压后相近，notes 已提示磁盘占用并建议用 `scoop update` 而非程序内 Update.exe。实测另遇两坑：① **Scoop 解压 2.1GB 包后 `-Removal` 删源 zip 失败**（文件句柄延迟释放），`$dir` 残留 2.1GB 的 `AnClicker-v1.8.9-win.zip`，磁盘占用 5.3GB → 清单加 `post_install` 补删 zip 与 `7zip.log`（重装后实测 3.3GB，无残留）。② **`bin` 不能指向 `AnClicker.exe`**——Scoop shim 与程序同名，程序内部按名启动自身时 PATH 先命中 `D:\scoop\shims\anclicker.exe`，形成**无限递归进程链**（实测十几秒内数十个 anclicker.exe，父进程全是 shim）→ 移除 `bin`，只保留 `shortcuts`（直接指向 `$dir\AnClicker.exe`，不经 PATH）。移除后直启只有 1 个进程（`current\current\AnClicker.exe`），Data 正常写入 persist。

- **egolite 增加官方版本检测（方案 A，2026-11-17）**：调查结论——上游**只提供 19MB Web 安装器** `https://cdn.ego.app/setup/windows/x64/egoliteSetup.exe`（Chromium Omaha 框架，内含 `updater.7z`；会装 `%LOCALAPPDATA%\Citro Labs\EgoUpdater` 更新服务并从 `https://update.citrolabs.ai/service/update2` 拉完整包）；**无完整包直链**：CDN 禁止列目录（`releases.win.json`/`RELEASES`/`latest.json` 全 403）、Omaha API 对任意 appid 均返回 `error-inexpressible`、GitHub release 的 `ego-browser-*.zip`（100–275KB）是 Agent 连接组件而非浏览器本体。因此无法改为"第三方官方"清单，保留自托管并新增官方版本检测：`checkver.script` 下载官方安装器、用 **PE 字节搜索**提取版本（`[Text.Encoding]::Unicode.GetString` + `FileVersion[^\d]{0,40}(\d+\.\d+\.\d+\.\d+)`，19MB 仅 0.03 秒）——注意 **Linux runner 上 `FileVersionInfo` 读不了 PE 版本资源**（首次 CI 实测返回空、报 `checkver.script 无输出`）。`autoupdate` 指向自托管模板 `egolite-$version.7z`：官方出新版时下载 404 → 打印 `[错误]`（job 仍 success，企业微信告警），作为"该重新打包了"的提醒。已 CI 实测 `egolite.json: 0.6.0.16 → 0.6.3.17` + `下载失败 HTTP 404`。另：程序内「检查更新」在自托管包下必然报 `0x80004005`（缺 Omaha 更新器与 ClientState 注册），属预期，升级走 `scoop update`。

- **egolite 打包流水线 `.github/workflows/pack-egolite.yml`（2026-11-17）**：本地到 `cdn.ego.app` 仅 40–160KB/s，下载完整包不现实，改为在 **windows-latest runner** 上完成：下载官方安装器（19MB，30 秒内）→ PE 字节搜索读版本 → `Start-Process ego_setup.exe -ArgumentList '/silent' -Wait`（安装器含 `cannot show an elevation prompt with /silent` 字符串，确认支持 `/silent`；**装在系统级 `C:\Program Files\Citro Labs\ego lite\Application`**，不是 LOCALAPPDATA；退出码 0、约 35 秒完成）→ 注册表 `Uninstall` 项 `ego (lite) | 0.6.3.17 | ...\Application` 定位 → 打包 Application 目录（排除 `User Data`/`*.log`/`Dictionaries`，7z `-mx=9` 约 3 分钟，600MB→169MB）→ 包内 grep 自查无 Cookies/Login Data/History 等 → `gh release upload vEgoLite --clobber`。两个坑：① 无 `actions/checkout` 时 `gh release` 报 `fatal: not a git repository`，必须给每条 gh 命令加 `-R <repo>`；② 打包根目录取 `ego.exe` 所在目录（Application），不要再上溯两层否则多套一层目录。实测产出 `egolite-0.6.3.17.7z`（177,179,162 字节，sha256 `ea673e167af0a25ea8d9de4d259b57902214c03abae331db526cdbc4f4f48dd0`）已上传，清单 version/url/hash 同步为 0.6.3.17，checkver 告警随之消失。

- **egolite 升级 0.6.3.17 → 0.6.4.22（2026-11-27）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属**预期**——checkver 脚本读到上游 FileVersion `0.6.4.22`，autoupdate 模板 `egolite-$version.7z` 指向尚未打包的资产。处理：手动触发 `pack-egolite` workflow（run 45940784588，约 7 分钟）→ 上传 `egolite-0.6.4.22.7z`（297,771,406 字节，API digest `sha256:e2951ebf171a72d4ee101921959eb541dcd323f945a3e06c0f320a28a6ef9641`，与 workflow 日志一致）→ 清单 version/url/hash 同步。包体积从上版 177MB 增至 298MB（上游 Chromium 本体增大）。

- **egolite 去掉重复主体，包体积 298MB → 162MB（2026-11-27）**：排查 0.6.4.22 体积暴涨，发现安装器把浏览器主体复制成两份——版本目录 `0.6.4.22\`（608MB）与 `Current\`（608MB，726 文件/31 顶层项/`0.6.4.22.manifest` 全部逐字节相同；`fsutil reparsepoint` 报非重解析点、`hardlink list` 仅自身 → 物理副本）。运行中 10 个 ego 进程加载的 `chrome.dll` 全部来自 `0.6.4.22\`（`Current\` 0 次）；`chrome.VisualElementsManifest.xml` 指向 `0.6.4.22\`；二进制里 `Current` 命中全是 `Windows NT\CurrentVersion`/`CurrentControlSet`/`GetCurrentDirectory` 误报；注册表与 EgoUpdater 均无该路径。结论：`Current\` 冗余。`pack-egolite.yml` 打包增加 `-xr!Current -xr!SetupMetrics`，重新打包 run 45943542423 → `170,121,498 字节`（162MB，原 298MB），digest `sha256:a14f8989…b00d07`（`--clobber` 覆盖同名资产，版本仍 0.6.4.22），清单 hash 已同步。注意：workflow 每次在全新 runner 上打包，不存在"新包叠在旧包上"。


- **winsdk 2.6.5 → 2.7.0 修复（2026-11-18）**：用户报 `hash check failed`，Actual 首字节 `3C 21 64 6F 63 74 79 70`（`<!doctyp`，即 HTML）。根因：清单 autoupdate 用了 `$majorVersion.$minorVersion`，**这不是 Scoop 支持的变量**（只认 `$version`/`$basename`/`$match1..`），模板展开后 URL 残留字面 `$majorVersion.$minorVersion`，aka.ms 返回 HTML 错误页。aka.ms 正确路径是 `windowsappsdk/<major.minor>/<完整版本>/windowsappruntimeinstall-x64.exe`（2.7/2.7.0 → 301 到 download.microsoft.com 固定文件，125,486,904 字节，签名 Valid，FileVersionRaw 2.7.0.0）。修复：`url` 写完整路径；`autoupdate.url` 改为 `windowsappsdk/2.7/$version/...`（major.minor 段硬编码，升 2.8 时手动改一处，已写进 notes）；**hash 更正**——清单原值 `10c7349c…` 与真实文件不符，实测 2.7.0 为 `ed1ac8aa9497473389a288017c7fc352c382ba8df6c08f36ddb5815bff283b2a`。已本地 `scoop update winsdk` 实测：校验通过、post_install 静默安装成功，`Get-AppxPackage` 显示 `Microsoft.WindowsAppRuntime.2` = 2.7.0.0。README 描述同步为 2.7。

- **修复 substitute_version 只认 $version（2026-11-18）**：winsdk 报 hash 失败的**真正根因在我们自己的工具**——`myscoop-update.py` 的 `substitute_version` 只做 `value.replace("$version", v)`，而 Scoop v0.6.0（`lib/autoupdate.ps1:438 Get-VersionSubstitution`）原生支持 `$majorVersion`/`$minorVersion`/`$patchVersion`/`$dotVersion`/`$underscoreVersion`/`$dashVersion`/`$cleanVersion`/`$buildVersion`/`$preReleaseVersion`/`$matchHead`/`$matchTail`。CI 的 autoupdate 只替换 `$version`，把 `$majorVersion.$minorVersion` 原样写回清单 → `scoop update` 读字面量 URL → aka.ms 返回 HTML（首字节 `<!doctyp`）→ hash 失败。修复：新增 `_version_vars()`（逐项对齐 Scoop 定义，含 `$matchHead/$matchTail` 正则与 `-` 预发布拆分），`substitute_version(value, version, extra=None)` 按 key 长度降序替换、空值替换为空串、支持 `extra` 传命名捕获组。回归：新增 `tools/test_version_vars.py`（覆盖 2.7.0 / 2.7 / 1.2.3-beta.1 / 递归结构 / winsdk 与 inno-setup 真实模板 / 向后兼容），与 test_guards、test_pair_update、test_sync_bin_version 全部通过。winsdk 恢复优雅写法 `$majorVersion.$minorVersion/$version`（升 2.8 不再需要手改）；`inno-setup` 的 `$underscoreVersion`（`is-7_1_1`）同源隐患一并消除。

- **新增收录 mojian3d（MoJian3D 0.1.6）（2026-11-20）**：用户提供 `MoJian3D-0.1.6-windows-x64.zip` 要求自托管，核查后发现官方下载仓库 `LingCore/MoJian3D-Downloads` 已有同版本 release 资产，本地 sha256 `dd0a6b01…` 与官方 `SHA256SUMS.txt` **逐字一致**，遂改为**第三方官方**清单（自动 checkver + autoupdate，不占自有 Release 空间）。包结构：顶层 `MoJian3D-0.1.6-windows-x64/`，主程序 `MoJian3D.exe`（70MB，FileVersion 0.1.6，MIT）、`mojian-cli.exe`（40MB，CLI：info/tree/remove 等）、`MoJianStepWorker.exe`、**自带 `MoJianUpdater.exe` 更新器**、`skills/mojian3d-control`（AI Agent 控制技能）、大量 Qt6/assimp/lib3mf DLL。清单：`extract_dir` 带版本、`bin` 同时暴露 `mojian3d` 与 `mojian-cli`、`shortcuts` 指向 GUI，notes 提示用 `scoop update` 而非程序内更新器。实测安装成功（shim 正常，`mojian-cli --help` 输出正常）。

- **新增收录 atrium（Atrium Desktop 2.7.0）（2026-11-20）**：用户提供 `bucket/atrium.json`（第三方官方，`wynter-yaxley/atrium-desktop`，507 stars，2026-10-31 建仓、8 天发 8 版，更新很勤）。核对：release v2.7.0 资产 `Atrium-2.7.0-win-x64.zip`（91,669,810 字节）的 GitHub digest `sha256:b18bad73…` 与清单 hash **逐字一致**，另有官方 `.zip.sha256`；用户已自行验证包内容，未再重复下载。清单改进：`autoupdate` 增加 `hash.url = $baseurl/Atrium-$version-win-x64.zip.sha256`（官方提供标准 sha256sum 格式，避免 autoupdate 后 hash 漂移）。结构：`extract_dir: Atrium`、`bin/shortcuts: Atrium.exe`。

- **修复资产评分把签名文件当安装包（2026-11-21）**：用户收录 quietmd（`s1dashu/quiet-md`）时，工具选中了 `quiet-md-0.1.13-windows-x64-setup.exe.minisig`（299 字节签名），真正的 `...setup.exe`（27.7MB）被忽略。根因：`is_windows_asset` 只排除了 `.sig`，**`.minisig` 以 `.minisig` 结尾不匹配**；而 `score_asset` 里 `.minisig` 因含 `x64` 得 +2，真正的 setup.exe 因含 `setup` 被 -10 得 -8 → 签名文件反超。修复两处：① `is_windows_asset` 后缀黑名单补 `.minisig`/`.sbom`/`.pem`/`.crt`/`.attestation`/`.intoto`；② `score_asset` 增加元数据兜底 `-100`（防规则漏网时靠 x64 加分反超）。验证：`.minisig` windows=False/score=-98，`setup.exe` windows=True/score=-8。quietmd 实际是 **Inno Setup** 安装包（字符串含 "Inno Setup"×4、7z 无法直接解），用 `innounp` 解包得到 `{app}\quiet_md.exe` + `vcruntime140.dll`；清单改用 `innosetup: true` + `bin: quiet_md.exe`，并补 `autoupdate.hash` 指向官方 `.exe.sha256`。实测卸载旧错误安装（current 删除曾报 Access denied，`rm -rf` 可清）后重装成功，shim/shortcut 正常。

- **mykeymap 由自托管迁移为第三方官方（2026-11-21）**：`w3c0929/MyKeymap` 开始自己发 release（tag `v2.0-beta33`，资产 `mykeymap.zip` 10.5MB，digest `sha256:ffc35336…` 与清单逐字一致），清单相应改造：`url` 从 `myscoop/releases/download/v2.0-beta33-mykeymap/` 切到 `MyKeymap/releases/download/v$version/`，新增 `checkver`（github + `tag_regex ^v(.+)$`，兼容 `v2.0-beta33` 这类带后缀 tag）与 `autoupdate`，hash 同步为新构建值。README 中该行从「本地维护」表移到「第三方官方」表（置顶），两表重编号，计数变为 **177 / 第三方 93 / 本地 84**（总数不变）；目录树注释补「官方 release」。

- **mykeymap 更新 v2.0-beta34（2026-11-21）**：tag `v2.0-beta34`，资产仍为 `mykeymap.zip`（10.5MB，无版本号），API digest `sha256:1a1b7f1e…`；该版本新增「文字编辑相关」4 个快捷键（Alt+Esc / Alt+Shift+Esc / Win+Home / Ctrl+Shift+Esc）。同日按铁律 22 修正 README 第三方表 3 处跳转链接：mykeymap→`w3c0929/MyKeymap`、quietmd→`s1dashu/quiet-md`、windinput→`huanfeng/WindInput`（全表复审：84 一致 / 0 不一致 / 9 例外）。

- **mykeymap 更新 v2.0-beta35（2026-11-28）**：修复「启动程序/激活窗口」在目标程序不存在时导致**整机键鼠卡死**——原 `ShellRun` 用 `Shell.Application` 的 `ShellExecute`，目标缺失时弹出模态错误并永久阻塞热键线程（钩子缓冲全部输入，报错框也无法点击）；改为 `ShellExecuteExW` + `SEE_MASK_FLAG_NO_UI`，失败立即抛错 → `RunPrograms` catch 显示 ToolTip「找不到程序」并还原焦点。隔离测试（无钩子）：旧实现 15s 挂起，新实现 0ms 返回错误 2；缺路径/相对路径/有效程序/文件夹/失效 WindowsApps 路径 5 个场景均 <300ms 无卡死。资产 `mykeymap.zip` 10,505,803 字节，digest `sha256:fef7a019…91379e`；清单 version/url/hash 同步。

- **mykeymap 更新 v2.0-beta36（2026-11-30）**：用户更新清单（2.0-beta35 → 2.0-beta36）。静态核对：tag `v2.0-beta36`（2026-11-30 发布）资产仍为 `mykeymap.zip`（10,529,817 字节，无版本号），GitHub digest `sha256:e6faed6a…e923f6` 与清单 hash 一致；autoupdate 模板与 checkver（`tag_regex ^v(.+)$`）正常。本版新增 data 自定义脚本（AutoActivateWindow / AutoWindowColorBorder / DragAndResizeWindow / LogError / Monitor 显示器库 / PerResizeWindow / guaiyu / guaiyu2），custom_functions 启用 guaiyu（`SETTINGS_AUTO_CLOSE_SECONDS=720`）；沿用 beta35 键鼠卡死修复与 4 个文字编辑快捷键。README 第三方表版本列同步为 2.0-beta36（更新列 2026-11-30）；`--check` 一致。未安装实测。

- **新增外部触发脚本模板 + README 复用说明（2026-11-30）**：把服务器上每 4 小时触发 `workflow_dispatch` 的脚本脱敏后放入 `scripts/myscoop-trigger.sh`——`REPO` 改为 `owner/repo` 占位，去除服务器地址与 PAT（token 仍从文件读取），逻辑保持原样：token 校验、`flock` 防并发、curl 调 dispatch API、按 HTTP 状态记录日志、日志保留 2000 行。README「Fork 后如何配置企业微信通知」改为「…，如何每四个小时自动触发更新」，说明当前做法是**外部 cron 主触发 + GitHub 每天 1 次 cron 兜底并存（非二选一）**：推荐配置为外部 cron 每 4 小时 + 保留 `20 13 * * *` 兜底；没有服务器时才把 `schedule.cron` 改为 `20 */4 * * *`（只剩一条链，延迟 5–10 小时）。另说明 PAT 权限、token 文件 600、crontab 行与手动测试。已随提交 `85ecc83` 推送。

- **README 标题增加层级序号（2026-11-30）**：`##` 章节改为「一、…」共 13 个；`###` 子章节改为 `2.1` / `3.1` / `13.1 Q:` 形式。为不破坏工具链，同步放宽两处章节匹配（允许序号前缀）：`myscoop-update.py` 的 `_parse_readme_table` 与 `sync_readme_after_update`、`.github/workflows/auto-update.yml` 的内联 README 同步；`tools/sync_readme_versions.py` 同步修改（本地，不入库）。`--check` 与 `tools/test_check_struct.py` 全过。已随提交 `85ecc83` 推送。

- **README 快速安装子块补层级序号（2026-11-30）**：用户指出「一、快速安装」下的三个粗体子块没有序号；改为 `### 1.1 通用方式…`、`### 1.2 Windows 10 / 11`、`### 1.3 Windows 7`，与 `2.1` / `3.1` 的层级编号保持一致。`--check` 一致。

- **egolite 升级 0.6.4.22 → 0.6.4.23（2026-12-01）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属**预期**——checkver 脚本读到上游 FileVersion `0.6.4.23`，自托管资产尚未打包。处理：手动触发 `pack-egolite` workflow（run 46581896081，6m6s 成功）→ 上传 `egolite-0.6.4.23.7z`（170,125,092 字节，digest `sha256:076b69a5…a49e69d`，workflow 日志与 release API 一致）→ 清单 version/url/hash 与 README 本地表版本/更新列（2026-12-01）同步。`--check` 一致；未本地安装实测（升级走 `scoop update egolite`）。

- **新增收录 komistore（Komi Store 1.9.4）（2026-12-01）**：第三方官方 `komi-store/komi-store`（Apache-2.0），面向开发者发布物的开源应用商店（GitHub / Codeberg / Forgejo，一键浏览与安装；原 GitHub Store）。用户提供 `bucket/komistore.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v1.9.4`（2026-10-24）为 latest 正式版；Windows 资产 `Komi-Store-1.9.4-windows-portable.zip`（195,780,071 字节）GitHub digest `sha256:ba324960…eee774` 与清单 hash **逐字一致**；Windows 仅 x64（arm64 仅有 macOS 包），清单为便携 zip + `extract_dir: Komi-Store`；`autoupdate` 模板与 checkver 正常；license Apache-2.0 与上游一致。未下载/未安装。README 第三方官方表置顶 + 全表重编号（102→103），计数 188→189。

- **新增收录 imeindicator（IME Indicator 0.11.0）（2026-12-02）**：第三方官方 `HaujetZhao/IME-Indicator`（仓库未声明 license，清单用 `unknown`），Windows 输入法中英状态指示器（光标/鼠标处彩色小球实时提示中英状态，进入输入框自动切换；Rust 单文件 exe）。用户提供 `bucket/imeindicator.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.11.0`（2026-11-30）为 latest 正式版；资产 `IME-Indicator.exe`（344,064 字节）GitHub digest `sha256:1930f483…0c5b97e` 与清单 hash **逐字一致**；资产名为固定名，`autoupdate` 模板 `v$version/IME-Indicator.exe` 与 checkver 正常；字段齐全（单 exe、bin/shortcuts）。未下载/未安装。README 第三方官方表置顶 + 全表重编号（103→104），计数 189→190。

- **修复首次 scoop install 触发本体自更新导致补丁失效（2026-12-02）**：用户在另一台机器运行恢复脚本后首次安装软件，Scoop 自动执行 `scoop update`（`is_scoop_outdated`：`LAST_UPDATE` 超过 3 小时）；该机 Scoop 是官方安装器在 Git 可用前用 `master.zip` 装的**非 git 版**，更新走整目录替换分支（`git clone` → `new`/`.new` 换入），`lib\manifest.ps1` / `lib\download.ps1` 补丁全部失效；截图中的 `destination path ...\.new already exists` 是之前失败的残留。修复：① `restore-scoop-backup.ps1` 打补丁前清理 `new/.new/old`、检测 `current\.git`，非 git 时执行 `scoop update` 转换为 git 版；② 调用 symlink.bat 前显式设置 `$env:SCOOP = $scoopPath`；③ 打补丁后写 `LAST_UPDATE`；④ 验证扩展为 4 项（git 安装 / download.ps1 / manifest.ps1 / bucketlist）；⑤ `symlink.bat` 根目录解析增加“仓库位置反推 + `D:\scoop` 兜底”，找不到根目录直接报错退出；启动时清理 `new/.new/old`；拷贝模式改为“临时文件 + move”，失败置位并以非零退出码结束。智能模式内嵌快照已同步；沙盒实测 symlink.bat 有效根目录（建链成功）与无效根目录（报错退出 1）两条路径。

- **移除 添加gitbash右键菜单.reg，改用 Git 自带脚本（2026-12-02）**：按用户要求删除仓库内自维护的 Git Bash 右键菜单注册表文件；README 第七节改为说明 Git for Windows 自带的四个脚本（位于 `<Scoop根>\apps\git\current`，如 `D:\scoop\apps\git\current`）：`install-context.reg` / `uninstall-context.reg` 增删「Open Git Bash here / Open Git GUI here」右键菜单；`install-associations.reg` / `uninstall-associations.reg` 增删 `.gitattributes`/`.gitignore`/`.gitmodules` 文本关联与 `.sh` 的 Git Bash 运行关联。目录结构树同步移除该文件。

- **myscoop 桶按 SSH 身份自动选择源（2026-12-02）**：用户指出主人机器上 myscoop 的 remote 一直是 gh-proxy HTTPS。新增 `Test-GitHubSshOwner`（`ssh -T git@github.com` 输出 `Hi w3c0929!` 判定主人）：主人机器的克隆候选链改为 `git@github.com:w3c0929/myscoop.git` 优先、HTTPS 代理回退；已存在 bucket 若 remote 仍是 HTTPS（即使可达）主动 `git remote set-url` 切换为 SSH（SSH 不可达则保留原 remote）。其他用户保持原来的 HTTPS/加速代理方式。已在本机实测（`owner=True`，remote 切换后 `git ls-remote` / `git fetch` 正常）；README 快速安装段同步说明。

- **新增收录 vibebar（VibeBar 0.1.5）（2026-12-02）**：第三方官方 `NanmiCoder/VibeBar`（MIT），轻量零 OAuth 的桌面托盘监控（Antigravity / OpenAI Codex / Claude Code 配额与离线本地 token 用量；Rust + Tauri v2）。用户提供 `bucket/vibebar.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.1.5`（2026-12-02）为 latest 正式版；`VibeBar_0.1.5_x64-setup.exe` digest `sha256:928830d3…` 与清单 64bit hash 逐字一致；**发现 arm64 缺 hash**，按官方 `VibeBar_0.1.5_arm64-setup.exe` 的 digest `sha256:3418c7d0…` 补上；autoupdate 模板与 checkver 正常；license MIT 与上游一致；`pre_install` 为 NSIS 解包（7z 外层 + `app-*.7z` 内层）。未下载/未安装。README 第三方表置顶 + 全表重编号（104→105），计数 190→191。

- **amcfy-music 重命名为 amcfymusic（2026-12-02）**：按用户要求把清单 `bucket/amcfy-music.json` 重命名为 `bucket/amcfymusic.json`，Scoop 包名随之变为 `amcfymusic`（README 安装命令同步）。核查清单本身已是当前方式（第三方官方 release：checkver + autoupdate + 固定名 `pre_install`；构建号 `+10044` 由 `refresh_build_in_template` 自动刷新），`--dry-run` 无更新、无报错，无需改写内容。注意已安装旧包名 `amcfy-music` 的用户需卸载后重装为 `amcfymusic`。（该改名已按用户要求回退，见下条）

- **amcfymusic 回退为 amcfy-music（2026-12-02）**：按用户要求把清单名改回 `bucket/amcfy-music.json`，README 安装命令恢复 `scoop install amcfy-music`；清单内容恢复原样（`pre_install` 固定名 + `bin`/快捷方式 `Amcfy Music.exe`），撤销测试中的版本化 exe 写法（`bin` 指向带版本号文件会与 `pre_install` 重命名冲突，导致 shim/快捷方式失效）。`--check` 一致。

- **修复系统 PATH 类型 + sdkm 移除自动 init（2026-12-02）**：按用户提供的《系统 PATH 类型损坏-修复说明.md》执行修复：备份机器 PATH 到桌面 `machine-path-backup.txt`，用 `Set-ItemProperty ... -Type ExpandString` 只改类型；校验 `GetValueKind('Path')=ExpandString`，原始值（DoNotExpand）与备份逐字一致（265 字节）；需重启/注销后新进程生效。根因：sdkm 0.6.4 的 `sdkm init --force` 用 Rust winreg `set_value` 写 HKLM PATH（默认 REG_SZ），破坏 `%SystemRoot%` 展开；原 `post_install` 每次安装/更新都会执行。处理：`bucket/sdkm.json` 移除自动 `post_install`，notes 改为手动 init 指引 + PATH 类型修复命令 + 上游反馈建议；README 行类型同步为“手动 init，避免 PATH 类型损坏”。未运行 sdkm、未改动 PATH 内容。

- **cmm-plus 1.9.0 资产改为便携单 exe（2026-12-02）**：CI 告警三架构无法匹配；上游 v1.9.0 把 `ContextMenuMgrPlus-<ver>-<arch>-self-contained-portable.zip` 改为 `...-portable.exe`（单文件便携 exe，另发 Setup 与 framework-dependent）。更新清单：三架构 url/hash 指向 `.exe`（digest 与 GitHub API 一致：x86 `9406f702…` / x64 `d6d65bce…` / arm64 `e853276d…`），autoupdate 后缀改 `.exe`，新增 `pre_install` 把 `ContextMenuMgrPlus-*-portable.exe` 重命名为固定 `ContextMenuManagerPlus.exe`（bin/快捷方式不变）。本机 `scoop update cmm-plus` 实测：63.6MB 下载 → hash OK → pre_install 重命名 → shim/快捷方式正常。（该 1.9.0 升级已按用户要求回退，见下条）

- **cmm-plus 回退 1.8.1（2026-12-02）**：1.9.0 便携版重写后新增 Explorer 完整性校验（`ContextMenuMgr.Frontend/Services/PortableInteractiveUser.cs`：Elevation=0、UIAccess=0、Medium SID `S-1-16-8192`），本机 UAC 关闭（内置 Administrator，Explorer 实测 High 12288），启动报 “Explorer must be running as the logged-on user at normal integrity in this session. Sign in with UAC enabled and reopen Portable.”。用户明确不希望更改 UAC，上游文档也无绕过方式 → 清单回退到 1.8.1（zip 资产/hash/autoupdate 原样），`checkver` 改为固定脚本 `'1.8.1'` 钉住（dry-run 0 更新、无告警），notes 说明 1.9.0 的 UAC 要求；README 行同步为“固定在 1.8.1”。本机卸载 1.9.0 并重装 1.8.1。

- **egolite 升级 0.6.4.23 → 0.6.4.28（2026-12-02）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属预期；pack-egolite run 46888303424（7m23s）→ 上传 `egolite-0.6.4.28.7z`（170,126,865 字节，digest `sha256:c1c899ef…`，workflow 日志与 release API 一致）→ 清单 version/url/hash 与 README 本地表版本/更新列（2026-12-02）同步。未本地安装实测。

- **tubatools 1.9.3 hash 漂移修复（2026-12-03）**：用户 `scoop update tubatools` 报 hash 失败（Expected `c8bf018c…` / Actual `fed54459…`）。查 GitHub API：v1.9.3 的 `TubaWinUi3_Portable_1.9.3_x64.zip` 于 2026-12-03T01:50Z 重传，digest 变为 `fed54459…`；arm64 同样重传为 `84e73b43…`；32bit `Tools.zip` 未变（`e89c9fa4…` 仍一致）。更新清单 64bit/arm64 hash；版本仍 1.9.3，README 版本/日期不变。CI 的 `heal_hash_drift` 下次也会自愈，本次手动提前修复。

- **新增收录 raptim（Raptim 0.1.1）（2026-12-03）**：第三方官方 `KHWLGH/Raptim`（GPL-3.0），轻量级 Windows 本地快速启动器（Rust + Slint 1.18 + SQLite WAL）。用户提供 `bucket/raptim.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.1.1`（2026-11-28）为 latest 正式版；资产 `Raptim-0.1.1-windows-x64.exe`（19,166,720 字节）GitHub digest `sha256:3ac49073…` 与清单 hash **逐字一致**；Windows 仅 x64；资产名带版本号，`pre_install` 通配重命名为固定 `Raptim-windows-x64.exe`，bin/shortcuts 指向固定名；autoupdate 模板与 checkver 正常；license GPL-3.0 与上游一致。未下载/未安装。README 第三方官方表置顶 + 全表重编号（105→106），计数 191→192。

- **restore 脚本支持真直连（2026-12-03）**：用户指出选择 0（不使用代理）时桶源仍用 nju/gitee。修复：新增 `$useMirrors`（direct→false）；直连模式下 Scoop 本体源、main/extras/versions、official 全部只用官方 GitHub（official 用 `github.com/cmontage/scoopbucket`，与 gitee 同 HEAD）；新增 `Switch-BucketRemoteTo` 把已存在的 nju/gitee remote 切回官方（官方可达才切，否则保留并提示）；`symlink.bat` 复制 `config.json` 后按 `mirror-choice.txt=direct` 把 `scoop_repo` 改回官方；补丁后再次确认 `SCOOP_REPO`（避免 config 拷贝覆盖）；选项文案改为“仅官方 GitHub 直连”。智能模式快照已同步；两个脚本已复制 04.安卓。

- **README 补充代理选择语义（2026-12-03）**：按用户要求保持“只修复不可达”的策略（方案 A），在 README 快速安装段补充代理选择的影响范围：资产下载 / Scoop 安装器与 7zip/Git 预下载 / 新建或失效 bucket 克隆源会用到代理；已存在且可达的 bucket remote 不改写（只有 `Repair-BucketRemote` 探测到不可达才换源）；直连模式强制官方 GitHub 并切回已有 nju/gitee；代理模式 Scoop 本体源优先 nju。仅文档改动，脚本逻辑不变。（该策略已按实测调整，见下条）

- **代理模式主动修正官方 remote（2026-12-03）**：用户在另一台机器实测 `scoop update`：Scoop 本体因补丁未提交正常中止；但 main/extras/versions 的 remote 仍是官方 `github.com`，该网络 DNS 无法解析 → `fatal: unable to access ... Could not resolve host`，bucket 更新中断。修复：`restore-scoop-backup.ps1` 新增 `Switch-OfficialRemoteToProxy`——代理模式下若 bucket remote 仍指向 `https://github.com/`，按“所选代理 → 其余代理 → 官方”顺序探测并切换；official 桶优先 gitee；已是 nju/代理/自定义的 remote 不改写；全部不可达则保留并提示。接入 main/extras/versions/sysinternals/myscoop（非主人；主人保持 SSH）。README 语义同步；智能模式快照同步；两脚本复制 04.安卓。

- **代理模式官方桶优先 nju（2026-12-03）**：按用户选择，main/extras/versions 在代理模式下优先 nju 镜像：新增 `Switch-BucketRemoteToNju`——当前 remote 为官方 github.com 或已知代理源时，nju 可达就切 nju；nju 不可达且当前是官方时按代理兜底；自定义 remote 不动。其它桶保持 official→代理 / gitee。README 同步；智能模式快照同步；两脚本复制 04.安卓。

- **代理模式统一到当前所选代理（2026-12-03）**：用户实测切到 `cdn.gh-proxy.com` 后 sysinternals 仍保留旧 `hk.gh-proxy.org`——原 `Switch-OfficialRemoteToProxy` 只处理官方 github.com，已知代理源被跳过。改为 `Switch-BucketRemoteToPreferred`：当前 remote 为官方 github.com **或已知代理源**（`$ghMirrors` 前缀）时，按目标顺序探测并切到第一个可达源；sysinternals/myscoop 用当前所选代理（旧代理被新选择覆盖），official 优先 gitee；自定义 remote 不动；全不可达保留并提示。README 同步；智能模式快照同步；两脚本复制 04.安卓。

- **kvninfer 固定 0.19.1（PolyStrata 专用线分流）（2026-12-04）**：CI 警告 `kvninfer.json: 无法匹配`。查上游：`v0.19.poly2` 是 **PolyStrata 专用版**（按显卡 4 个包：RTX50 / RTX20-30-40-V100 / RX9000 / RX7000，不含 NInfer），而 `kvninfer` 对应 `v0.19.1` 的 **NInfer + PolyStrata 双后端统一版**（统一版最新仍为 0.19.1）。处理：清单固定 0.19.1（checkver 用固定脚本 `'0.19.1'`，CI 不再对 poly2 报警），notes 说明 poly2 是另一条产品线；README 行类型同步。如需 PolyStrata 专用版可另建清单（RTX20/30/40/V100 资产 digest `6e0eff1c…`）。

- **新增收录 opaldesk（OpalDesk 1.0.31）（2026-12-05）**：第三方官方 `lengsukq/OpalDesk`（MIT），免 Root 的 Android 多屏桌面工作站（LocalDeX、macOS 串流、Type-C 外接屏；Liquid Glass 窗口引擎）。用户提供 `bucket/opaldesk.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v1.0.31`（2026-12-03）为 latest 正式版；资产 `OpalDesk_v1.0.31-windows-x64-setup.exe`（4,288,914 字节）GitHub digest `sha256:62496683…` 与清单 hash **逐字一致**；Windows 仅 x64；`pre_install` 为 electron-builder NSIS 解包（外层 7z + `app-*.7z`）；bin/shortcuts `opaldesk-windows.exe`；autoupdate 模板与 checkver 正常；license MIT 与上游一致。未下载/未安装。README 第三方官方表置顶 + 全表重编号（106→107），计数 192→193。

- **新增收录 nowsub（NowSub 0.2.27）（2026-12-05）**：第三方官方 `itorr/nowsub`（Apache-2.0），Windows 本机实时字幕（系统音频采集、声核 FX）。用户提供 `bucket/nowsub.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.2.27`（2026-12-03）为 latest 正式版；资产 `NowSub-v0.2.27-portable.zip`（63,129,700 字节）GitHub digest `sha256:4322821f…` 与清单 hash **逐字一致**；下载 zip 核对：根目录即 `NowSub-v0.2.27-portable.exe` + `modules/` 等，无顶层目录；PE 架构 x64；**发现原清单 bin/快捷方式写死带版本号文件名**（升版后会失效），按规则 29 增加 `pre_install` 通配重命名为固定 `NowSub.exe`，bin/shortcuts 同步；autoupdate 模板与 checkver 正常；license Apache-2.0 与上游一致。未安装实测。README 第三方官方表置顶 + 全表重编号（107→108），计数 193→194。

- **nowsub 持久化 nowsub-data（2026-12-05）**：按用户要求把模型与配置加入 persist——便携版数据目录为程序旁的 `nowsub-data`（`nowsub.json` 保存设置、`assets/` 保存模型、`skins/` 保存皮肤），清单增加 `"persist": "nowsub-data"`，升级不丢失；notes 与 README 类型同步。

- **修复 nowsub 便携判定（2026-12-05）**：用户重装后发现配置跑到 `%LOCALAPPDATA%\NowSub`。查上游源码 `desktop/native/src/desktop.rs` 的 `paths()`：`installed = exe 文件名 eq_ignore_ascii_case("nowsub.exe")`，是则用 `%LOCALAPPDATA%\NowSub`，否则用程序旁 `nowsub-data`。原清单把 exe 重命名为 `NowSub.exe`，正好命中安装版分支。修复：固定名改为 `NowSub-portable.exe`（pre_install/bin/shortcuts），persist 保持 `nowsub-data`。本机实测：重装 → 移走 `%LOCALAPPDATA%\NowSub` → 启动 `NowSub-portable.exe` → 数据写入 `D:\scoop\persist\nowsub\nowsub-data`（nowsub.json / assets / skins / webview2 + locks），LOCALAPPDATA 未被重建；旧数据已从备份复制迁移到 persist。README 类型同步。

- **上游 sdkmate 0.6.5 已修复 PATH 类型覆盖 bug，sdkm 恢复自动 init（2026-12-05）**：核查上游：issue #56 已于 2026-12-04 关闭（PR #57，贡献者 easoncheng1874），v0.6.5 发布说明列明 `preserve Windows env registry value types (closes #56) — a852cad`；代码中所有写 HKLM Environment 的路径（`add_sdk_path` / `remove_sdk_path` / `set_sdk_envs` / `restore_sdk_envs`）统一走 `set_env_string_preserving_kind`（读 `get_raw_value().vtype`，原值 `REG_EXPAND_SZ` 时用 `set_raw_value` 按原类型写回），并新增 `sdkm doctor --fix`（只改类型不改内容，需管理员，重开终端生效）。核对清单 v0.6.5 的 hash `55a9029…` 与官方 `sdkm-windows-x86_64.zip` digest 逐字一致。处理：`bucket/sdkm.json` 恢复 `post_install` 自动执行 `sdkm init --force`（UAC 确认，失败仅告警不中断安装），notes 更新为“0.6.4 及更早受影响、0.6.5 已修复、旧损坏可用 doctor --fix 修复”；README 类型同步为“自动执行 init，0.6.5 已修复 PATH 类型 bug”。未运行 init、未改动 PATH。

- **CI「内容未变」日志补全清单名（2026-12-09）**：用户反馈 CI 告警里 `[跳过] 内容未变（sha256 相同），版本不提升：4.50.2` 看不出是哪个清单（同批还有 `egolite.json: 下载失败 HTTP Error 404`）。排查：该消息在 `myscoop-update.py` 的 `_update_by_regex` 与 `_update_by_script` 两处都漏了清单名前缀；已统一改为 `[跳过] <manifest>: 内容未变（sha256 相同），版本不提升：<当前版本> → <最新版本>`。据此确认本次被跳过的是 `uuyc.json`（4.50.0 → 4.50.2）：网易下载接口 302 已指向 4.50.2，但安装包字节未变（sha256 与清单一致），静态直链护栏不提升版本，属正常防“幽灵更新”。`egolite.json` 的 404 属预期：上游已出新版，自托管资产 `egolite-<版本>.7z` 需 pack-egolite 工作流构建上传后才可下载。py_compile 通过；`--check` 一致。

- **egolite 升级 0.6.4.28 → 0.6.4.33（2026-12-09）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属预期：本地 checkver 脚本实测上游最新 `0.6.4.33`（安装器 19,243,952 字节），自托管资产尚未生成。处理：手动触发「打包 egolite」workflow（run 48156009727，`gh run watch` 等待完成，结论 success）→ 上传 `egolite-0.6.4.33.7z`（170,117,123 字节，sha256 `34bab02b…`，workflow 日志与 release API digest 一致）→ 清单 version/url/hash 同步、README 本地表版本/更新列（2026-12-09）同步。未本地安装实测。

- **opaldesk checkver 限定应用发布（2026-12-09）**：CI 告警 `[警告] opaldesk.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。根因：上游 2026-12-09 新增 `plugins-moonlight` / `plugins-ipv6` 两个插件 release 并被标记为 Latest，GitHub“latest”返回插件包（`.oplugin` 资产），checkver 读到 `plugins-moonlight`，与 app 资产模板不匹配。修复：`checkver` 增加 `tag_regex: "^v([\\d.]+)$"`，只从 `v1.0.xx` 应用发布取版本（当前最新仍为 v1.0.36，version/url/hash 无需变化）；README 更新列同步 2026-12-09。`--dry-run` 验证：共 0 个可更新、无告警。

- **winsdk 2.7.2 hash 失败修复（2026-12-09）**：用户 `scoop update winsdk` 报 hash 校验失败（Actual 首字节 `3C 21 64 6F 63 74 79 70` = `<!doctype`）。查 CI 日志：bot 更新（d15cada）时 `[下载] https://aka.ms/windowsappsdk/$majorVersion.$minorVersion/2.7.2/...`、`[下载完成] 0.1MB`——下载到的是未展开模板的 HTML 错误页，清单里的 `9d0d8ab8…` 实际是 HTML 页的 hash。根因：`myscoop-update.py` 的 `_update_by_regex` / `_update_by_script` 仍用 `tpl.replace("$version", …)`（5c32954 虽加了 `substitute_version`，这两处调用点没接上），`$majorVersion/$minorVersion` 未展开且把模板残片写进了顶层 url。修复：两处改用 `substitute_version(tpl, latest_version)`；新增 `_looks_like_html()` 下载守卫（拿到 HTML 直接报错、不写清单，避免再把“HTML 的 hash”写进去）。清单：url 改为完整 `2.7/2.7.2`，hash 更正为实测 `868f590f…`（125,485,368 字节）。本机 `scoop update winsdk` 实测通过：下载 119.7MB → hash OK → post_install 静默安装成功（2.7.0 → 2.7.2）。

- **新增收录 nowsubb（NowSub fork 0.2.29-tencent，与 nowsub 配置共存）（2026-12-10）**：用户 fork 分支（`w3c0929/nowsub`，腾讯云识别 + 字幕三态）新增清单，要求安装方式对齐 nowsub 并与官方 nowsub 配置共存。按 nowsub 模式修正 `bucket/nowsubb.json`：`pre_install` 把包内 `NowSub-v0.2.29-portable.exe` 重命名为固定 `NowSubB-portable.exe`（避免命中 `nowsub.exe` 安装版分支改走 `%LOCALAPPDATA%\NowSub`）；`bin`/快捷方式固定名；增加 `persist: nowsub-data`。资产名 `NowSub-v0.2.29-portable.zip` 的数字版本段与 tag `v0.2.29-tencent` 不一致，autoupdate 改为 `v$version/NowSub-v$matchHead-portable.zip`，并把 GitHub 更新路径的 `resolve_autoupdate_url` 统一到 `substitute_version`（补齐 `$matchHead` 等 Scoop 变量；inno-setup `$underscoreVersion`、winsdk `$majorVersion.$minorVersion` 回归通过）。共存性：fork 源码 `paths()` 与上游一致（exe 名非 nowsub.exe → 程序旁 nowsub-data），Scoop 按包名隔离 `apps\nowsub|nowsubb` 与 `persist\nowsub|nowsubb`；服务端口动态分配、未见全局单实例锁。静态核对：release 资产 45,318,620 字节、digest `6755188c…` 与清单一致；解包根目录为 `NowSub-v0.2.29-portable.exe` + modules/。README 置顶 + 全表重编号（108→109），计数 194→195。本机旧形态（数据在应用目录、255MB）已先复制到 `persist\nowsubb\nowsub-data` 再卸载重装：pre_install 重命名成功、`nowsub-data` 已为指向 persist 的 Junction、设置与模型保留；旧版 `NowSub-v0.2.29-portable.exe` 已移除。

- **nowsub/nowsubb 模型引擎持久化确认（2026-12-10）**：用户询问 nowsubb 的翻译引擎是否在 `persist\nowsub\nowsub-data`、以及升级是否重新下载。核对：两个包的 `nowsub-data` 都是各自指向 `persist\nowsub|nowsubb\nowsub-data` 的 Junction（各 1.9G，互不共享）；fork 源码 `TRANSLATION_MODES = ["zh-ja","ja-zh","yue-zh","zh-en","en-zh"]` 即 5 个翻译方向，模型权重在 `nowsub-data\assets`（哈希文件）与方向目录（`.zh-ja`/`.zh-en`/`.en-zh`，内部硬链接），引擎可执行文件随包内 `modules/`（local.tr.nowsub、nowsub-translate-bergamot.exe、bergamot.dll、ja-zh-onnx.exe、zh-ja-onnx.exe），按需复制到 `nowsub-data\modules`——全部位于 nowsub-data，已由 `persist: nowsub-data` 覆盖，无需额外 persist 项。升级验证：nowsubb 已从 0.2.29 升到 0.2.31（用户更新；静态核对资产 64,328,480 字节、digest `6e41e25b…` 与清单一致），1.9G 模型完好；`scoop update` 只换版本目录、persist Junction 不变，已有模型不重新下载（仅上游模型版本更新时补下载新增项）。另核查到当前运行的两个 `nowsub-translate-bergamot` 进程来自开发目录 `E:\09.同步\02.系统\项目\nowsub\dist\test-runtime`（exe 名 nowsub.exe → 状态在 `%LOCALAPPDATA%\NowSub`，目前仅 nowsub.log），与两个 Scoop 包无关。两份清单 notes 已补充引擎持久化说明；README nowsub 更新列同步 2026-12-10。

- **修复 raptim 0.1.6 打包方式变更（2026-12-11）**：CI 告警 `[警告] raptim.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。上游 v0.1.6 把 Windows 资产从单 exe（`Raptim-0.1.5-windows-x64.exe`）改为 **portable zip**（`Raptim-0.1.6-windows-x64.zip`，6,419,055 字节，digest `b5bc1d35…`），并新增 source.zip / SHA256SUMS.txt；模板 `.exe` 家族不匹配，资产守卫按预期跳过。处理：url/autoupdate 改为 zip，hash 用 API digest；解包核对为扁平结构（`raptim.exe` 12,490,752 字节 + LICENSE + THIRD_PARTY_NOTICES.md），`bin`/快捷方式改为 `raptim.exe`，删除不再需要的 `pre_install` 重命名；版本 0.1.6。README 类型/版本/更新列同步（2026-12-11）。本机 `scoop update raptim` 实测通过：6.1MB 下载 → hash OK → 解压 → shim `raptim` / 快捷方式 Raptim 正常。

- **修复 dsh 0.3.0-rc.1 下载 404（2026-12-13）**：CI 告警 `[错误] dsh.json: 下载失败 HTTP Error 404`。上游 feed（nightly.yml）已更新到 `0.3.0-rc.1`（311,474,648 字节，releaseDate 2026-12-12，staging 30%），且新包只发布在 `/bin/win-x64/stable/` 路径；清单 autoupdate 仍用无 `stable/` 的旧模板 → CI 下载 404。处理：url/autoupdate 改为 `https://download.deepseek.com/dsh-desk/bin/win-x64/stable/deepseek-harness-$version-win-x64.exe`；下载实测 sha512 与 feed 的 base64 完全一致，sha256 `e0e8f12f…` 写入清单；notes 更新（feed 当前为 stable 渠道、路径改为 stable/）。解包核对：外层 exit 0 → `$PLUGINSDIR\app-64.7z`（310,260,044 字节）→ 内层 exit 0、8032 文件/1.18GB、`DeepSeek Harness.exe`（246,534,640 字节）齐全。README 类型（stable 直链）/版本/更新列同步。未本地安装。

- **egolite 升级 0.6.4.33 → 0.6.5.30（2026-12-13）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属预期（上游已出新版，自托管资产未生成）。手动触发「打包 egolite」workflow（run 49036947226，`gh run watch` 等待完成，结论 success）→ 上传 `egolite-0.6.5.30.7z`（171,220,739 字节，sha256 `fdd59f74…`，workflow 日志与 release API digest 一致）→ 清单 version/url/hash 同步、README 本地表版本/更新列（2026-12-13）同步。未本地安装实测。

- **--add 资产交互选择（★ 勾选，默认第 1 项）（2026-12-13）**：新增 `pick_assets_interactive()`：`--add` 列出 Windows 资产优先级后，本地终端进入仿 strm 的选择界面（`[⭐]/[  ] [分数] 文件名`，光标反显；↑/↓ 移动、PgUp/PgDn 翻页、空格勾选、a 全选/清空、回车确认、Esc 取消）；选 1 个=单选、多个=多选，**未勾选直接回车=默认第 1 项（最高优先级）**，Esc 回退原自动选择（各架构各自最优）。确认后按所选资产重建 `arch_sel`（同架构重复取优先级最高者并提示；通用包补齐缺失架构），多选生成 architecture 块；未交互时代码路径与原来完全一致。安全门控：仅 stdin/stdout 均为 TTY 时启用，CI/管道自动跳过；`--no-pick` 显式跳过，带 `--select` 时也不启用。按键模拟单测覆盖：空选回车→第 1 项、单选/多选/全选/Esc、同架构去重、通用补齐。CI 不受影响（`--all` 不经过 `add_manifest()`）；README 制作流程补充说明。未在真实 TUI 跑（仅按键模拟）。

- **新增收录 kurocat（KuroCat 5.2.4）（2026-12-13）**：第三方官方 `qianyiai/KuroCat`（MIT，约 3.3k stars），免费开源的 3D/2D 桌面打字猫宠物与 AI 陪伴（Bongo Cat 替代；Rust/Tauri，多平台）。用户提供 `bucket/kurocat.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v5.2.4`（2026-12-12）为 latest 正式版；资产 `KuroCat-5.2.4-x64-setup.exe`（6,498,759 字节）digest `sha256:f5415316…` 与清单 hash **逐字一致**；license MIT 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `KuroCat-$version-x64-setup.exe` 与资产命名一致；字段齐全（pre_install 外层 7z + `app-*.7z` 解包，bin/shortcuts `KuroCat.exe`，仅 x64）。未下载/未安装。README 第三方表置顶 + 全表重编号（109→110），计数 195→196。

- **新增收录 winrust（WinRust 0.8.2）（2026-12-13）**：第三方官方 `Lemxy/WinRust`（Apache-2.0，约 4.7k stars），Rust 编写的 Windows 外壳替代（任务栏、文件管理器、NTFS 搜索、任务管理器、磁盘清理）。用户提供 `bucket/winrust.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.8.2`（2026-12-13）为 latest 正式版；资产 `WinRust.exe`（12,809,216 字节）digest `sha256:36b06af7…` 与清单 hash **逐字一致**；license Apache-2.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `v$version/WinRust.exe` 与资产命名一致；字段齐全。注意：上游 WinRust.exe 是**交互式安装器**（Express/Custom、创建还原点/计划任务、可替换 Explorer Shell），清单按用户验证的形态仅提供 exe + shim/快捷方式，首次运行由安装器完成安装；README 类型标注「交互式安装器」。未下载/未安装。README 第三方表置顶 + 全表重编号（110→111），计数 196→197。

- **新增收录 ghx（ghx 2.0.3）（2026-12-15）**：第三方官方 `zsh-cn/ghx`（MIT，约 46 stars），GitHub 加速器。用户提供 `bucket/ghx.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v2.0.3`（2026-12-12）为 latest 正式版（v2.0.0 为 Pre-release、其余为旧版）；资产 `ghx.zip`（18,507,241 字节）digest `sha256:16f97e89…` 与清单 hash **逐字一致**；license MIT 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `v$version/ghx.zip` 与资产命名一致；字段齐全（extract_dir `ghx`，bin/shortcuts `ghx.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（111→112），计数 197→198。

- **cmm-plus 升级 1.9.1（解除 1.8.1 固定，修复验证）（2026-12-15）**：上游 v1.9.1（2026-12-05）修复 1.9.0 便携版要求 Explorer Medium 完整性、UAC 关闭/内置 Administrator 无法启动的问题（issue #155）：源码确认 `PortableInteractiveUser.cs` → `DesktopUserIdentity.cs` 重构后删除了 `S-1-16-8192` 完整性校验，只校验当前会话桌面 Shell 归属与用户身份；剩余 Medium 令牌检查仅在 `ExecutionToken.cs` 用于深入分析子进程降权。清单更新：version 1.9.1、checkver 恢复 `github: PLFJY/ContextMenuMgr`（取消固定脚本）、三架构 url/hash 改为 `ContextMenuMgrPlus-1.9.1-<arch>-self-contained-portable.exe`（官方 API digest 与 release 说明 SHA256 一致：x64 `9805f7be…` / x86 `db005192…` / arm64 `c53ba493…`）、autoupdate 模板同步 `.exe`、`pre_install` 重命名固定为 `ContextMenuManagerPlus.exe`、notes 更新。本机实测：`scoop update cmm-plus` 1.8.1 → 1.9.1 hash OK、重命名完成；首次启动失败——新校验要求 `GetShellWindow()` 归属 `explorer.exe`，当时本机 topbar/reshell shell 替换使 Progman 属于 `ShellAppRuntime.exe`（报「无法确认桌面用户身份」，非旧 UAC 问题）；重启恢复原生 Explorer Shell 后再次启动成功：`右键菜单管理器` 窗口正常响应，无报错。README 类型/版本/更新列同步（多架构 self-contained portable exe / 1.9.1 / 2026-12-15）。

- **新增收录 letrecovery（LetRecovery 2026.11.14）（2026-12-15）**：第三方官方 `NORMAL-EX/LetRecovery`（license NOASSERTION，约 3.3k stars），免费开源的 Windows 系统重装工具（官网 letrecovery.net）。用户提供 `bucket/letrecovery.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `2026.11.14`（2026-11-14）为 latest 正式版；资产 `LetRecovery.7z`（227,978,123 字节）digest `sha256:90b11747…` 与清单 hash **逐字一致**（另有 Setup-x64.exe 253MB）；license NOASSERTION 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `$version/LetRecovery.7z` 与资产命名一致（tag 无 v 前缀）。**字段修正**：原清单缺 bin/shortcuts 且 notes 为占位文字——据上游 README（主程序 `LetRecovery.exe`）与 build-and-release.yml（`Push-Location .\pkg; 7z a ..\LetRecovery.7z .\*` 扁平打包，根目录即 LetRecovery.exe）补 `bin: LetRecovery.exe`、`shortcuts: [["LetRecovery.exe","LetRecovery"]]`、homepage 补 `https://`、notes 改为真实说明（含官方渠道提醒：GitHub `letrecovery` 组织为仿冒木马）。未下载/未安装。README 第三方表置顶 + 全表重编号（112→113），计数 198→199。

- **回退 HTML 表格 + 精简类型列为短标签（2026-12-16）**：用户反馈 HTML 表格无效 → `git revert cddf992` 恢复 README 原 Markdown 表格及 `_parse_readme_table` / `sync_readme_after_update` / CI 内联同步 / SKILL 原逻辑（本地 tools 同步恢复）。同时把两张清单表的「类型」列精简为统一短标签（88 种 → 27 种，最长字宽 118→17）：「单 exe 手动安装」→「单 exe 安装」、各 zip/portable zip 变体→「zip 便携」/「多架构 zip 便携」、解包类→「NSIS 解包」/「Inno 解包」/「Tauri 解包」/「多架构 … 解包」、「MSI 安装」「静默安装」「安装器注册」「自托管 exe」等；199 行中 196 行类型列变化，其余列逐字未动。`--check`、结构单测、`tools/sync_readme_versions.py --check` 均通过。

- **移除 sumail（2026-12-16）**：作者已将 `w3c0929/sumail-releases` 设为私有（`gh api` 确认 private=true），公共用户无法 checkver/下载 → 按用户要求删除 `bucket/sumail.json`；README 第三方表移除该行并重编号 1..112，计数 199→198（第三方 113→112，本地 86 不变）。`--check` 一致。

- **新增收录 deskbox（DeskBox 1.6.3）（2026-12-18）**：第三方官方 `Tianyu199509/DeskBox`（GPL-3.0，约 11.4k stars），免费开源的 Windows 桌面整理工具（WinUI 3 原生风格小组件，官网 deskbox.fun）。用户提供 `bucket/deskbox.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v1.6.3`（2026-12-17）为 latest 正式版；资产 `DeskBox_Setup_1.6.3_x64.exe`（41,543,336 字节）digest `sha256:0b2d5479…` 与清单 hash **逐字一致**（同 release 另有 arm64 版）；license GPL-3.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `DeskBox_Setup_$version_x64.exe` 与资产命名一致；字段齐全（`innosetup: true`，bin/shortcuts `DeskBox.exe`，仅 x64）。未下载/未安装。README 第三方表置顶 + 全表重编号（112→113），计数 198→199。

- **新增收录 kwikpaste（快贴 KwikPaste 2.1.1）（2026-12-18）**：第三方官方 `ManSanDADADA/KwikPaste`（Apache-2.0，约 87 stars），本地优先的跨平台剪贴板管理器（Rust + GPUI 原生 UI，无 WebView；官网 paste.fastthree.com）。用户此前已安装并确认验证——按规则 28 **仅静态检查**：JSON 合法；release `v2.1.1`（2026-12-17）为 latest 正式版；资产 `KwikPaste_2.1.1_x64_portable.zip`（9,503,120 字节）digest `sha256:d5c0d086…` 与清单 hash **逐字一致**（另有 arm64 便携 zip 未收录）；license Apache-2.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `KwikPaste_$version_x64_portable.zip` 与资产命名一致；extract_dir `KwikPaste`、bin/shortcuts `KwikPaste.exe` 与本机安装一致。**修正**：补 `"persist": "data"`（上游 portable.txt 使历史/设置/日志存于程序旁 data，原先落在版本目录升级会丢）并加 notes；本机先复制 `apps\kwikpaste\current\data` → `persist\kwikpaste\data` 再卸载重装，`current\data` 已为指向 persist 的 Junction、原有数据（logs/prod）保留。README 第三方表置顶 + 全表重编号（113→114），计数 199→200。

- **修复 vmware 26H2 资产命名变更（2026-12-18）**：CI 告警 `[警告] vmware.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。上游 26H2（2026-12-17）资产改为 `VMware-Workstation-Full-26H2-25993741.exe`（+ Linux `.bundle`），不再带旧模板里的 `u1-25688693` 后缀。处理：url/hash 同步为 26H2 exe（279,730,976 字节，digest `sha256:4ea3df5b…`）；autoupdate 模板改为 `VMware-Workstation-Full-$version-25993741.exe`（构建号随版本变化，`_norm_base` 数字归一化可匹配未来构建号，已验证 26H3 假想资产可命中）；notes 更新。README 行版本/更新列同步（26H2 / 2026-12-18）。未下载/未安装。

- **egolite 升级 0.6.5.30 → 0.6.5.36（2026-12-18）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属预期（上游新版，自托管资产未生成）。触发「打包 egolite」workflow（run 50224361492，`gh run watch` 等待完成，success）→ 上传 `egolite-0.6.5.36.7z`（171,215,110 字节，sha256 `0449c5e5…`，workflow 日志与 release API digest 一致）→ 清单 version/url/hash 与 README 本地表版本/更新列（2026-12-18）同步。未本地安装实测。

- **新增收录 tailremote（TailRemote 2.2.0）（2026-12-19）**：第三方官方 `LewisOrton/tailremote`（AGPL-3.0，约 11.2k stars），极速远程桌面（约 0.5 MB 原生宿主，超低延迟，基于 Tailscale & 局域网；官网 tailremote.com）。用户提供 `bucket/tailremote.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v2.2.0`（2026-12-16）为 latest 正式版；资产 `TailRemote-2.2.0-windows-x64.zip`（633,528 字节）digest `sha256:8660e1db…` 与清单 hash **逐字一致**；license AGPL-3.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `TailRemote-$version-windows-x64.zip` 与资产命名一致；字段齐全（extract_dir `TailRemote`，bin/shortcuts `TailRemote.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（114→115），计数 200→201。

- **新增收录 mypic（MyPic 1.0.4）（2026-12-19）**：第三方官方 `hippo-yf/MyPic`（GPL-3.0，约 30 stars），面向 Windows 11 x64 的便携图片查看器。用户提供 `bucket/mypic.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `1.0.4`（2026-12-18）为 latest 正式版（tag 无 v 前缀）；资产 `MyPic-1.0.4-Windows-x64-Portable.zip`（1,542,333 字节）digest `sha256:c504df84…` 与清单 hash **逐字一致**；license GPL-3.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `$version/MyPic-$version-Windows-x64-Portable.zip` 与资产命名一致；字段齐全（bin/shortcuts `MyPic.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（115→116），计数 201→202。

- **资产过滤修复（.js/.css）+ 新增收录 mamekeynote（MameKeyNote 0.2.7）（2026-12-19）**：用户运行 `--add` 时选择列表里 `main.js`（0 分）、`styles.css`（0 分）排在真正的 `MameKeyNote_0.2.7_x64-setup.exe`（-8 分）前。根因：`is_windows_asset` 未排除网页源码后缀。修复：排除 `.js .mjs .cjs .jsx .ts .tsx .css .scss .sass .less .vue .svelte .htm .php`，`score_asset` 防御性兜底同步 -100；本地 `tools/test_guards.py` 补用例，模拟 MameKeyNote 资产只剩 setup exe。随后用户生成的 `bucket/mamekeynote.json` 收录（用户确认已验证，规则 28 仅静态检查）：release `0.2.7`（2026-12-17）latest 正式版（tag 无 v 前缀）；资产 `MameKeyNote_0.2.7_x64-setup.exe`（3,365,364 字节）digest `sha256:37e019c8…` 与清单 hash **逐字一致**；license MIT 与仓库一致；autoupdate 模板 `$version/MameKeyNote_$version_x64-setup.exe` 匹配；`bin: mamekeynote-desktop.exe` 与上游 `apps/desktop/src-tauri/Cargo.toml` 包名 `mamekeynote-desktop` 一致；pre_install 解包 NSIS（app-*.7z / 外层 7z）；description 由占位文字改为实际简介。README 第三方表置顶 + 全表重编号（116→117），计数 202→203。

- **新增收录 recomplauncher（RecompLauncher 0.95.0-beta.2）（2026-12-19）**：第三方官方 `elripalda/RecompLauncher`（GPL-3.0，约 6.4k stars），PC recomps 启动器：一站式查找、安装、更新并启动 PC 重编译游戏。用户提供 `bucket/recomplauncher.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.95.0-beta.2`（2026-12-12）为最新（Pre-release；仓库只发 prerelease，`/releases/latest` 404，脚本 `get_latest_release` 已有 prerelease 回退兼容，`--dry-run` 0 更新）；资产 `RecompLauncher_0.95.0-beta.2_x64-setup.exe`（15,444,720 字节）digest `sha256:e0942b4e…` 与清单 hash **逐字一致**；license GPL-3.0 与仓库一致；autoupdate 模板 `v$version/RecompLauncher_$version_x64-setup.exe` 匹配（tag 带 v）；字段齐全（pre_install 解包 NSIS 的 app-*.7z / 外层 7z，bin/shortcuts `recomplauncher.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（117→118），计数 203→204。

- **新增收录 obscura（Obscura 0.2.9）（2026-12-21）**：第三方官方 `h4ckf0r0day/obscura`（Apache-2.0，约 42.2k stars），面向 AI Agent 与网页抓取的无头浏览器（官网 obscura.sh）。用户提供 `bucket/obscura.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.2.9`（2026-12-10）为 latest 正式版；资产 `obscura-x86_64-windows-stealth.zip`（77,485,831 字节）digest `sha256:be01f311…` 与清单 hash **逐字一致**（同 release 另有 windows/no-render/stealth 变体与多平台包）；license Apache-2.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `v$version/obscura-x86_64-windows-stealth.zip` 与资产命名一致；字段齐全（bin/shortcuts `obscura.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（118→119），计数 204→205。

- **--fill-bin/--dl 支持 7z 探测补全（2026-12-21）**：用户 `--add ... --dl` 选到 `DotIsle-5.6.2-Portable.7z` 时报「--fill-bin 仅支持 zip 类清单」。新增 `list_archive_files()`：zip 用 zipfile，7z 用 `7z l -slt -ba -sccUTF-8`（`find_7z()` 定位 7z；`Attributes` 含 D 判目录，路径归一 `/`）；`fill_bin_manifest` / `_fill_bin_from_url` / `finalize_direct_manifest` 的压缩包探测统一改用它，7z 与 zip 走同一套 exe 选择 / extract_dir / autoupdate 模板逻辑。exe 候选过滤 `_is_helper_exe`（updater/uninstall/7z 等）并按文件名长度排序（DotIsle 包内 `DotIsle.Updater.exe` 按字母序排第 1，主程序是 `LyricIsland.exe`）。实测 DotIsle 7z：清单模式与 URL 模式均成功，候选为 `LyricIsland.exe`、`LyricIsland.Center.exe`；`bucket/dotisle.json` 已补全（extract_dir `DotIsle-5.6.2`、autoupdate extract_dir `DotIsle-$version`、bin/shortcuts `LyricIsland.exe`）待用户安装验证。本地 `tools/test_fill_bin.py` 补 7z 列表/助手 exe 用例，与 `test_guards.py` 全过。

- **新增收录 dotisle（DotIsle 点屿 5.6.2）（2026-12-21）**：第三方官方 `Heiamer/DotIsle`（MIT，约 146 stars），点屿：Windows 桌面歌词、音乐控制与通知提醒（原生 C++23 灵动岛/桌搭伴侣）。用户 `--add ... --dl` 生成 `bucket/dotisle.json` 并确认已验证（规则 28 仅静态检查）：release `v5.6.2`（2026-12-17，latest 正式版）；资产 `DotIsle-5.6.2-Portable.7z`（19,224,124 字节）digest `sha256:63473159…` 与清单 hash **逐字一致**（`--fill-bin` 下载实测同 hash）；license MIT 与仓库一致；autoupdate 模板 `v$version/DotIsle-$version-Portable.7z` 匹配；7z 探测补全：`extract_dir: DotIsle-5.6.2`（模板 `DotIsle-$version`）、主程序 `LyricIsland.exe`（过滤 `DotIsle.Updater.exe` 助手，上游 README 确认双击 LyricIsland.exe 运行），bin/shortcuts `LyricIsland.exe`。README 第三方表置顶 + 全表重编号（119→120），计数 205→206。

- **新增收录 reimsgo（Reims-Go 0.3.1-alpha.5）（2026-12-21）**：第三方官方 `Nwflower/Reims-Go`（Apache-2.0，约 5.1k stars），在 x86 Windows 上运行带 GPU 图形加速的 macOS 虚拟机启动器（官网 reims.dev）。用户提供 `bucket/reimsgo.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.3.1-alpha.5`（2026-12-20，Pre-release）资产 `reims-go-v0.3.1-alpha.5-windows-amd64.zip`（10,324,114 字节）digest `sha256:26eb9b75…` 与清单 hash **逐字一致**；license Apache-2.0 与仓库一致。**修正**：① 默认 `github` checkver 取「最新正式版」= v0.3.0（2026-12-12），会把清单从 alpha.5 降级 → `checkver.tag_regex: "^v(\\d+\\.\\d+\\.\\d+(?:-[0-9A-Za-z.-]+)?)$"`（含 alpha 预发布、排除 `dev` / `arm-preview-*` 等非版本 tag；`--dry-run` 0 更新）；② `bin`/快捷方式原为带版本号 `reims-go-v0.3.1-alpha.5-windows-amd64.exe`，升级后会失配 → `pre_install` 通配重命名为固定 `reims-go.exe`，bin/shortcuts 同步；③ homepage 补 `https://`。README 第三方表置顶 + 全表重编号（120→121），计数 206→207。

- **新增收录 concat（Concat 0.2.14）（2026-12-21）**：第三方官方 `jub0t/Concat`（AGPL-3.0，约 28.9k stars），开源版 CapCut 替代：视频剪辑（带 MCP；官网 concatapp.com）。用户提供 `bucket/concat.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.2.14`（2026-12-09）为 latest 正式版；资产 `Concat-0.2.14-windows-x86_64-setup.exe`（107,713,401 字节）digest `sha256:a176fe87…` 与清单 hash **逐字一致**（同 release 另有 windows msi 与多平台包）；license AGPL-3.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `v$version/Concat-$version-windows-x86_64-setup.exe` 与资产命名一致；字段齐全（`innosetup: true`，bin/shortcuts `concat.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（121→122），计数 207→208。

- **新增收录 framerust（Frame Rust 2.3.3）（2026-12-21）**：第三方官方 `aliumutidiz/frame-rust`（license NOASSERTION，约 1.1k stars），轻量级 Windows 10/11 动态壁纸引擎（Rust 编写：支持 Wallpaper Engine 场景、Live2D Cubism 3/4/5、视频、网页与应用）。用户提供 `bucket/framerust.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v2.3.3`（2026-12-21）为 latest 正式版；资产 `frame-rust-v2.3.3-win64-portable.zip`（52,202,293 字节）digest `sha256:f7cb0ebd…` 与清单 hash **逐字一致**（同 release 另有 win64-setup.msi）；license NOASSERTION 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `v$version/frame-rust-v$version-win64-portable.zip` 与资产命名一致；字段齐全（bin/shortcuts `frame-rust.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（122→123），计数 208→209。

- **修复 ecopaste 2.1.0 资产改名（2026-12-22）**：CI 告警 `[警告] ecopaste.json: 64bit/arm64 架构无法匹配，标记待删` → 资产守卫跳过。上游 v2.1.0（2026-12-21）Windows 资产改名：`EcoPaste_$version_x64-setup.exe` → `ecopaste-$version-windows-x64-setup.exe`（arm64 同理 `ecopaste-$version-windows-arm64-setup.exe`），仓库也从 ayangweb/EcoPaste 迁到 EcoPasteHub/EcoPaste。清单：version 2.1.0、64bit/arm64 url+hash 按 API digest 更新（x64 `sha256:a91a4f30…` / arm64 `sha256:ffd2be65…`）、autoupdate 模板同步新命名。README 行版本/更新列同步（2.1.0 / 2026-12-22）。

- **cinetry 不自动更新排查与修复（2026-12-22）**：用户反馈未更新到最新版。根因：上游 0.9.0.3 / 0.9.0.4 均标记 Pre-release，GitHub `/releases/latest` 仍返回正式版 0.8.6，默认 `github` checkver 认为无更新（CI 无任何报错）。修复：`checkver.tag_regex: "^(\\d+(?:\\.\\d+)+)$"` 纳入预发布数字 tag；升级到 0.9.0.4（资产 `Cinetry_0.9.0.4+53_windows.zip`，54,903,358 字节，digest `sha256:80ec02f8…`），autoupdate 模板构建号 +50 → +53；已模拟 0.9.0.5+54 可被数字归一化匹配。`--dry-run` 0 更新。README 行版本/更新列同步（0.9.0.4 / 2026-12-22）。

- **egolite 升级 0.6.5.36 → 0.6.5.39（2026-12-22）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属预期；触发「打包 egolite」workflow（run 51041189472，success）→ 上传 `egolite-0.6.5.39.7z`（171,201,808 字节，sha256 `95740f54…`，workflow 日志与 release API digest 一致）→ 清单 version/url/hash 与 README 本地表版本/更新列（2026-12-22）同步。未本地安装实测。

- **修复 minidock 4.0.0 改名（单 exe 资产）（2026-12-24）**：CI 告警 `[警告] minidock.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。上游 v4.0.0（2026-12-23）资产再次改版：`MiniDock-4.0.0-portable.zip` → 单 exe `MiniDock-4.0.0.exe`（1,037,312 字节，digest `sha256:1bb56c9a…`）；同 release 另有 `-source.zip` 与 `-UPX.zip`（不取）。处理：url/autoupdate 改为 `MiniDock-$version.exe`，hash 按 API digest；`pre_install` 通配重命名继续适用（`MiniDock*.exe` → 固定 `MiniDock.exe`），bin/shortcuts 不变；notes 更新。README 类型（zip 便携 → 单 exe）/版本（4.0.0）/更新列（2026-12-24）同步。未下载/未安装。

- **新增收录 moli（Moli 1.1.35）（2026-12-24）**：第三方官方 `lexmount/moli`（Apache-2.0，约 25.5k stars），面向 AI Agent 的无头浏览器（Rust 编写，轻量、快速、高兼容；官网 browser.lexmount.com）。用户提供 `bucket/moli.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `v1.1.35`（2026-12-23）为 latest 正式版；资产 `moli-x86_64-pc-windows-msvc.zip`（48,200,633 字节）digest `sha256:301b89a7…` 与清单 hash **逐字一致**（同 release 另有 arm64 Windows 与多平台包、installer 脚本）；license Apache-2.0 与仓库一致；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `v$version/moli-x86_64-pc-windows-msvc.zip` + extract_dir `moli-v$version-x86_64-pc-windows-msvc` 与资产/解压目录一致；字段齐全（bin/shortcuts `moli.exe`）。未下载/未安装。README 第三方表置顶 + 全表重编号（123→124），计数 209→210。

- **修复 winshun 卸载卡在 pre_uninstall（2026-12-26）**：用户 `scoop uninstall winshun` 停在 `Running pre_uninstall script...` 无响应。根因：`pre_uninstall` 调 `Start-Process $exe --uninstall-cleanup -Wait`，而 WinShun 清理时会重启 Explorer（新 explorer.exe 常驻）；**PowerShell 7 的 `Start-Process -Wait` 会等待整个进程树（含后代进程）**（本机实测：`cmd /c start /b ping` 后代存活约 5.4s 时 `-Wait` 等满 5.4s；`-PassThru` + `.WaitForExit()` 只等直接进程，45ms 返回）→ 永远等不到重启后的 explorer.exe 退出。清理本身已成功完成（`%TEMP%\winshun-cleanup.txt` 已写出、资源管理器已重启、报告文件未被占用、WinShun 进程已退出）。修复：`pre_uninstall` 改为 `$proc = Start-Process $exe -ArgumentList '--uninstall-cleanup' -PassThru -WindowStyle Hidden -RedirectStandardOutput $report` + `$proc.WaitForExit()`（只等 WinShun 自己）；同步修正本机已安装副本 `apps\winshun\current\scoop-manifest.json`——Scoop 卸载读取安装目录内的清单副本而非 bucket 清单。版本与 README 计数不变。

- **修复 ghx 2.3.1 解压失败（extract_dir 失效）（2026-12-26）**：用户 `scoop update ghx`（2.0.3 → 2.3.1）报 `Could not find 'ghx'! (error 16)`。根因：上游 2.3.1 的 `ghx.zip` 从「`ghx/` 顶层目录 + 内容」（2.0.3）改为**扁平结构**（根目录直接 `ghx.exe` + `_internal/`，共 988 项，7zip.log：Files: 0），清单 `extract_dir: "ghx"` 找不到目录。修复：删除 `extract_dir`；`bin`/`shortcuts`（`ghx.exe`）与 autoupdate 模板不变；hash `9f8bb674…` 与缓存包 sha256 实测一致。本机复现并验证修复：`scoop install ghx` 触发 Repair 还原 2.0.3 → `scoop update ghx` 成功（Loading from cache → Extracting Done → 2.3.1 installed，shim/快捷方式已创建，安装目录干净）。README 版本/日期列 CI 已同步（2.3.1 / 2026-12-26），无需改动。

- **新建 handy/ 收纳个人随手工具（2026-12-26）**：按用户要求新建 `handy/` 子目录存放与仓库机制无关的随手工具（`symlink.bat` 第【3/3】步 `for %%F in ("%SOURCE_DIR%\*.bat")` 只扫仓库根、非递归，子目录的 bat/ps1 不会被链接进 `D:\scoop\shims`，也不被 CI/恢复脚本扫描；`.gitignore` 未忽略该目录）。`git mv` 迁入 10 个文件：`Install-FontSystemWide.ps1`、`获取所有权.ps1` + `获取所有权.ps1使用说明.md`、`win11右键菜单转win10菜单.bat`、`sync-chrome-to-ego.bat` + `.ps1`（bat 用 `%~dp0` 调同目录 ps1，成对移动可用）、`cd-comfyui.bat`、`cd-models.bat`、`down-node.bat` + `down-node.py`（bat 用 `%~dp0down-node.py`）。同步删除 `D:\scoop\shims` 里 5 个指向旧根目录路径的 `.bat` 软链（cd-comfyui / cd-models / down-node / sync-chrome-to-ego / win11右键菜单转win10菜单）；根目录仅保留 `myscoop-update.bat`（shim 仍有效）及仓库核心 `manifest.ps1` / `download.ps1` / `config.json` / `symlink.bat` / `myscoop-update.py` / `restore-scoop-backup.ps1` / `智能模式Scoop(3).ps1`。README 同步更新（6.1 标题与路径、6.2【3/3】说明与部署方式、第七章表格、第八章路径、目录树新增 handy/ 块及各项用途）。版本次数与收录计数不变，`--check` 通过。

- **handy/ 新增 VMware Workstation 一键汉化脚本（2026-12-26）**：用户将 `handy/VMwareWorkstation-OneClick-ZH-v1.2.4.bat`（2,573,751 字节，用户自放，未改动）放入 handy 目录。脚本为 Dylan37670《VMwareWorkstation One-Click Chinese Localization Tool》v1.2.4（GPL-3.0-only，https://github.com/Dylan37670/VMware-Workstation-Hanhua-Tool）：bat 头部从自身 `__DSH_PAYLOAD__` 起提取 base64 内嵌 PowerShell 载荷到 `%TEMP%` 执行（内嵌汉化包、无需联网、自动检测 VMware 并请求 UAC）；放任意本地目录双击即可。`handy/` 不参与 `symlink.bat`（不会被链接到 shims），故无需清理 shim。README 目录树 handy 块补该行；版本次数与收录计数不变，`--check` 通过。

- **egolite 升级 0.6.5.39 → 0.6.6.28（2026-12-27）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属预期（上游发新版本，自托管资产未生成）。下载官方安装器读取 FileVersion 确认上游 `0.6.6.28`；触发「打包 egolite」workflow（run 52057580799，success，pack 6m36s）→ 上传 `egolite-0.6.6.28.7z`（239,805,950 字节，sha256 `0a0bf83e…`，workflow 日志与 release API digest 一致）→ 清单 version/url/hash 与 README 本地表版本/更新列（0.6.6.28 / 2026-12-27）同步。未本地安装实测。

- **修复 ghx 2.3.2 资产改名（2026-12-27）**：CI 告警 `[警告] ghx.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。上游 v2.3.2（2026-12-26）Windows 资产改名：`ghx.zip`（2.3.1）→ `ghx-v2.3.2.zip`（14,686,332 字节，digest `sha256:7d630ddf…`）。处理：url/autoupdate 模板改为 `ghx-$version.zip`，hash 按 API digest（本地下载实测 sha256 一致）；zip 仍为扁平结构（根 `ghx.exe` + `_internal/`，共 950 项，与 2.3.1 相同），保持无 `extract_dir`；bin/shortcuts 不变。README 行版本/更新列同步（2.3.2 / 2026-12-27）。未本地安装实测。

- **新增收录 javsub（jav-sub 1.1.9，fork 修改版）（2026-12-27）**：第三方官方 `sexlyf/jav-sub`（Apache-2.0，上游为 jaykwok/jav-sub），为日语视频一键生成日文/中文/双语 SRT 字幕的桌面工具（NVIDIA GPU 本地识别/翻译；清单描述为「基于官方jav-sub修改部分功能后的版本」）。用户提供 `bucket/javsub.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；仓库非 fork、非 archived、license Apache-2.0 与清单一致；release `v1.1.9`（2026-12-27）为 latest 正式版；资产 `jav-sub-windows-x64.zip`（144,054,101 字节）digest `sha256:77f69ee8…` 与清单 hash **逐字一致**（同 release 另有 `jav-sub-update.zip` 更新包、`.sha256` 校验文件与 `release-manifest.json`，未选）；checkver `github` 取 latest 不会被改坏；autoupdate 模板 `v$version/jav-sub-windows-x64.zip` 与资产命名一致；`extract_dir: jav-sub`、bin/shortcuts `jav-sub.exe` 按用户已验证保留。未下载/未安装。README 第三方表置顶 + 全表重编号（124→125），计数 210→211。

- **javsub 增加 persist 并迁移现有数据（2026-12-27）**：按用户要求，把 `D:\scooppps\javsub\current` 下已有内容的 `config`、`models`（7.3G）、`outputs`、`cache` 迁到 `D:\scoop\persist\javsub`。处理：① `bucket/javsub.json` 增加 `"persist": ["config", "models", "outputs", "cache"]`，并同步补到本机已安装副本 `current\scoop-manifest.json`（供以后 `scoop cleanup`/`uninstall` 按 persist 正确解除 junction，避免旧版本目录删除时误伤持久数据）；② 确认 javsub 已退出（21:02 翻译任务已完成、进程已结束）后运行 `scoop reset javsub`，由 Scoop `persist_data` 移动目录并创建 4 个目录 junction（`current\<name>` → `persist\javsub\<name>`，已验证 LinkType=Junction、内容完整：config 配置文件、models 模型 7.3G、outputs 字幕产物、cache）。**未纳入 persist**：`.venv`（91M）、`.python`（64M，`pyvenv.cfg` home 与 `.python` 内链接写死 `....1.9\...` 绝对路径，跨版本会失效，升级后由 `jav-sub.exe` 自动重建）；`logs`/`tmp` 也保持不持久化。注意：应用自己的「存储与清理」为防误删对 reparse point 目录 fail-closed，junction 后 models/outputs/cache 的清理/大小统计可能跳过；正常读写、识别与翻译不受影响。版本次数与收录计数不变，`--check` 通过。

- **修复 netcatty 2.0.0 资产改名（转 Rust 原生 + zip 便携）（2026-12-28）**：CI 告警 `[警告] netcatty.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。上游 v2.0.0（2026-12-27）为首个稳定 Rust 桌面版（不再内置 Electron 运行时）：旧模板 `Netcatty-$version-portable-win-x64.exe` 不再存在，改为 `Netcatty-$version-win-x64.zip`（67,691,776 字节，digest `sha256:aa3d425c…`；另有 `-win-x64.exe` 安装器、`.blockmap` 等不取）。处理：url/autoupdate 改为 `Netcatty-$version-win-x64.zip`，hash 按 API digest（本地下载实测 sha256 与上游 SHA256SUMS 均一致）；删除 NSIS 解包 `pre_install`（zip 根目录直接 `Netcatty.exe` + `resources/`，无顶层目录，无需 extract_dir）；`persist: data` 保留（上游 README 确认 zip 版在 exe 同目录 `data` 存放 profile）；notes 更新为 2.0.0 说明（含从 1.2.x Electron 升级的备份提示）。README 行同步（类型 NSIS 解包→zip 便携 / 2.0.0 / 2026-12-28）。本机未更新（本地仍为 1.2.3），未安装实测。

- **回退 netcatty 到 1.2.4：上游撤下 v2.0.0 release 导致 404（2026-12-28）**：用户反馈重装 netcatty 时镜像测速全部 0.00 MB/s 并回退直连。排查结论：**非本机网络故障**（系统 WinHTTP/IE 代理均为直连、hosts 无相关静态项；同一网络下 v1.2.4 镜像测速 62 MB/s 正常）——上游 `binaricat/Netcatty` 在发布约 1 小时后**删除了 v2.0.0 的 release**（tag `v2.0.0` 的 git ref 尚在，但 releases API 404、`/releases/latest` 回到 v1.2.4，`Netcatty-2.0.0-win-x64.zip` 直链与全部镜像均返回 404 → Measure-UrlSample 取不到数据记 0.00 MB/s，直连兜底同样 404）。恢复：`bucket/netcatty.json` 完整还原为 1.2.4 旧配置（`Netcatty-1.2.4-portable-win-x64.exe` + hash `6eeae48d…` + NSIS 解包 `pre_install` + `persist: data` + 旧 notes），autoupdate 模板还原为 `Netcatty-$version-portable-win-x64.exe`；README 行还原为 `NSIS 解包 | 1.2.4 | 2026-10-10 | 2026-12-28`。本机 update 失败后残留空的 `apps\netcatty\2.0.0` 且无 current/shim（应用已被卸载）；已运行 `scoop install netcatty` 恢复 1.2.4（实测 hk.gh-proxy.org 62 MB/s，pre_install 解包成功、persist data 保留、shim 重建）。注：以后上游若重新发布 2.0.x（Rust 原生 zip `Netcatty-$version-win-x64.zip`）需再按新资产适配。

- **修复直连模式下 sysinternals 等 bucket 的代理 remote 残留（2026-12-30）**：用户选 0（直连）运行 `restore-scoop-backup.ps1` 后 `scoop bucket list` 显示 sysinternals 源仍是 `https://hk.gh-proxy.org/https://github.com/niheaven/scoop-sysinternals.git`。根因：选 0 只把 `$ghMirrors=@()`、`$useMirrors=$false`，不主动改写已存在的 bucket remote；main/extras/versions 有直连回切（nju→官方）、official 有 gitee→官方，但 sysinternals 只有 `if ($useMirrors) { Switch-BucketRemoteToPreferred ... }`（代理模式写入所选代理前缀 URL），缺 `if (-not $useMirrors)` 回切；`Repair-BucketRemote` 仅在当前 remote `ls-remote` 失败时才换源，代理 URL 可达便原样保留（非主人 myscoop 直连同样缺失；main/extras/versions/official 原直连正则只匹配 nju/gitee，遗留代理前缀也不回切）。修复（`restore-scoop-backup.ps1` 与 `智能模式Scoop(3).ps1` 同步）：① sysinternals / 非主人 myscoop 增加直连回切，正则 `^https?://[^/]+/https://github\.com/<owner>/<repo>\.git$` 匹配任意代理前缀 → 官方 git URL；② main/extras/versions 直连正则扩展为 `^(?:https?://mirror\.nju\.edu\.cn/|https?://[^/]+/https://github\.com/)`、official 扩展为 `^(?:https?://gitee\.com/|https?://[^/]+/https://github\.com/)`；`Switch-BucketRemoteTo` 维持「官方源可达才切、不可达保留原 remote 并提示」。验证：PowerShell Parser 两文件均 0 errors；正则实测匹配 gh-proxy.org / hk.gh-proxy.org 前缀、不匹配官方 URL。本机已将 `D:\scoop\buckets\sysinternals` remote 手动切回 `https://github.com/niheaven/scoop-sysinternals.git`（ls-remote 可达），`scoop bucket list` 显示官方源；两脚本已同步复制到 `E:\09.同步\04.安卓` 与 `E:\09.同步\07.脚本`（md5 一致）。README 恢复步骤（1.2 第 4 步）与代理选择影响范围说明同步更新。

- **egolite 升级 0.6.6.28 → 0.6.6.32（2026-12-31）**：CI 告警 `[错误] egolite.json: 下载失败 HTTP Error 404` 属预期（上游发新版本，自托管资产未生成）。下载官方安装器读取 FileVersion 确认上游 `0.6.6.32`；触发「打包 egolite」workflow（run 52791673334，success，pack 6m16s）→ 上传 `egolite-0.6.6.32.7z`（239,815,257 字节，sha256 `0700738d…`，workflow 日志与 release API digest 一致）→ 清单 version/url/hash 与 README 本地表版本/更新列（0.6.6.32 / 2026-12-31）同步。未本地安装实测。

- **修复 magpiee 资产改名（v0.7.2-hotfix-experimental 热修包，2026-12-31）**：CI 告警 `[警告] magpiee.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。上游 SAOG0721/Magpie 发布热修 release `v0.7.2-hotfix-experimental`（prerelease，2026-12-29），资产 `Magpie-Experimental-x64-072-hotfix.zip`（完整包 643,206,254 字节，digest `sha256:ddf1468e…`）与 `Magpie-Experimental-x64-072-hotfix-patch.zip`（3.5MB 覆盖补丁，不取）；旧模板 `v$version-experimental.1/Magpie-Experimental-x64.zip` 此前靠同名资产 `Magpie-Experimental-x64.zip` 匹配，新版资产带 `-072-hotfix` 后缀，模板/旧名/前缀重选（新旧公共前缀 `magpie-experimental-x64` 处两个资产平手且尾部非分隔符）/后缀重选均失败。处理：version 改为 `0.7.2-hotfix-experimental`，url/hash 指向完整热修包（digest 与 API 一致；Release 说明确认完整包解压为 `Magpie-Experimental-x64` 目录，extract_dir/bin/shortcuts 不变）；autoupdate 模板改为 `v$version/Magpie-Experimental-x64.zip`（tag 与 version 一致，后续常规 `vX.Y.Z-experimental` 可精确匹配，热修类命名若再现需再人工适配）。README 行同步（0.7.2-hotfix-experimental / 2026-12-31）。未下载/未安装。

- **新增收录 motty（Motty 0.5.23）+ motty-data 持久化迁移（2027-01-01）**：第三方官方 `t8y2/motty`（Apache-2.0，约 6.5k stars，官网 motty.page），SSH、SFTP、端口转发、VNC/RDP、AI 助手与 MCP 一体的原生桌面应用（Go + Viva，无 WebView；另提供 Docker 浏览器版）。用户提供 `bucket/motty.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；仓库非 fork、非 archived、license Apache-2.0 与清单一致；release `v0.5.23`（2026-12-31）为 latest 正式版；资产 `motty-0.5.23-windows-amd64.zip`（32,620,857 字节）digest `sha256:41ff5c6a…` 与清单 hash **逐字一致**（同 release 另有 windows-amd64-setup.exe 与 arm64 等，未选）；checkver `github` 取 latest 正常；autoupdate 模板 `v$version/motty-$version-windows-amd64.zip` 与资产命名一致；`bin`/快捷方式 `motty.exe` 按用户已验证保留。**persist 迁移**：`motty-data` 是便携数据目录（config.db 主机/设置/known hosts、session-logs.db、icons、logs、secrets-layout、vault.key 等；README.txt 明确与 motty.exe 同目录即便携模式）→ `bucket/motty.json` 增 `"persist": "motty-data"`，并同步补到本机安装副本 `current\scoop-manifest.json`；确认 motty 已退出后运行 `scoop reset motty`（Scoop `persist_data`）→ 原 `apps\motty\current\motty-data`（config.db 等已有内容）整体移至 `D:\scoop\persist\motty\motty-data` 并建 junction（已验证 LinkType=Junction、config.db/icons/logs 等完整保留，shim/快捷方式重建）。README 第三方表置顶 + 全表重编号（125→126），计数 211→212（第三方 125→126，本地 86 不变），新行日期 2027-01-01。

- **winc 增加 persist（data 目录）并迁移现有数据（2027-01-01）**：按用户要求，把 `D:\scoop\apps\winc\current\data`（设置/状态目录）迁到 `D:\scoop\persist\winc\data`。依据：上游 README 与 `data\README.txt` 明确便携 ZIP 将 settings/state/recent/backups 存于 winc.exe 同目录 `data`（否则回退 `%APPDATA%\winc` 与 `%LOCALAPPDATA%\winc`）；内容含 `state.json`（窗口/最近目录/会话/语言插件）、`telemetry.json`、`backups\`、`state.lock`、`winc-app.lock`。处理：`bucket/winc.json` 增 `"persist": "data"` 并同步补到本机安装副本 `current\scoop-manifest.json`；确认 winc 已退出后运行 `scoop reset winc`（Scoop `persist_data`）→ `data` 整体移至 persist 并建 junction（已验证 LinkType=Junction，state.json 等完整保留，shim/快捷方式已重建）。其余（`bin\`、`conpty.dll`、`OpenConsole.exe`、`winc-pty.exe`、`winc-server-Linux-x86_64`）为程序运行时随包更新，不持久化。版本次数与收录计数不变，`--check` 通过。

- **winc 许可证更正为 GPL-3.0（2027-01-01）**：清单原写 `Apache-2.0`，上游 `DEEIX-AI/Winc` 当前 GitHub API（`license: GPL-3.0`，GNU General Public License v3.0）与安装包内 `LICENSE` 文件（sha `f288702d…`）均已是 GPLv3，按最新上游改为 `"license": "GPL-3.0"`，同步更新本机安装副本 `current\scoop-manifest.json`。其余字段不变，`--check` 通过。

- **新增收录 fsunshine（Foundation Sunshine 2027.101.102732.杂鱼）+ 静态修正与 config 持久化（2027-01-01）**：第三方官方 `AlkaidLab/foundation-sunshine`（GPL-3.0，约 9.8k stars，官网 alkaidlab.com），Sunshine 增强分支（Moonlight 游戏串流主机：HDR10/HDR Vivid、虚拟显示器、高级音频、优化编码器与新控制面板；Windows 便携版 zip）。用户提供 `bucket/fsunshine.json` 并确认已安装测试——按规则 28 **静态检查并修正**：① release `v2027.101.102732.杂鱼`（prerelease，latest 正式版仍为 2026.1202）资产 `Sunshine.v2027.0101.Portable-x64.zip`（65,584,429 字节）digest `sha256:c45ed042…` 与清单 hash 一致；license GPL-3.0 与仓库一致；② **checkver 修正**：上游最新 2027.101 为 prerelease，`checkver.github` 走 `/releases/latest` 会取到旧正式版 2026.1202 导致下次 CI 降级/告警 → 增 `"tag_regex": "^v(\d+\.\d+\.\d+\.杂鱼)$"` 纳入 prerelease（releases 列表首个匹配 v2027.101.102732.杂鱼）；③ **autoupdate 修正**：原模板 `Sunshine.v$version.Portable-x64.zip` 与资产名（tag 含时间/杂鱼、资产只用日期 `v2027.0101`）不符 → 改为 `v$version/Sunshine.v2027.0101.Portable-x64.zip`（`_norm_base` 数字归一化可命中后续日期资产）；④ **persist 修正与迁移**：原 `"persist": "data"` 错误（上游启动说明与实测：settings/apps/credentials/配对/日志都在 `config` 目录，`data` 为空）→ 改为 `"persist": "config"`；关闭正在运行的 Sunshine（sunshine-gui.exe / sunshine.exe）后把 `current\config` 完整移至 `D:\scoop\persist\fsunshine\config` 并建 junction（已验证 LinkType=Junction、persist config 205M 21 项完整，清理旧空 `data` junction 与 `persist\fsunshine\data`），同步更新已安装副本 `current\scoop-manifest.json`；⑤ 按用户要求 notes 首条写明**首次运行前必须先运行便携目录里的 install_portable.bat（管理员确认）**，并提示便携版仅特殊需求/升级前备份 config；⑥ `extract_dir: Sunshine`、bin/shortcuts `sunshine.exe` 按用户已验证保留。README 第三方表置顶 + 全表重编号（126→127），计数 212→213（第三方 126→127，本地 86 不变），新行链接指向引用仓库（规则 22）。

- **handy/ms-gamebar 新增禁用/启用 Xbox Game Bar 脚本（2027-01-01）**：用户在 `handy/ms-gamebar/` 放入 `Run_As_Admin_Disable_Gamebar.bat`（614 字节，向 HKCR\ms-gamebar 与 HKCR\ms-gamebarservices 写 URL 协议并设 NoOpenWith / shell\open\command → 禁用 Game Bar）与 `Run_As_Admin_Enable_Gamebar.bat`（356 字节，恢复协议默认值并删除 NoOpenWith / shell 键 → 启用）。按 handy/ 归用户所有的约定**原样提交**（未修改/删除任何文件，按要求提交推送）；同目录另有一个由禁用脚本 `2>&1 >` 重定向产生的 `` 文件（40 字节，内容 "The operation completed successfully."）也按原样一并提交，已在回复提示用户。README handy 目录树补 `ms-gamebar/` 条目；版本次数与收录计数不变，`--check` 通过。

- **新增收录 obscam（Obscam 0.4.0）（2027-01-02）**：第三方官方 `cubeww/obscam`（GPL-3.0，约 26 stars），开源 Windows x64 屏幕/游戏/设备/音频录制工具（C++20 + Qt 6 Widgets + libobs + FFmpeg；无水印、无时长限制、无遥测，支持 NVENC/QSV/AMF 硬件编码与 CPU 编码、恢复 MP4/MKV、双语界面等）。用户提供 `bucket/obscam.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；仓库非 fork、非 archived、license GPL-3.0 与清单一致；release `v0.4.0`（2026-12-27，latest 正式版）资产 `Obscam-0.4.0-windows-x64.zip`（56,523,674 字节）digest `sha256:8d2cda7d…` 与清单 hash **逐字一致**（该 release 唯一 Windows 资产）；checkver `github` 取 latest 正常；autoupdate 模板 `v$version/Obscam-$version-windows-x64.zip` 与 extract_dir `Obscam-$version-windows-x64` 与资产名/实际解压目录一致；`bin`/shortcuts `bin/64bit/obscam.exe` 与安装目录一致。**配置持久化排查（用户要求）**：程序目录 `data\`（libobs effect、obs-plugins 资源等 7.5M）属于随包运行资源而非用户数据，**不应 persist**；用户配置实际保存在 `%APPDATA%\Obscam`（config.json 10KB、plugin_config、logs，另有无大小写的同一目录），位于 Scoop 管理的 app 目录之外，`scoop update/uninstall obscam` 均不会动 → **无需 `persist` 字段**（并非漏配，未改动清单）。README 第三方表置顶 + 全表重编号（127→128），计数 213→214（第三方 127→128，本地 86 不变），新行日期 2027-01-02。

- **HTTP 5xx 重试范围扩大到全部 5xx（2026-11-26）**：CI 报 `[错误] dsh.json: checkver 页面抓取失败: HTTP Error 525: SSL Handshake Failed with Origin Server`。`525` 是 Cloudflare 边缘与源站 TLS 握手失败的**瞬时错误**，本机实测同地址 HTTP 200（版本仍为 `0.2.2-rc.5`，与清单一致，无需更新）。根因：`fetch_json`/`fetch_text` 的白名单只含 `(429,500,502,503,504)`，525 等其它 5xx 直接抛出、不重试。修复为 `429 or 500<=code<600`，两函数同时生效；单测验证 525 三次后成功、404 不重试；`test_guards`/`test_static_au`/`test_check_struct` 全部 ALL PASS。

- **新增收录 winc（Winc 0.1.857）（2026-11-22）**：用户提供 `bucket/winc.json` 并已自行验证安装。复核发现一处错误：清单把 `winc-arch-repo-v0.1.857.zip` 同时当作 32bit 与 arm64 的 Windows 包，实测该 zip 内容是 **Arch Linux 仓库包**（`install-arch.sh`、`x86_64/winc-0.1.857-1-x86_64.pkg.tar.zst`、`deeix-ai-winc.db` 与 GPG 签名），官方 Windows 构建**只有 x64**（portable/setup/msi 三种，均列在官方 SHA256SUMS 中，而 arch-repo 不在其列）。修正为仅 64bit 的 portable zip（`Winc-0.1.857-windows-x64-portable.zip`，sha256 `8958cc75…` 与官方 SHA256SUMS 一致），`autoupdate.hash` 指向官方 `SHA256SUMS`，notes 注明 arch-repo 的真实身份。

- **README 去重精简：1256 → 722 行（2026-11-22）**：README 定位收敛为**用户文档**，维护者内容以 `.claude/skills-myscoop/SKILL.md` 为唯一来源。删除/精简：① **整块删除「维护指南」五步 + 「两种典型 Manifest 模式」**（约 340 行，与 SKILL 第一~五步及各情况 A–I 重复），替换为 13 行最小步骤（`--add` 生成 → 校验 → rebuild_progress → 提交）并指向 SKILL；② **收录策略**删除与 `score_asset` 同步维护的打分表，改为 5 条规则概述 + 「以代码为准」；③ **自动更新机制**精简 checkver/autoupdate 详解与「维护者定期更新步骤」，保留 CI 告警与本地命令；④ **Scoop 辅助文件**删除镜像测速算法细节（EWMA/热路径/验证阈值），指向 progress 对应章节；⑤ **FAQ 注册型软件**压缩为 5 行 + 指向 SKILL 规则 23；⑥ 修正陈旧数字（`共 126 个` → 178）；⑦ 修复两处悬空引用（SKILL 规则 25 的「README 模式 5c」、README 的「下文部署章节」→「Scoop 辅助文件」）。保留 README 独有内容：收录表、使用步骤、智能模式、Git 安全目录、附录字段速查、目录结构、FAQ 用户向部分。

- **README 二轮精简：722 → 540 行（2026-11-22）**：① **目录结构**删除 bucket/ 下 80 个清单文件的罗列（与收录表重复、树形已损坏且只覆盖半数清单），只保留顶层结构；② **Scoop 辅助文件**保留部署表 + `symlink.bat` 一段，删除多基线分发与维护三步（指向 progress）；③ **删除 choco / Windows Terminal 整章**（与本仓库无关）；④ **智能模式**压缩为执行策略 + 模式表 + 1 行补充；⑤ **删除收录策略整章**（唯一来源为 SKILL 规则 20，README 不再镜像）；⑥ **制作 Manifest** 合并为 4 条命令；⑦ **FAQ** 的「安装版 exe」「中文文件名」压缩为要点 + 指向 SKILL。同步修复 SKILL 规则 1 的「README 收录策略」悬空引用。

- **修复 README 乱码 + 文档格式整理（2026-11-22）**：① **乱码根因**——上一轮精简时用 Python 普通字符串写 `D:\scooppps\...`，`` 被解释成 BEL 控制字符（0x07），渲染为 `D:\scooppps`（2 处）；用 raw string `r''` 修复，文件内控制字符归零。教训：**批量写含 Windows 路径的文本必须用 raw string 或 `chr(92)`**，`///` 都是 Python 标准转义。② **结构整理**——README 原来 4 个 `### 使用步骤` 直接挂在「收录软件」下，补 `## 安装与使用` 父标题；12 个 `##` 章节统一补 `---` 分隔线（原缺 2 处）；progress 中 6 处 `### 模式 N` 标题后补空行。③ 终检：三份文档控制字符 0、替换符 0、表格列数一致、代码块配对 32、一致性校验通过。

- **修复 minidock 自动更新告警（2026-11-22）**：CI 报 `minidock.json: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）`。根因：上游自 **v2.8.2 起把资产名从 `MiniDock-<version>.exe` 改为固定 `MiniDock.exe`**（同 release 的 `*-source.zip` 是源码包）；旧模板 `MiniDock-$version.exe` 失配，前缀重选也因公共前缀 `MiniDock` 仅 8 字符不满足 ≥12 的护栏而拒绝。修复：`url`/`autoupdate.url` 改为固定名 `v$version/MiniDock.exe`，删除已无意义的 `pre_install` 重命名（资产名本就是 MiniDock.exe），hash 更新为 2.8.3 官方 digest `99082466…`，notes 记录上游改名。实测 `scoop update minidock` 2.8.1 → 2.8.3 成功（shim/shortcut 正常）。**通用教训：上游把版本号从资产名里去掉（固定名）属于"模板失效"场景，必须人工改模板——前缀重选护栏（≥12 字符）故意不放宽，避免误选同产品其他资产。**

- **文档过时项清理（2026-11-22）**：① **SKILL 规则 13** 的「95 个 release 锚点标签」更正为 **96**（`git tag | wc -l` 实测）；② **`获取所有权.ps1使用说明.md`** 删除「488 行」的硬编码行数（脚本已增至 562 行，改为不写行数避免再过期）；③ **README 目录结构** 补全此前遗漏的顶层文件（`myscoop-update.bat`、`sync-chrome-to-ego`、右键菜单/字体/ComfyUI 辅助脚本）。另清理本地 `staging/` 的纯缓存（`.dl_cache`、`.probe_tmp`）与 `__pycache__`，体积 1.7GB → 400MB（staging 与 tools 均不入库）。

- **铁律收敛到 SKILL.md 单处维护（2026-11-22）**：此前铁律分散在 `SKILL.md`「关键规则」25 条与 `progress.md`「核心规则」11 条，其中 9 条重复。收敛方案：progress 独有的 2 条（**commit 信息用中文**、**迁移/移除后清理孤儿 release/tag**）并入 SKILL 成为规则 **26/27**；progress「核心规则」章节改为一句指向（唯一来源 = SKILL 关键规则 27 条）。理由：SKILL 是 AI 收录时唯一自动加载的文档，规则放这里才能真正约束行为；progress 定位为进展与决策记录。两处规则章节均无其他文档引用，迁移无悬空引用。

- **铁律冲突检查与修正（2026-11-22）**：对 SKILL 27 条规则做一致性审计，发现 2 处冲突。① **规则 6 事实过时**——原文称「0 个清单使用 `autoupdate.hash`、该机制已废弃」，实际已有 7 个清单在使用（anclicker/atrium/inno-setup/quietmd/winc/windinput/winshun，均指向官方 `.sha256`/`SHA256SUMS`/`.issig`）。改为「API digest 为主、官方校验文件可选」：CI/脚本用 API digest，`autoupdate.hash` 只影响 Scoop 客户端 `@版本` 安装，两者并存。② **规则 7/10 表述矛盾**——规则 7 说「description 用英文」、规则 10 说「描述必须纯中文」，实际指不同对象（manifest 字段 vs Release 描述）。规则 10 改为明确区分「**Release 描述**纯中文、manifest `description` 字段英文」。其余检查无冲突：规则 5/15（单版本 vs 多版本）、24（顶层 url）互补；sublime-text 示例与 tag `vSublimeText` 均有效；规则 13 标签数 93 与实际一致。

- **新增收录 crossdesk（CrossDesk 1.7.6-20261112）（2026-11-22）**：用户提供 `bucket/crossdesk.json` 并已自行验证。核对通过：官方 release `v1.7.6-20261112` 的 `crossdesk-win-x64-portable-v1.7.6-20261112.zip`（27.6MB）digest `sha256:dce0bc31…` 与清单 hash 逐字一致；license `NOASSERTION`（Other）与仓库 API 一致。上游特点：单个 release 挂 10 个多平台资产（Win portable zip / Win exe / macOS pkg / Linux deb / Android apk / iOS zip），另有 tag `latest` 的历史合集 release（2025-08 发布，比 v1.7.6 旧，不影响 `/releases/latest`）；早期资产名带构建 hash 后缀、近期版本已去掉，`autoupdate` 模板 `v$version/...-win-x64-portable-v$version.zip` 对近期版本有效。清单取 portable zip（符合规则 1），`bin`/`shortcuts` 指向根目录 `CrossDesk.exe`。

- **修复资产评分：调试符号/浏览器扩展/图片数据混入 + 通用包优先级（2026-11-22）**：收录 mdm（`anefzaoui/misterdownloadmanager`）时，工具把 `*-symbols-windows-x64.zip`（PDB 调试符号包）选成 64bit 主包（与 `-x64.zip` 同为 7 分、按列表顺序被选中），随后 `--dl` 探测报「zip 内未发现 exe」；扩展包（`chrome-web-store`/`extension-*`/`.xpi`）与 `flags.png`/`ipcountry.bin.xz` 也进了候选。三处修复：① `is_windows_asset` 排除 `symbols`/`extension`/`ext` 独立段、`chrome-web-store`、以及图片（png/jpg/gif/ico/svg/webp/bmp）、数据（bin/xz/zst/gz/bz2/dat/db/sqlite）、扩展（xpi/crx）后缀；② `score_asset` 对同类再兜底 -100；③ **通用包得分高于专用包时优先**——`portable.zip`（15 分）本应覆盖全部架构，却因存在 7 分的 `-x64.zip` 让 64bit 用了专用包；④ **所有架构指向同一包时退化为单架构顶层 url**，避免生成三个相同条目的 architecture 块。mdm 最终为单架构 portable zip，`bin` 暴露三个入口（`misterdownloadmanager.exe` 主程序 + `mdm-cli` + `mdm-mcp`），实测安装成功。回归：`tools/test_guards.py` 追加 symbols/扩展/图片与 portable 优先级用例。

- **hcsstudio 迁移为多版本固定 tag（sublime-text 模式）（2026-11-23）**：原清单每版本一个 tag（`v1.0.260708`），迁为固定 tag `vHCSStudio` 下挂多版本资产（1.0.260708 72MB + 1.9.261122 130MB），manifest 用 `#/HCSStudio.exe` 重命名到固定名，`bin`/`shortcuts` 不随版本变化，`autoupdate.url` 为 `vHCSStudio/HCSStudio_$version_with_Net8.exe`。**关键发现（与 SKILL 规则 15 的隐含前提）**：`scoop install myscoop/<app>@<版本>` 优先使用 **git 历史中的清单**（url 已固化），而不是当前清单的 autoupdate 模板。因此：① sublime-text 能"一个 release 搞定"是因为它**从第一个版本就用固定 tag**，历史清单天然指向 `vSublimeText`；② 中途迁移的清单（如 hcsstudio 1.0.260708 指向 `v1.0.260708`）若删除旧 release，`@1.0.260708` 会 404。用户要求只保留一个 release，最终删除 `v1.0.260708`，接受 `@1.0.260708` 不可用（notes 已注明）；迁移后发布的版本不受影响。实测 `scoop install hcsstudio` 安装 1.9.261122 成功（HCSStudio.exe + shim + shortcut）。

- **新增收录 nectarlink（Nectarlink 0.1.6-nightly.12）（2026-11-23）**：用户提供并已自行验证。清单两处必要修复：① **checkver 加 tag_regex 锁定 nightly 通道**——上游 stable 停在 0.1.5、全部新版为 prerelease nightly，默认 `github` 取 `/releases/latest` 会把清单**降级到 0.1.5**（实测 `--dry-run` 报 0.1.6-nightly.12 → 0.1.5），加 `^v(\d+\.\d+\.\d+-nightly\.\d+)$` 后 `--dry-run` 为 0 个可更新；② **arm64 补 hash**（清单原缺，官方 digest `6255ee02…`）。包为传统 NSIS 安装器（无 app-*.7z），解包后为 `$_2_/`（应用本体）+ `$PLUGINSDIR/`（NSIS 插件）+ `uninstall.exe`，bin/shortcuts 按实测路径指向 `$_2_
ectarlink-desktop.exe`；`pre_install` 保留原解包逻辑。另注：程序运行时自带 adb 会占用 `$_2_/` 目录（卸载前需结束）。收录计数 180→181、第三方 96→97。

- **铁律新增第 28 条：用户说「已验证」时禁止安装处理（2026-11-23）**：用户明确指出——凡其声明"已经验证过了"，只做清单**静态检查**（JSON 合法性、url/hash 与官方 digest 一致性、字段完整性、checkver 是否会降级），发现问题只改字段，**不得**下载、`scoop install/uninstall/update`、杀进程或改动 `apps/` 目录；检查完直接更新 README/progress 并推送。背景：本次收录 nectarlink 时无视"已验证"去卸载重装，遇到自带 adb 占用目录、Scoop 读安装副本仍报旧路径等一连串无关故障，浪费大量时间。

- **修复 sublime-text 的 @版本 安装依赖 GitHub API（2026-11-23）**：朋友执行 `scoop install sublime-text@4200` 报 `No historical manifest found` → `Autoupdate failed` → `Could not find manifest`。定位：清单只有 `autoupdate.url` 没有 `autoupdate.hash`，Scoop 生成历史版本清单时必须走 **Github Mode**——查 `api.github.com/repos/<owner>/<repo>/releases` 按 `browser_download_url` 匹配 asset 取 digest。该查询受**未认证配额（60/时）、网络可达性、Scoop 版本**影响，任何一环不满足就 `Autoupdate failed`（失败信息无细节）。服务端本身正常：`vSublimeText` release 的两个资产 URL/digest 均正确且排在第 6 位（在 API 首页内）。修复：给 `vSublimeText` release 上传 `SHA256SUMS`（4200/4207 两行 hash），清单加 `autoupdate.hash.url` 指向该文件——`@版本` 安装直接读文件取 hash，不再查 API。实测清缓存后 `scoop install myscoop/sublime-text@4200` 成功（`Checking hash ... OK`）。**通用教训：自托管多版本 release 应同时提供 SHA256SUMS + `autoupdate.hash`，否则 @版本 安装绑定 GitHub API 的可用性。**

- **omniget 1.0.0 上游改名 LibreGet（2026-11-24）**：CI 自动升级到 1.0.0 后 shim 失败（`Can't shim 'omniget.exe': File doesn't exist`）。根因：上游把仓库 `OpenSelena/omniget` 更名为 `OpenSelena/libreget`（旧地址 301 重定向），资产名从 `omniget_*` 变为 `libreget_1.0.0_x64-portable.exe`；清单的 `pre_install` 仍按 `omniget*portable.exe` 匹配 → 未重命名 → bin 找不到。修复：① `pre_install` 改为精确正则 `^(omni|libre)get_.*portable\.exe$`（不误匹配其他 portable 文件）；② `checkver`/`autoupdate` 指向新仓库 `OpenSelena/libreget`；③ shortcuts 显示名改 LibreGet（清单名与命令 `omniget` 保持不变，升级路径不变）。实测清理失败残留后重装 1.0.0 成功（omniget.exe + shim + 快捷方式）。

- **cfwarp 迁移为多版本固定 tag（2026-11-24）**：原清单每版本一个 tag（`v2026.6.850.0`），迁为固定 tag `vCloudflareWARP` 下挂 2026.6.850.0 / 2026.8.2115.0 两个 MSI，并上传 `SHA256SUMS`；清单 `autoupdate.url` 用 `Cloudflare_WARP_$version.msi`，`autoupdate.hash.url` 指向 SHA256SUMS（吸取 sublime-text 教训：@版本 安装不依赖 GitHub API）。MSI 手动安装流程（pre_install 从缓存复制 setup.msi、post_install 启动）保持不变。删除旧 tag release；`@2026.6.850.0` 因历史清单指向旧 tag 不可用（与 hcsstudio 同）。新版 sha256 `ab3138db…`，旧版 `c8814ece…`（下载验证一致）。

- **新增收录 win7wmf（Win7 WMF 5.1 KB3191566）（2026-11-24）**：自托管 `vWin7WMF` release 挂 `Win7-WMF5.1-x64.zip`（68MB，sha256 `f383c34a…`）。zip 无顶层目录，仅含 `Win7AndW2K8R2-KB3191566-x64.msu`（68MB）与 `Install-WMF5.1.ps1`；按用户要求**解压即用**——无 `bin`/`shortcuts`/`post_install`，装后由用户手动以管理员运行 MSU 或脚本（装完需重启）。实测 `scoop install win7wmf` 解压成功，两个文件均在安装目录根。计数 181→182、本地 84→85。

- **恢复桶名匹配三层逻辑 + 安装源多源兼容（2026-11-24）**：用户此前提交的脚本改动中，桶名匹配被误回退为「只读 `install.json`」（丢掉了 v0.6.0 的 `scoop-install.json` 兼容与 `scoop export` Source 优先），在 Scoop v0.6.0 上**更新过的应用会丢失桶前缀**。已从 `539cb29` 恢复三层逻辑：① `scoop export` 的 `Source` 字段（校验桶名，排除 `<auto-generated>`）→ ② `scoop-install.json` → ③ `install.json`。同时保留并增强用户的安装源改动：Scoop 安装脚本改为**多源**——优先 `raw.githubusercontent.com/ScoopInstaller/Install/master/install.ps1`（Win7 等旧系统访问 get.scoop.sh 会因 TLS/重定向失败），失败回退 `get.scoop.sh`；实际下载段与生成的输出模板段两处同步。PowerShell 语法检查通过。

- **新增收录 arke（Arke 0.9.1）（2026-11-25）**：第三方官方（`Koimsurai/Arke`，AGPL-3.0），Rust + GPUI 编写的 Windows 文件资源管理器。用户提供并已自行验证，按规则 28 仅静态检查：JSON 合法；release `v0.9.1` 资产 `arke-0.9.1.exe`（45,201,408 字节）的 GitHub digest `sha256:8cdf5b7b…` 与清单 hash **逐字一致**；未下载安装。修复一处会在 autoupdate 后失效的问题：上游资产名含版本号（`arke-0.9.1.exe`），原 `bin`/`shortcuts` 硬编码同名文件 → 升版后文件变成 `arke-x.y.z.exe` 导致 shim/快捷方式失效；仿 argus 加 `pre_install`（`arke-*.exe` 通配取首个，重命名为固定 `Arke.exe`），`bin`/`shortcuts` 改用 `Arke.exe`。上游未提供 autoupdate 校验文件格式外的额外资产，保持与仓库多数第三方清单一致（无 `autoupdate.hash`，CI 用 API digest）。计数 182→183、第三方 97→98。

- **根治 `--add` 单 exe 版本名 bin 失配（2026-11-25）**：用户用 `--add https://github.com/Koimsurai/Arke.git --name arke --dl` 生成的清单 bin/shortcuts 写死了 `arke-0.9.1.exe`，升版后必坏。脚本新增 `_portable_rename_fields`（版本正则 `(?:^|[-_.])v?\d+(?:\.\d+)+(?=$|[-_.])` 定位 → 去版本固定名 + `Get-ChildItem "$dir\<前缀>*.exe"` 通配重命名脚本）与 `_is_portable_rename_script`（识别旧脚本，--dl 重跑时先清除防阻塞 NSIS 解包分支）。接入 `add_manifest` 单 exe 分支：非 `--dl` 直接写 `pre_install`；`--dl` 时先只写固定 bin（磁盘版供 finalize merge 带回），探测结束的 finally 里若 bin 仍是固定名（Inno/NSIS 未命中 → 便携 exe）则追加脚本；探测出内部主程序则以探测结果为准。多架构各自不同资产名（rising 文件名随架构变化）跳过。Scoop 顺序「解压 → pre_install → shim」保证 rename 在文件落地后执行（argus 已验证的形态）。回归测试 `tools/test_guards.py` 覆盖 arke/Argus/架构后缀/纯版本名/无版本名零影响。

- **新增收录 win7chrome（Chrome 109.0.5414.120 for Win7）（2026-11-25）**：自托管 release `vWin7Chrome`（规则 15 固定 tag 形态）挂 `win7-chrome-109.0.5414.120-64.exe`（95,791,656 字节，sha256 `6f7adabe…`）。静态核验：Authenticode **Valid**、签署者 **Google LLC**（DigiCert G4 代码签名 CA），PE 内部名 `GoogleUpdateSetup.exe`（Chrome 官方安装器的固定外壳，95MB 载荷在 `.rsrc` 资源节，熵 7.997）→ 未修改的正版安装器。**形态：下载即用 + 自启动安装器**（用户选定）——无 bin/shortcuts，`post_install` 自动启动官方安装器由用户手动完成（与 vmware 同模式），notes 说明（需管理员）；首版曾为纯手动（不自动启动），按用户要求加 `post_install`。制作教训：最初选便携版方案，用安装器 `/silent /install` 提取，装完 **Google Update 在数分钟内把 109 自动升级到 158**（系统版，109 目录被删）→ 放弃提取；已彻底卸载系统 Chrome 并清理 Google Update（`C:\Program Files (x86)\Google` 目录、`HKLM\SOFTWARE\WOW6432Node\Google\Update`、gupdate/gupdatem 服务、GoogleUpdater 计划任务），**本机 scoop 的 googlechrome 158（D 盘）全程未受影响**；用户明确要求 win7 版与本机 Chrome 互相独立（清单名 win7chrome、固定 tag、notes 提示勿共用用户数据）。计数 183→184、本地 85→86。

- **修复 CI 抓 pixpin.cn 握手超时告警（2026-11-25）**：CI 运行 `45575349919` 报 `[错误] pixpin.json: checkver 页面抓取失败: <urlopen error _ssl.c:1129: The handshake operation timed out>`（本次运行 2m20s，正常约 1m）。本机直连正常（HTTP 200、TLS 0.1s、页面 43,910 字符、regex 命中 3.6.6.0）→ 判定为 **GitHub Actions（境外）访问国内站点偶发 SSL 握手超时**，非清单问题。根治：`fetch_text` 增加网络层退避重试（`URLError`/`TimeoutError`/`OSError` 与 429/5xx，`2**attempt` 秒，共 3 次），单次超时 60s→30s，HTTPError 4xx 不重试；`_update_by_regex`/finalize checkver/`--add` 页面模式全部受益。mock 验证：两次握手超时后第三次成功、全失败抛 `URLError` 且恰好 3 次尝试、404 立即抛出；pixpin `--dry-run` 正常（0 个可更新），全套回归通过。

- **修复 finch 1.8.2 hash 校验失败（上游重传资产）（2026-11-25）**：用户 `scoop update finch` 报 hash 失败（清单 `f7ef35c3…` vs 实际 `ef0abda8…`）。查 GitHub API：v1.8.2 于 11-23 发布、资产 `updated_at` 为 **11-24 07:44**（发布后重传），x64 digest 已变为 `ef0abda8…`、ia32 为 `0e976a9a…`（清单两个架构都是旧值）。修复：两架构 hash 更新为 API digest 并实测 `scoop update finch`（下载 126.4MB → hash OK → pre_install 解包 → Finch.exe 1.8.2.0 ✓）。根治：新增 `heal_hash_drift` 接入"版本未变"分支——CI 每 4 小时对比清单 hash 与 API digest，上游重传时自动写回（多架构按 URL 文件名逐架构匹配；数组型 url/无 digest/资产缺失跳过）。实测：注入旧 hash 跑更新 → 输出"版本未变，hash 已按 API digest 自愈（64bit.hash）"并恢复正确值，再跑幂等；回归 `tools/test_guards.py`（finch/单架构/部分缺失/数组跳过）。

- **修复 minidock / taskbarpopup 上游改名 + 移除无意义提示（2026-11-26）**：CI 告警两条"无法匹配"——上游均改了资产命名，四重匹配按护栏全部拒绝（前缀 <12 字符 / 后缀 <15 字符 / 多候选平手），清单安全停留在旧版。① **minidock**：2.8.8 把 2.8.2 起的固定资产名改回带版本号（`MiniDock.exe` → `MiniDock-2.8.8.exe`，另发 `-UPX.zip`/`-source.zip`）→ 模板改 `v$version/MiniDock-$version.exe`，并按规则 29 加 `pre_install` 通配重命名（`MiniDock*.exe` → 固定 `MiniDock.exe`），bin/shortcuts 不随版本漂移。② **taskbarpopup**：1.2.2 改名 `TaskbarPopup_v1.2.2.zip` 并新增 arm64 包 → 转多架构（64bit `TaskbarPopup_v$version.zip` + arm64 `TaskbarPopup-arm64_v$version.zip`；两个 zip 顶层均为 `TaskbarPopup/`、内部 `TaskbarPopup.exe` 为固定名，extract_dir 不变）。实测：`scoop update minidock`（559KB，产物 `MiniDock.exe` ✓）与 `scoop update taskbarpopup`（1.2.2 解包 + shim ✓）均成功；伪版本清单模拟未来升版，minidock 单架构与 taskbarpopup 双架构均按新模板正确匹配。③ 按用户要求移除"仅剩 1 个架构，可考虑转顶层 url"提示（完全不影响使用的结构优化提示不再输出）。

- **恢复/补丁脚本适配镜像与任意机器（2026-11-27）**：① `restore-scoop-backup.ps1` 的 Scoop 安装脚本下载改为 **GitHub 加速镜像优先**——完整取仓库 `config.json` 的 `aria2-mirrors`（24 个）逐个尝试（每个 15s 超时、失败自动切换下一个），全部失败再兜底直连原址与 `get.scoop.sh`；下载前启用 TLS 1.2（Win7/WMF 5.1 默认可能只开 TLS 1.0），并对返回内容做 `ScoopInstaller` 校验（防镜像错误页被当安装脚本执行）。实测 gh-proxy.org / hk / cdn / ghfast.top / ghproxy.net 均返回 28,743 字符的安装脚本，故障地址快速失败切换。② `symlink.bat` **去除全部硬编码路径**：仓库根用 `%~dp0`（缺失 `config.json` 时回退 `%SCOOP%\buckets\myscoop`——兼容从 shims 调用），Scoop 根按 `%SCOOP%` → `%USERPROFILE%\scoop` → `%ProgramData%\scoop` 解析，config 用 `%USERPROFILE%\.config\scoop\config.json`，shims 用 `%SCOOP_ROOT%\shims`；启动打印解析出的两个根目录。实测两种入口（仓库路径 / shims 路径）均正确重建 lib 补丁链接、config 拷贝与 6 个 bat 链接（测试中发现从 shims 运行时 `%~dp0` 会变成 shims 目录、生成自引用链接，已加兜底修复并清理重跑验证）。两个脚本的联动（restore 末尾自动调 symlink、补装 7zip）按用户要求暂不加入，保持现状。

- **恢复脚本 7zip/git 镜像预下载 + symlink.bat 非管理员兼容（2026-11-27）**：① `restore-scoop-backup.ps1` 新增通用函数 `Install-ScoopAppWithMirrorCache`：从 main bucket 清单**动态读取** version/url/hash（按架构选 64bit/arm64/32bit，无任何硬编码，git 以后升级/改名自动跟随），按 Scoop v0.6.0 `cache_path` 规则实时计算缓存名 `<app>#<version>#<sha256(清单URL)前7位><扩展名>`，GitHub 资产逐个尝试 24 个加速镜像（非 GitHub 域名直连），**sha256 校验通过才入缓存**，随后 `scoop install <app> --no-update-scoop` 直接命中缓存（只需解包）。流程改为：检查 7zip → 未装则预下载安装 → 检查 Git → 未装则预下载安装 → 其余不变。实测：移走 7zip 缓存 → 镜像下载 1.9MB 校验入缓存 `7zip#26.06#256d826.msi`；git 命中缓存 `git#2.56.1#9315883.7z`（命名与 Scoop 实际 `.download` 临时名一致）→ 两者安装成功；加 `--no-update-scoop` 避免 install 前触发全 bucket 更新（测试发现 sysinternals 远程失败会带崩安装）。镜像/清单等任一步失败均回退 Scoop 直连。② `symlink.bat` 兼容非管理员运行：`net session` 检测权限 → 管理员走 `mklink`（现状不变），非管理员自动降级 `copy`（【1/3】补丁文件与【3/3】shims bat；config 本就是拷贝），启动打印模式并提示"Scoop 更新本体或仓库脚本变动后需重跑"，拷贝失败提示可能需管理员。原因：mklink 符号链接需 SeCreateSymbolicLinkPrivilege，硬链接跨卷不可用（仓库 E 盘 / Scoop D 盘），目录联接只支持目录。两种模式均实测（拷贝模式下 lib 下补丁为普通文件且 hash 与仓库一致、shims bat 为普通文件），测试后已恢复链接模式。

- **修复 restore 脚本在其他电脑误判 bucket 不存在（2026-11-27）**：用户在其他电脑（非管理员安装）测试报 `Bucket main 添加失败：fatal: your current branch appears to be broken` 连续 3 次后终止。根因：脚本 `$scoopPath` 硬编码 `D:\scoop`，非管理员安装的 Scoop 实际在用户目录 → `Test-Path D:\scoop\buckets\*` 恒假 → 误判"不存在"重新 add；且用户首次运行卡住中断，在实际路径留下不完整 `main\.git` → 再次 add 时 git 在损坏仓库上报错。修复：① Scoop 根目录动态解析（`%SCOOP%` 环境变量 → `scoop` 命令 shim 位置推断 → 用户目录/ProgramData/D:\scoop 常见位置 → `D:\scoop` 回退），启动打印；② 新增 `Test-BucketAlreadyPresent`：目录存在即视为已存在（git 损坏也跳过并黄色提示"可能上次运行中断，如需修复请删除该目录后重新运行"），6 个 bucket 全部改用；③ 7zip/git 预下载读 git.json 同步受益。实测：路径解析 4 场景（正常/失效/无 SCOOP/全新回退）、存在性检测（正常 True 无警告 / 缺失 False / 模拟损坏 True+警告）、完整脚本回归（全部已存在跳过无警告），语法与编码（UTF-8 BOM + CRLF）通过。

- **修复 restore 脚本因损坏 bucket 中断（2026-11-27）**：用户再测报 `Bucket main 添加失败：fatal: not a git repository (or any of the parent directories): .git` ×3 后终止（此时 git 已预下载安装成功、Scoop 根目录已正确解析为 D:\scoop）。在 PowerShell 5.1 下复现确认：上次运行中断在 `D:\scoop\buckets\` 留下损坏的 bucket 目录（`.git` 不完整），脚本顶部 `$ErrorActionPreference = "Stop"` 使 `scoop bucket list` 内部 git 的 stderr 被放大成异常，而 bucket 检查第一句就是 list → catch → 误报"main 添加失败" → 3 次重试后终止（**并非"未检测到已存在"**）。修复：① 步骤1 期间临时 `$ErrorActionPreference = "Continue"`（结束恢复 Stop）——git stderr 只打印不中断，成败仍按退出码判断；② 6 处 `scoop bucket list` 全部包 try/catch 容错；③ 配合 `Test-BucketAlreadyPresent`（目录存在即跳过 + 损坏提示）。验证（PS5.1）：Stop 下 list 抛同款 `fatal: not a git repository`、Continue 下正常；注入损坏 bucket 跑完整脚本 → 6 个 bucket 全部正常跳过、流程完整结束（修复前中断）。附排查命令：`Get-ChildItem D:\scoop\buckets -Directory | ForEach-Object { git -C $_.FullName rev-parse --verify HEAD 2>$null | Out-Null; if ($LASTEXITCODE -ne 0) { $_.FullName } }`。

- **restore 脚本 bucket 源支持加速代理 + 浅克隆（2026-11-27）**：实测确认 gh-proxy 类加速代理**支持 git clone**（智能 HTTP；sysinternals 591KB/2.7s、myscoop 2MB/6.6s、Main 浅克隆 9.1MB/20s；nju 镜像 Main 浅克隆 2.2s 更快；ghproxy.net clone 可用但 102s 很慢），且 nju 没有 sysinternals/myscoop 镜像。修改：① 新增 `Clone-BucketToDir`——`git clone --depth 1` 逐源尝试，失败清理半成品目录并返回 false 回退原有完整 add 流程；② 6 个 bucket 各加浅克隆块：main/extras/versions 用 nju → gh-proxy → hk → cdn；sysinternals 用 gh-proxy → hk → cdn → 官方；myscoop 用 gh-proxy → hk → cdn → 官方 HTTPS（SSH 仍由原流程兜底）；official 用 gitee；浅克隆成功后 `scoop bucket add` 检测已存在跳过，原有完整镜像/官方重试逻辑保留兜底。实测（PS5.1）：移走 extras → `尝试浅克隆: nju scoop-extras.git` → 成功（提交数 1、2,479 manifests）→ add 跳过 → 测试后恢复原完整克隆（98,323 提交）；语法/编码（UTF-8 BOM + CRLF）通过。收益：Main 浅克隆约 9MB（完整为其十几倍），sysinternals/myscoop 不再依赖 GitHub 直连。注意：经代理克隆的 bucket remote 为代理 URL，后续 `scoop update` 会继续走该代理。

- **修复 restore 脚本未处理非 git bucket 导致 main 被 Scoop 删除（2026-11-27）**：用户在其他电脑（先装 Scoop 后跑脚本；装 Scoop 时无 git → 官方安装器按设计下载 `Main/master.zip` 解压，**main 天生没有 .git**；旧 restore 逻辑只判断"目录存在"→跳过）执行 `scoop install winshun` 时，Scoop 更新 bucket 触发 `INFO Converting 'main' bucket to git repo...`：**先删除原目录再从 GitHub 直连 clone** → `Connection was reset` → `Failed to add remote 'main' bucket` → main 丢失（winshun 仍从 myscoop bucket 安装成功）。修复：`Clone-BucketToDir` 区分三种情况——完整 git 仓库直接用；目录不存在则逐源浅克隆；**目录存在但不是完整 git 仓库（zip 安装/中断残留）→ 备份到 `<Scoop根>\buckets_backup\<name>-<ts>`（刻意放在 buckets 之外，避免被 Scoop 当成新 bucket）后浅克隆重建**；6 处调用去掉外层 `Test-Path` 提前跳过、改为总是执行函数。实测（PS5.1）：构造无 `.git` 的 extras → 输出"不是完整 git 仓库…已备份…并重建" → nju 浅克隆成功（1 提交、2,479 manifests）→ 备份目录出现在 buckets_backup → 测试后清理并恢复原完整 extras（98,323 提交）。那台电脑重跑脚本即可把 main 以带 `.git` 的浅克隆形式恢复；全新机器（zip main）在装 git 后同样会被步骤1 备份重建。

- **修复 restore 脚本全新安装失败（残留目录 + 安装器直连 GitHub）（2026-11-27）**：用户清空 D:\scoop 后重跑脚本遇两种错误：① `'D:\scoop' exists and is not empty, please specify another path`（删除不彻底/上次失败安装残留，install.ps1:152 硬性拒绝非空目录）；② `DownloadFile ... 基础连接已经关闭`（安装器内部 `$SCOOP_PACKAGE_REPO = github.com/ScoopInstaller/Scoop/archive/master.zip` 直连 GitHub 下载 Scoop 本体失败——此前只代理了 install.ps1 本身的下载，没管安装器内部下载）。修复：① 运行安装脚本前，将其内部 4 个 GitHub 地址（Scoop/Main 的 `archive/master.zip` 与 `*.git`）统一改写为 `$ghMirrors[0]`（gh-proxy.org）前缀——负向后瞻 `(?<!gh-proxy\.org/)` 保证幂等不叠前缀，安装器下载/克隆全程走镜像（gh-proxy 支持 zip/raw/git clone）；② 安装前检测目标目录：存在但无 `apps\scoop\current`（残留/失败安装）时，先备份 `persist` 到 `<目录>.persist-backup-<ts>`，再删除整个残留目录；删除失败（文件被占用）提示重启后手动处理并中止。验证：替换后 4 个 URL 全部为 gh-proxy 前缀且二次替换幂等；临时目录模拟残留 → persist 备份内容完整、目录清理成功；语法/编码（UTF-8 BOM + CRLF）通过。

- **restore 脚本备份自动清理（2026-11-27）**：按用户要求，重建成功后不再留下 `buckets_backup` 目录：① `Clone-BucketToDir` 浅克隆成功后**立即删除刚备份的旧目录**（日志"已清理旧目录备份"）；② 脚本末尾兜底扫描 `buckets_backup`——对应 bucket 已恢复为完整 git 仓库（`git -C <dir> rev-parse --verify HEAD` 成功）的备份删除，未恢复的保留并提示"可手动还原"（不丢数据），目录清空后自动移除。实测（PS5.1）：构造无 `.git` 的 extras → 备份 → nju 浅克隆重建 → 备份自动删除 ✓；构造"对应 bucket 未恢复"的 ghost 备份 → 保留并提示 ✓；构造"已恢复 bucket"的历史备份 → 清理且空目录被移除 ✓。用户截图中的历史遗留 buckets_backup 重跑脚本即被清理。

- **bucket 恢复后自动应用镜像补丁 + 智能模式生成器改造（2026-11-27）**：① `restore-scoop-backup.ps1`：在 bucket 全部恢复成功、清理 buckets_backup 后（用户指定位置）**自动调用 `buckets\myscoop\symlink.bat --no-pause`**，随后验证 `lib\download.ps1` 是否含 myscoop 补丁标记并打印"补丁已生效：后续 scoop install 的 GitHub 下载将自动走镜像"；调用直接 `cmd /c`（不经 PowerShell 管道，避免 `chcp 65001` 的 UTF-8 输出被按系统代码页解码成乱码）；找不到 symlink.bat 只提示不阻断；非管理员时 bat 自动降级拷贝模式。② `symlink.bat` 新增 `--no-pause` 参数：自动调用时跳过结尾按键（`if /i not "%~1"=="--no-pause" pause`），双击行为不变。③ `智能模式Scoop(3).ps1` 生成器改造：生成文件名 `restore-scoop-backup.ps1` → **`restore-scoop-full.ps1`**（不再覆盖维护版）；生成内容 = **维护版完整内容 + 软件恢复段**（删除原 ~330 行内联旧模板）——同目录有维护版时优先读取最新文件，没有则使用**内置的维护版完整快照**（脚本复制到桌面等任意位置可独立运行）；结尾提示统一改为"按任意键继续安装软件"（保留按键，按键后继续步骤2）；内嵌快照随本次维护版更新同步。效果：新机器运行生成脚本 → 恢复 bucket → 自动应用补丁 → 按键后软件安装走镜像。实测（PS5.1）：`symlink.bat --no-pause` 输出到"所有任务完成"直接返回无阻塞；维护版运行输出 `[补丁] 应用 myscoop 镜像补丁（symlink.bat）...` 与"补丁已生效"；生成脚本语法 OK、含 [补丁] 段与软件段（3,746 行）。

- **修复跨账号使用时的 git dubious ownership（2026-11-27）**：用户场景：普通用户 w3c0929 装好 Scoop（`D:\scoop` 属主 w3c0929），切到 Administrator 账号运行 restore-scoop-full.ps1 → 安装软件时 git 报 `fatal: detected dubious ownership in repository at 'D:/scoop/apps/scoop/current'`，`scoop install main/apktool` 报 `CommitHash 参数为空字符串`（git 失败后的次生错误）。根因：git 2.35.2+ 的 dubious ownership 保护（CVE-2022-24765）拒绝所有者不一致的仓库。实验确认（本机伪造 Guest 所有者的测试仓库 + `GIT_CONFIG_GLOBAL` 隔离全局配置）：git 2.56.1 的 `safe.directory` **只支持精确路径或整值 `*`，不支持 `D:/scoop/*` 这类前缀通配**（实测前缀通配仍报 dubious，整值 `*` 放行）。按用户选择采用整值 `*`：脚本启动时幂等写入 `git config --global --add safe.directory '*'`（已有则跳过、不输出）；另加跨账号 PATH 兜底——当前账号没有 `scoop` 命令时把 `<Scoop根>\shims` 临时加入进程 PATH。实测：本机全局已有 `*` → 脚本跳过且流程正常；无配置时 dubious 可复现、`*` 放行。智能模式内嵌快照同步。

- **交互式代理选择 + 直连选项 + Git 安装后补 safe.directory（2026-11-28）**：① 脚本启动时展示 24 个加速代理列表（来自 `$ghMirrors`），标记"← 当前"，**回车保持、输入编号切换、输入 0 不使用加速代理（直连）**；选择持久化到 `%LOCALAPPDATA%\myscoop\mirror-choice.txt`（URL 或 `direct`），下次运行自动作为默认；变更方式：再次运行重选或删除该文件回默认。选中项重排到列表首位：安装器内部 Scoop/Main URL 替换（`$ghMirrors[0]`）、install.ps1 下载、7zip/git 预下载均选中优先、其余代理兜底；bucket 浅克隆源改为动态 `Get-GitProxyUrls`（选中代理 → 其余 2 个 → 官方直连），main/extras/versions 仍保留 nju 镜像最优先。直连模式（`$ghMirrors` 置空）下：安装器内部 URL 不替换（加 `$ghMirrors.Count -gt 0` 判断）、安装脚本/预下载/bucket 浅克隆只用官方地址。② 按用户要求把 safe.directory 封装为幂等函数 `Set-GitSafeDirectory`，开头调用 + **Git 安装成功后再次调用**（全新机器开头检查时 git 尚不存在，装完必须补写）。实测（PS5.1）：输入 5 → 选中 gh.monlor.com 并持久化、二次运行默认该代理；输入 0 → 直连并持久化 `direct`、二次运行默认直连；语法/编码通过。③ 按新约定同步复制两个脚本到 `E:\09.同步\04.安卓`。

- **修复跨账号场景 safe.directory 未写入（2026-11-28）**：用户报告 restore-scoop-full.ps1 在 Administrator 账号下使用（Scoop 由普通用户安装）时未自动生成 safe.directory。根因：脚本开头的 `Set-GitSafeDirectory` 调用发生在跨账号 PATH 兜底之前——**git 是 scoop 装的，shim 位于 `<Scoop根>\shims`，不在另一个账号的 PATH** → 开头 `Get-Command git` 失败 → 函数直接 return；之后 PATH 兜底才把 shims 加入（git 可用），但 Git 检查段只打印"Git 已就绪"，没有再补写。修复：① PATH 兜底**提前到 safe.directory 修复之前**，触发条件从"仅 scoop 缺失"改为"**scoop 或 git 任一不在 PATH**"；② Git 检查段 if/else **之后统一再调用一次** `Set-GitSafeDirectory`（幂等），覆盖"全新机器刚装完 git"与"已装 git 但开头 PATH 未就绪"两种场景。实测（模拟跨账号：进程 PATH 移除 scoop/git + `GIT_CONFIG_GLOBAL` 隔离全局配置）：输出"已将 D:\scoop\shims 加入当前进程 PATH（scoop/git 命令可用）"+"已添加 git safe.directory: *"，临时全局配置写入 `[safe] directory = *` ✓。智能模式内嵌快照同步；复制到 04.安卓。用户需重新生成 restore-scoop-full.ps1 以带上修复。

- **bucket remote 自检与自动换源（2026-11-28）**：用户报告 `scoop update` 因 bucket remote 指向的加速代理失效而失败（`gh-proxy ... Recv failure: Connection was reset`）；此前脚本对已存在 bucket 不做 remote 检查（Clone 直接跳过），Scoop 自身也只认 remote、不会换源。新增 `Repair-BucketRemote` 函数：对 6 个已存在 bucket 用 `git ls-remote --heads` 探测当前 remote（`git -c http.lowSpeedLimit=1024 -c http.lowSpeedTime=8` 低速中止，黑洞代理不会长时间卡住），不可达时按候选链逐个探测并 `git remote set-url origin` **原地切换**（保留本地历史，不重新克隆）：main/extras/versions = nju → 选中代理 → 其余代理 → 官方；sysinternals/myscoop = 选中代理 → 其余代理 → 官方；official = gitee；全部不可达保留原 remote 并红字警告。6 处 Clone 调用后均接入。实测：模拟 extras remote 指向不存在域名（`nonexistent.invalid`）→ 输出 `[自检] Bucket extras 的 remote 不可用，尝试切换...` → `已切换 remote → https://mirror.nju.edu.cn/git/scoop-extras.git`，remote 恢复 ✓。智能模式内嵌快照同步；复制到 04.安卓。

- **README 快速安装章节同步脚本新能力（2026-11-28）**：快速安装更新为——第 3 步交互选择加速代理（回车默认 gh-proxy.org / 编号切换 / **0 直连** / 选择记忆）；第 4 步改为全自动流程（安装 Scoop→7zip/Git 镜像预下载、6 bucket 浅克隆 + remote 自检换源、自动应用 symlink 补丁、跨账号自动配置 safe.directory/PATH），**删除"手动以管理员运行 symlink.bat"步骤**；补充 `restore-scoop-full.ps1`（= 相同内容 + 软件安装清单）说明。symlink.bat 用法章节更新：管理员软链接 / 非管理员自动降级拷贝、路径自动解析、`--no-pause`；「添加桶后必做」与「部署方式」同步。`--check` 一致，README 保持 LF 编码。

- **修复 Win7 上 symlink.bat 代码页残留导致脚本中断（2026-11-28）**：用户 Win7 虚拟机运行 restore-scoop-full.ps1，执行到自动 symlink 阶段后脚本终止、软件安装段不执行（截图：大量 `The system cannot write to the specified device.` + `The Win32 internal error "..." 0x1F occurred while writing to the console output buffer`，位置在脚本红色 Write-Host）。根因：symlink.bat 的 `chcp 65001` 在 Win7 旧控制台（conhost）下无法写 UTF-8 输出；**chcp 是控制台级状态、bat 结束不恢复** → 残留 65001 代码页使调用方 PowerShell 的 `Write-Host` 抛 Win32 0x1F → 脚本终止（full 版软件段永不执行）。最稳修复（1+2+3）：① symlink.bat 开头记录原代码页（`for /f "tokens=2 delims=:" %%c in ('chcp')` → `OLDCP`），结尾 `if defined OLDCP chcp %OLDCP%` 恢复；② restore 脚本调用 symlink 前记录 `chcp`、调用后 **finally** 恢复（先保存 symlink 退出码再恢复，避免 `$LASTEXITCODE` 被 chcp 覆盖）；③ 维护版/生成脚本的结尾提示与 ReadKey 全部包 try/catch（Win32 0x1F 不再终止脚本，full 版软件段继续执行），智能模式脚本自身 catch 与生成软件段的结尾同样容错。实测：本机设 936 运行 symlink.bat → 运行后仍 936（修复前会残留 65001，已复现）；运行修复后的 restore 脚本代码页保持 936；生成的 full 版语法 OK 且含代码页恢复与容错。复制 04.安卓。

- **README 增加"通用方式"一条命令安装（2026-11-28）**：在「快速安装」`Windows 10 / 11` 上方新增"通用方式（Windows 10 / 11 / 7 通用，无需手动下载脚本）"，给出两条命令（均采用 `irm -OutFile` 下载到 `%TEMP%` 再以文件方式执行，脚本内 `exit` 不会关闭窗口）：带镜像加速（`gh-proxy.org/https://raw.githubusercontent.com/...`）与不带镜像加速（直连 GitHub）。说明：用户原设想的 `curl -s <url>` 只会打印内容不执行、`&&` 在 PowerShell 5.1 不支持、`irm | iex` 会因脚本内 12 处 `exit` 终止宿主窗口；实测镜像地址返回 200 且 `Content-Type: text/plain; charset=utf-8`（中文不乱码）。`--check` 一致，README 保持 LF 编码。

- **README 通用方式说明修正（2026-11-28）**：用户指出"首次运行前同样需要先执行上面的执行策略命令"有误——两条通用命令开头已包含 `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser -Force`。改为"命令中已包含执行策略设置…若因组策略限制导致设置失败，请先按上方说明手动执行一次"。

- **README 通用方式标注 Win7 前置条件（2026-11-28）**：标题改为"通用方式（Windows 10 / 11 / 7 通用，无需手动下载脚本），win7需先安装 WMF 5.1"。背景：用户曾提议在 Win7 段加 `irm ... -OutFile zip; & zip` 一条命令下载 WMF——分析否决：Win7 原生 PowerShell 2.0 无 `irm`（PS3+ 才有，正是要装 WMF 的原因）、`& zip` 不能执行（需解压后运行 MSU）、PS2 的 .NET 2.0 不支持 TLS 1.2（下载 GitHub 大概率失败），故保持浏览器下载方式并标注前置条件。

- **hipc 迁移为多版本自托管（2026-11-28）**：原清单每版本一个 tag（`v5.6.6.174a-hipc`，资产 `hipc-5.6.6.174a.exe`），迁移为固定 tag **`vHiPC`** 多版本管理（参考 hcsstudio）：上传 `HiPC_6.0.9.231.exe`（131,091,752 字节，sha256 `d90ea5da…`，PE 信息 CompanyName `Hipc.cn` / FileVersion 6.0.9.231）与迁移旧版 `HiPC_5.6.6.174a.exe`（3,033,944 字节，sha256 `e7dea8db…` 与旧清单一致，下载自旧 release 后重命名）→ 删除旧 release/tag（`gh release delete v5.6.6.174a-hipc --cleanup-tag`）。清单：version 6.0.9.231、url 指向 `vHiPC/HiPC_6.0.9.231.exe`、autoupdate `vHiPC/HiPC_$version.exe`（`scoop install myscoop/hipc@<版本>` 可用）、`post_install` 改为通配 `HiPC*.exe`（升版后文件名变化仍能启动安装器）。README 本地维护行同步（类型"多版本自托管 exe（固定 tag + $version 模板，手动安装）"，版本 6.0.9.231，更新 2026-11-28）。核对：release 数量 86 == 本地维护 86，`--check` 一致。未实测安装（131MB 安装器会启动 GUI 安装流程；release digest、本地文件、清单 hash 三方一致）。

- **修复 minidock 2.9.0 上游改打包方式（2026-11-29）**：CI 告警 `[警告] minidock.json: 无法匹配`。上游 2.9.0 把主资产从 `MiniDock-2.9.0.exe` 改为 **`MiniDock-2.9.0-portable.zip`**（zip 扁平结构：`MiniDock-2.9.0.exe` 313KB + 新增 `minidock_tap.dll` 157KB），模板 `MiniDock-$version.exe` 匹配失败（前缀 `MiniDock` 仅 8 字符 <12、后缀 `.exe` vs `.zip` 家族不同，两道护栏均拒绝）。修复：url 指向 portable.zip（digest `sha256:dec93f22…`）、模板改 `MiniDock-$version-portable.zip`、保留 `pre_install` 通配重命名（`MiniDock*.exe` → 固定 `MiniDock.exe`，dll 留在 $dir 根）。实测 `scoop update minidock`（2.8.8→2.9.0）：解压出 exe+dll → 重命名 `MiniDock.exe` ✓、shim/快捷方式正常。notes/README 同步（版本 2.9.0、类型"zip 官方 release（portable.zip，安装时重命名为固定 bin）"、更新 2026-11-29）。**为什么经常变动**：上游资产命名无稳定约定（2.8.2 固定资产名 `MiniDock.exe` → 2.8.8 带版本 exe → 2.9.0 portable.zip），每次改名 CI 的"无法匹配"护栏会告警并跳过（不写坏清单），需人工适配模板——已记入 notes。

- **is_windows_asset 排除 .pkg + 收录 elyoffice（2026-11-29）**：用户 `--add https://github.com/ELY-Open-Source/ElyOffice.git --name elyoffice --dl` 生成的清单把 **macOS 的 `.pkg`**（`ElyOffice-0.1.18-x86_64.pkg` / `-arm64.pkg`，名字无 mac 标识）当成 Windows 资产（得分 0 / -5）并**压过真正的 `ElyOffice-0.1.18-windows-x86_64-setup.exe`（-10 分）**，清单 64bit/arm64 都指向 pkg。修复：`is_windows_asset` 增加 `.pkg`/`.mpkg` 排除（endswith 判断，避免 `.pkg` 子串误伤）。重新生成后正确选中 `ElyOffice-0.1.18-windows-x86_64-setup.exe`（270.5MB，digest `sha256:ca923097…`，NSIS → 7z 解包 pre_install）；套件解包出 17 个 exe（Doc/Mail/Mark/PDF/Show/Table/Tree 七应用 + 各 `*-start` + `ely-login` + 两个 worker）→ bin 暴露 7 个 `ely-*-start.exe` + `ely-login.exe`，shortcuts 给七个应用（名称区分），worker 不暴露。实测 `scoop install elyoffice` 成功（hash OK → pre_install 解包 → shims/快捷方式）。README 第三方官方表置顶 + 全表重编号（98→99），计数 184→185。回归测试 `tools/test_guards.py` 增加 `.pkg`/`.mpkg` 用例。

- **is_windows_asset 全量加固（2026-11-29）**：按用户要求"把所有能过滤的都加上"，在原有排除（.dmg/.appimage/.rpm/.deb/.apk/.bundle + 源码/脚本/符号/哈希/图片等）基础上新增：① **endswith 平台格式**——macOS（.pkg/.mpkg/.xip/.app/.app.zip/.dsym/.dsym.zip/.icns/.plist/.entitlements/.mobileprovision/.provisionprofile/.ds_store）、Linux（.run/.ipk/.opk/.xbps/.eopkg/.pet）、其他（.aab/.xapk/.apks/.hap/.vsix/.jar/.wasm）、磁盘镜像/种子（.iso/.img/.vhd/.vhdx/.vmdk/.qcow2/.torrent）、哈希/证书（.md5/.sha1/.sha224/.sha384/.sha512/.p7s/.p7b/.cer/.der/.p12/.pfx/.jks/.keystore）、文档/配置/补丁/构建（.ini/.cfg/.conf/.toml/.xml/.nuspec/.patch/.diff/.log/.spec/.lib/.obj/.so/.dylib/.exp/.ilk/.sym/.lz/.lzma）、Windows 安装器附属（.msm/.wixpdb）；② **平台标识段正则**——musl/glibc/raspberrypi/rpi/harmonyos（独立段）。全部用 endswith/段正则（避免子串误伤，如 `.app` 不误伤 `myapp.exe`）。验证：test_guards 新增 50+ 用例（NONWIN 全部 False、WIN 的 exe/zip/7z/msi/msix/appx/msu/cab 全部 True）通过；现有 182 清单 url 扫描无受新规则影响（foxmail/uuyc 无扩展名直链是历史特例，is_windows_asset 不参与已有 url 校验）；`--check` 一致。

- **修复 elyoffice 无法启动（LOK 引擎需 ELY_LOK_DIR）（2026-11-29）**：用户启动报 `ely-start usage: ely-start <slug> <name>` / `the document engine did not start: no LOK build (set ELY_LOK_DIR)` / `lok worker ... version.ini ... os error 2 ... ely-kernel-id`。根因：① `ely-*-start.exe` 是启动包装器（7 份 sha256 相同的 Rust 二进制，需要 `ely-<应用> <显示名>` 参数，不带参数即 usage 报错）；② 主程序 `ely-<应用>.exe` 可独立启动但需要环境变量 **`ELY_LOK_DIR=<安装目录>\program`**——LibreOfficeKit 文档引擎随包在 `program/`（含 `version.ini`、`ely-kernel-id`），不设变量时应用在**安装根**找这两个文件 → `系统找不到指定的文件 (os error 2)`。实测：设 `ELY_LOK_DIR=program` 后应用完整启动（`lok: worker process started` → `lok: connected to worker` → `first tile drawn`、恢复索引正常）。修复：清单 `pre_install` 为 7 个应用生成 `ely-<应用>.cmd`（`set "ELY_LOK_DIR=%~dp0program"` + `start "" "%~dp0ely-<应用>.exe"`），`bin`/`shortcuts` 指向 cmd；`post_install` 额外写入用户级 `ELY_LOK_DIR` 并广播 WM_SETTINGCHANGE（直接运行 exe 也能找到引擎），`post_uninstall` 清理。实测重装：shim `ely-doc.cmd` 启动 → LOK worker 连接 + 画面渲染、无错误；快捷方式（.lnk→cmd）启动正常；用户环境变量 `ELY_LOK_DIR` 已写入。README 类型列更新（"NSIS 解包（七应用套件，cmd 包装设置 ELY_LOK_DIR，仅 x64）"）。

- **elyoffice 启动方式改进：VBS 启动器 + 应用图标（2026-11-29）**：用户反馈 cmd 包装体验差（闪黑窗、快捷方式无图标）。改为：`pre_install` 为 7 应用生成 `ely-<应用>.vbs`（wscript 静默启动：`dir = fso.GetParentFolderName(WScript.ScriptFullName)` → `sh.Environment("Process")("ELY_LOK_DIR") = dir & "\program"` → `sh.Run """" & dir & "\ely-<应用>.exe""", 1, False`）；生成语句用 PowerShell 双引号字符串 + `` `r`n ``（避免数组/拼接歧义，实测生成 5 行正确内容）。`shortcuts` 指向 vbs 并带第 4 元素 `ely-<应用>.ico`（应用图标）；`bin` 保留 exe shim + `env_set`（命令行 `ely-doc` 等）；`post_install` 用户变量 + 广播保留（直接运行 exe 兜底）。实测：清除用户级 ELY_LOK_DIR 后从快捷方式（.lnk→vbs）启动 → LOK worker 连接、`first tile drawn`、无错误；.lnk 目标 = `ely-doc.vbs`、图标 = `ely-doc.ico,0` ✓；全程无黑窗。注意：用户看到的弹窗报错来自测试/旧安装（无 ELY_LOK_DIR 直接运行 exe 必然报错）。

- **新增收录 zclip（zClip 2.9.0）（2026-11-29）**：第三方官方 `zJay26/zClip`（MIT），本地优先、离线、无订阅的 Windows 视频剪辑器。用户提供 `bucket/zclip.json` 并已自行验证——按规则 28 **仅静态检查**：JSON 合法；release `v2.9.0`（2026-11-27）资产 `zClip.Setup.2.9.0.exe`（158,402,427 字节）的 GitHub digest `sha256:72fb22adf4ab9e90…` 与清单 hash **逐字一致**；`checkver` 用 `github` 默认取 latest（v2.9.0 → 2.9.0）不会被改坏；`autoupdate` 模板 `zClip.Setup.$version.exe` 正确；字段齐全（NSIS 解包 pre_install 模板、bin/shortcuts `zClip.exe`）。未下载/未安装。README 第三方官方表置顶 + 全表重编号（99→100），计数 185→186。

- **新增收录 yisheng（译声实时翻译 0.11.0）（2026-11-29）**：第三方官方 `kayson-39/yisheng-releases`（MIT，release-only 仓库），免费开源的 Windows 多语种实时语音识别与字幕翻译工具（系统声音采集、本地离线识别，无需 API 密钥）。用户提供 `bucket/yisheng.json` 并已自行验证——按规则 28 **仅静态检查**：JSON 合法；release `v0.11.0`（2026-11-26）为 latest 正式版（prerelease=false，checkver 不会被改坏）；资产 `yisheng-setup-0.11.0.exe`（1,518,828,005 字节 ≈ 1.41GB，含内置离线 ASR/翻译模型与运行环境）的 GitHub digest `sha256:52776ffd0bd8687ac1c9795d4cda60681433008c637d44a9d85698f68b1413b6` 与清单 hash **逐字一致**；`autoupdate` 模板 `v$version/yisheng-setup-$version.exe` 与资产命名一致；字段齐全（`innosetup: true`、bin/shortcuts `译声实时翻译.exe`，上游 README 标注仅 Windows x64；description 中文符合规则 7"第三方官方保持上游原样"）。未下载/未安装。README 第三方官方表置顶 + 全表重编号（100→101），计数 186→187。

- **zhiyuime 升级至 1.7.79（2026-11-29）**：用户自行升级 `bucket/zhiyuime.json`（1.7.78 → 1.7.79，url 与 hash 同步为 `v1.7.79/zhiyu-v1.7.79-setup.exe` / `sha256:04f1bd3b…`）。静态核对：release `v1.7.79`（2026-11-29）资产 `zhiyu-v1.7.79-setup.exe`（120,544,799 字节）GitHub digest 与清单 hash 一致；autoupdate 模板 `v$version/zhiyu-v$version-setup.exe` 正确；checkver 取 latest 正常。README 第三方表版本列同步为 1.7.79（更新列 2026-11-29）；`--check` 一致。未安装实测。

- **新增收录 ncduwin（NcduWin 2.0.2）（2026-11-30）**：第三方官方 `xiaodingfeng/ncdu-win-qt`（MIT），Windows 平台磁盘使用分析工具（Rust + Tauri 2：NTFS MFT 高速扫描、树图视图、全盘搜索、垃圾/大文件/重复文件清理、目录迁移、AI 辅助分析；官方提供安装版与便携版）。用户提供 `bucket/ncduwin.json` 并确认已验证——按规则 28 **仅静态检查**：JSON 合法；release `2.0.2`（2026-11-27）为 latest 正式版；资产 `NcduWin_2.0.2_x64-portable.zip`（3,916,119 字节）GitHub digest `sha256:83f9f828…` 与清单 hash **逐字一致**；`autoupdate` 模板 `$version/NcduWin_$version_x64-portable.zip` 与资产命名一致（tag 无 v 前缀，checkver 取 `2.0.2` 正常）；字段齐全（portable zip、bin/shortcuts `NcduWin.exe`，仅 x64；description 中文符合规则 7 第三方官方保持上游原样）。未下载/未安装。README 第三方官方表置顶 + 全表重编号（101→102），计数 187→188。

## Scoop 工具箱脚本（智能模式Scoop(3).ps1）

- **桶名匹配修复（2026-10-11）**：Scoop v0.6.0 把 `install.json` 改名为 **`scoop-install.json`**（应用更新时旧文件被删除），原逻辑只读旧名 → 升级后安装/更新过的应用丢失桶前缀 → 恢复脚本无前缀安装可能装错桶/旧版（如 cc-switch 在 extras 是 4.0.6、myscoop 是 4.0.8）。现改为：**优先用 `scoop export` 的 `Source` 字段**（校验必须是已存在的桶名，排除 `<auto-generated>`——本机 2 个：python/sublime-text），回退读 `scoop-install.json` → `install.json`。实测映射 167 → 170（cc-switch/prllama/qingjian 补回）。
- **恢复脚本补丁提示**：生成的恢复脚本末尾新增提示——myscoop 桶补丁不随恢复部署，如需镜像加速与桶优先级需以管理员运行 `<Scoop>\buckets\myscoop\symlink.bat`。
- 头部注释同步更名（自动更新Scoop → 智能模式Scoop），清理编辑笔记残留。

## 核心规则

全部铁律以 `.claude/skills-myscoop/SKILL.md`「关键规则」为唯一来源（27 条），本文件不再重复维护。

> 2026-11-22 收敛：本节原有 11 条摘要，其中 9 条与 SKILL 重复，另 2 条（commit 中文、迁移清理）已并入 SKILL 规则 26/27。

## 标准处理流程

### 模式 1：官方 portable zip/7z

- 直接引用官方 GitHub Release URL
- 设置 checkver + autoupdate
- 示例：cmm-plus, mykeymap, litemonitor, amcfy-music, floral, baulk（多架构 zip 官方 release）

### 模式 2：单 exe / zip 便携（自托管）

- 本地文件上传到 GitHub Release
- 示例：windowsclear, tinytask, 360bwtest, btsou（更新 26.08.26.01）, hibituninstaller, gzh-formatter（单 exe 便携）, bcompare（汉化便携 zip）, easytshark（便携 zip）
- **模式 2b：自建独立构建仓库**（2026-10-11 起）：个别应用不再挂在 myscoop 仓库 release，而是上传到**独立构建仓库**（如 `switchhosts` → `w3c0929/SwitchHosts`，自建 zip 便携 + 完整 checkver/autoupdate）——清单按**第三方官方**管理（README 第三方表），myscoop 侧的自托管资产/release 一并移除

### 模式 5：安装器解包/静默安装 → 自托管

- NSIS: `7z l file.exe | grep "Type = 7z"` → 7z x 直接提取
- Inno Setup: innounp 解包 或 /VERYSILENT 静默安装
- MSI: lessmsi 解包 或 Install-Tickeys 类直接上传
- 示例：uninstalltool, termius, 2345pic, gstarcad, miaomi

#### 模式 5a：NSIS 安装器 7z 解包拍平为便携目录（miaomi 方式）

NSIS 安装器（含 Tauri/electron-builder 等打包）可被 7z 直接提取：外层是一个 7z 实体，解包后得到完整程序集，用 `pre_install` 把文件拍平到 `$dir` 即可，无需运行安装器、无需用户手点。

```json
"pre_install": [
    "Expand-7zipArchive (Get-ChildItem \"$dir\\*.exe\" | Select-Object -First 1).FullName \"$dir\\_extract\"",
    "Move-Item \"$dir\\_extract\\*\" \"$dir\" -Force",
    "Remove-Item \"$dir\\_extract\" -Recurse -Force"
],
"bin": "clash-verge.exe",
"shortcuts": [["clash-verge.exe", "miaomi"]]
```

**要点**：
- 下载的 exe 在 `pre_install` 时已落在 `$dir`，用 `Get-ChildItem "$dir\*.exe" | Select -First 1` 定位后交给 `Expand-7zipArchive`
- 解包结果可能有同名 exe（`clash-verge.exe` 与内层文件），拍平用 `Move-Item "$dir\_extract\*" "$dir" -Force`；注意 `$PLUGINSDIR`/`$TEMP` 等 NSIS 临时目录会一并解出，可忽略
- 便携目录必须保持 `resources/` 与主程序同目录（electron/tauri 资源查找）
- 若解包后主程序名不确定，先手动 `7z x` 一次确认；参考 `cc-haha.json`（NSIS 解包 + `app-*.7z` 双层回退）与 `sunpack.json`（主程序在子目录）
- 适合：需注册服务/驱动/SHELL 扩展的软件不要用此法，改用 installer 模式（如 uuyc、qingjian）

#### 模式 5b：Inno Setup 解包组装完整便携目录（bcompare 汉化版方式）

汉化/破解安装器通常是 Inno Setup，直接解包可得完整程序集，组装便携目录：

```bash
# 1. 检测 Inno Setup（7z 打不开的 exe 用字符串特征确认）
python3 -c "print('Inno' if b'Inno Setup' in open('Setup.exe','rb').read() else 'other')"

# 2. innounp 解包（输出到 {app} 目录 = 完整程序集）
innounp -x -d_output "Setup.exe"

# 3. 组装便携目录（模仿安装器行为，看 install_script.iss 确认）：
#    - 只保留安装器最终输出的文件（无 ,1/,2 后缀变体！）
#    - 复制 64 位主程序为无后缀名：cp "BCompare,2.exe" BCompare.exe
#    - 复制 64 位汉化翻译：cp "BCompare,2.tr" BCompare.tr
#    - 其余 64 位文件同理：7z,2.dll→7z.dll、PdfToText,2.exe→PdfToText.exe 等
#    - 通用文件直接保留（BCClipboard/BComp/BCShellEx/Patch.exe 等）

# 4. 打包 + 计算 hash
7z a -tzip app-portable.zip * -r -mx9
certutil -hashfile app-portable.zip SHA256
```

**关键要点（踩坑教训）**：
- ⚠️ **不要保留 `,1/,2` 后缀变体文件**！它们只是安装器的 32/64 位源文件，安装器只输出无后缀的最终文件。保留会导致目录错乱（bcompare 5.2.5 教训）
- ⚠️ **7z a 到已存在 zip 是追加不是覆盖**！打包前必须删除旧 zip，否则新旧内容混合（bcompare 混合包教训）
- 打包后必须验证：`7z l zip | grep -c ",1\.\|,2\."` 应为 0
- Inno 6.x 可解包；**Inno 7.0+ innounp/innoextract 均不支持**（报 "not supported version"）

**注册/汉化补丁获取**（注册信息常在独立补丁安装器里）：
- 补丁安装器（如 BCompare-5.2.5_汉化补丁.exe）若无法解包，只能**运行 GUI 安装**提取：
  - 运行补丁安装器 → 安装到 BCompare 目录（或临时目录）
  - 从安装目录提取：注册文件（BC5Key.txt）+ 汉化 DLL（version.dll）等
- 最终便携包必须包含：程序文件 + 注册文件（BC5Key.txt）+ 汉化 DLL（version.dll，若存在）
- 示例：bcompare（5.2.5.32528 汉化便携版，21MB：19 文件含 BC5Key.txt + version.dll）

### 模式 6：单 exe 手动安装

- exe 直传 GitHub Release，post_install 自动启动
- 不设 bin/shortcuts/checkver/autoupdate
- 示例：apollo, iobit, idm, bandizip6, hcsstudio, wps, sougoupy, easytshark, windowsappruntime 等

### 模式 7：MSI 手动安装

- MSI 直引上游 GitHub Release
- Scoop 对 .msi 硬编码自动解包（msiexec /a），无法禁止
- pre_install 从缓存复制 MSI 到 $dir 保存，post_install 自动启动
- Scoop 缓存文件已重命名为 `{app}#{ver}#{hash}.msi`，需用 `{appname}#*.msi` 通配符查找
- 缓存路径通过 `$dir -replace '\\apps\\.*$', '\\cache'` 推导
- 不设 bin/shortcuts/checkver/autoupdate
- 示例：fileconv, cfwarp, keyviz

### 模式 8：qlplugin 插件自启动安装

- .qlplugin 文件直引上游 GitHub Release（或自托管）
- post_install 自动打开文件，用户手动确认安装到 QuickLook
- 设置 checkver + autoupdate
- `myscoop-update.py --add` 已支持 .qlplugin 自动生成 post_install
- 示例：qlcad, qloffice, qlgit

### 中文文件名编码问题（重要）

Windows 下 zip 包内中文文件名在 Scoop 解压后会出现编码损坏（乱码），导致 `bin`/`shortcuts` 找不到文件。**解决方案**：用 `installer.script` 在解压后通过通配匹配 exe 并重命名为 ASCII 名称。

```json
"installer": {
    "script": [
        "$exe = Get-ChildItem \"$dir\" -Filter '*-win-portable.exe' | Select-Object -First 1",
        "if ($exe) { Rename-Item -Path $exe.FullName -NewName 'app-name.exe' }"
    ]
},
"bin": "app-name.exe",
"shortcuts": [["app-name.exe", "中文显示名称"]]
```

> `installer.script` 在 Scoop 解压后、shim 创建前执行。示例：btseed（BT种子转磁力链工具）。

## 常用命令

```bash
# 免下载更新所有第三方软件（推荐）
python3 myscoop-update.py --all

# 获取第三方软件 hash（免下载，从 API digest 读取）
curl -s "https://api.github.com/repos/{owner}/{repo}/releases/latest" | python3 -c "
import sys,json; r=json.load(sys.stdin)
for a in r['assets']:
    print(a['name'], '→', a.get('digest',''))
"

# 计算 hash（本地文件）
certutil -hashfile "file.exe" SHA256 | grep -E "^[a-f0-9]{64}"

# 每次本地提交后重建 progress.md 的"提交历史"章节（rebuild_progress.py 位于 tools/，仅本地维护未入库）
python3 tools/rebuild_progress.py && git add .claude/skills-myscoop/progress.md && git commit -m "progress.md 更新提交历史"

# 上传 release
gh release create vTag "file.exe" --title "中文标题 / English" --notes "中文描述。"

# 查看 zip 结构
7z l "file.zip" | head -30

# 检测安装器类型
7z l "Setup.exe" | grep "Type = "

# Inno Setup 解包
innounp -x -d_output "Setup.exe"

# NSIS 静默安装
"Setup.exe" /S /D=path

# Inno Setup 静默安装
"Setup.exe" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=path

# 验证 manifest
python3 -m json.tool bucket/appname.json
scoop cat myscoop/appname
```

- **镜像测速窗口 3 秒 → 6 秒（2026-10-21）**：`myscoop-update.py` 的 `MIRROR_PROBE_WINDOW` 与 `download.ps1` 的 `$window` **默认值均改为 6**（仍可用 `MYSCOOP_MIRROR_WINDOW` 覆盖）；PS 侧测速范围 `-r` 由 4MB 提到 **8MB**（≥ 1MB/s × 6s，防止高速镜像把测速块提前下完导致速度判定失真）；阈值 **1MB/s 不变**。SKILL 与代码同步。

- **镜像缓存 + 环形遍历（2026-10-21）**：新增 `%LOCALAPPDATA%\myscoop\mirror-cache.json`（**自动生成**、TTL 1h 可配、Python/PS 共用）记录上次达标镜像；下次**先测缓存**，达标即用；不达标则**从缓存的下一个绕到末尾，再回到开头到缓存的前一个**（环形一圈、每项只测一次），全不达标才直链。实测：Python 两轮（首轮遍历并写缓存、次轮打印"沿用上次达标镜像"）；PS 读同一缓存并正确跳过/回退；环形顺序单测（缓存=第3个 → b3,b4,b5,b1,b2 ✓）。

- **`scoop update` 自更新失败（2026-10-23）**：报 `D:\scoop\apps\scoop\current: Is a directory` ×9 + `Invoke-GitLog ... CommitHash 空` + `Update failed`。根因：**`symlink.bat` 把 `lib/download.ps1`/`lib/manifest.ps1` 换成软链接** → `git status` 显示**类型变更 `T`**（file → symlink）→ Scoop 自更新流程被卡（`git diff HEAD` 有改动、`$previousCommit` 取到空）。**修复**：`rm` 两个链接 + `git checkout -- lib/download.ps1 lib/manifest.ps1` 恢复原版 → `scoop update` 成功 → 重新挂链接。**`symlink.bat` 改进**：挂完链接后执行 `git update-index --skip-worktree lib/manifest.ps1 lib/download.ps1`，让 git 忽略这两个文件的类型变更 → 以后 `scoop update` 不再被卡（实测 `scoop update` 成功、`git status` 空、`git ls-files -v` 显示 `S`）。**注意**：Scoop 大版本更新时 `git pull` 仍会覆盖链接（skip-worktree 不阻止 checkout）→ 更新后需重跑 `symlink.bat`。

- **`scoop update` 报 `Is a directory` 的真根因（2026-10-23）**：PowerShell 历史（`ConsoleHost_history.txt` 第 934 行）显示 **10-20 17:53 执行过 `scoop shim add git bash`**。`scoop shim add` 语法为 `add <shim名> <目标>` → 该命令**把名为 `git` 的 shim 指向了 bash**，**覆盖了原 `git.shim`**（原本 → `cmd\git.exe`）。结果所有 `git` 调用实际执行 bash → `git -C <目录> ...` 被 bash 当作"执行命令" → `<目录>: <目录>: Is a directory` ×9 → `git rev-parse HEAD` 返回空 → `$previousCommit` 空 → `Invoke-GitLog` 绑定失败 → `Update failed`。**修复**：`git.shim` 改回 `path = "D:\scoop\apps\git\current\cmd\git.exe"`（错误版备份 `git.shim.bak`）→ `git --version`=2.56.0、`git -C ... rev-parse/log/status` 正常、`scoop update` 成功。**教训：不要用 `scoop shim add git <x>`（会覆盖 git 自身 shim）；给 bash 加 shim 的正确写法是 `scoop shim add bash "<...>\bin\bash.exe"`。**`bash.shim`（多余，manifest 无 bash）保留无害。

## 提交历史

每次提交完成后，将 `git log --oneline --decorate --graph --decorate-refs-exclude=refs/tags/*` 输出更新到此处（必须排除标签装饰——95 个 release 锚点标签全指向同一快照提交，不排除时该行可达数千字符）：

```
* 99461dd (HEAD -> main) handy/ms-gamebar: 禁用脚本输出残留文件内容更新（用户操作，原样提交）
* 79e5100 新增收录 obscam 0.4.0（开源录屏/游戏录制工具）：README 第三方表置顶并重编号（127→128），计数 213→214
* 837e96d (origin/main, origin/HEAD) progress.md 更新提交历史
* ac9dbed 同步 README 第三方版本与日期列
* 625b862 自动更新第三方软件
* 725c068 progress.md 更新提交历史
* 44d3d39 同步 README 第三方版本与日期列
* 668f242 自动更新第三方软件
* 37d02d9 progress.md 更新提交历史
* 546829c 同步 README 第三方版本与日期列
* 601d351 自动更新第三方软件
* a193dc1 progress.md 更新提交历史
* d218708 同步 README 第三方版本与日期列
* eaddf30 自动更新第三方软件
* 1b6a208 progress.md 更新提交历史
* 59d6645 同步 README 第三方版本与日期列
* d4ded0c 自动更新第三方软件
* cdd43ec progress.md 更新提交历史
* 13bd948 同步 README 第三方版本与日期列
* 615a0e2 自动更新第三方软件
* b92df42 progress.md 更新提交历史
* c6c1ed9 handy/ms-gamebar: 新增禁用/启用 Xbox Game Bar 脚本（用户自放），README 目录树同步
* 8557355 progress.md 更新提交历史
* dd581f6 同步 README 第三方版本与日期列
* 7607976 自动更新第三方软件
* 484adc7 progress.md 更新提交历史
* 65f40eb 新增收录 fsunshine（Foundation Sunshine 2027.101.102732.杂鱼）：notes 注明首次运行需 install_portable.bat，修正 tag_regex/autoupdate 与 persist(config) 并迁移配置
* e157ad5 progress.md 更新提交历史
* 516aa0a winc: 许可证按上游最新更正为 GPL-3.0
* f2cdfba progress.md 更新提交历史
* de89ff5 winc: 增加 persist（data 目录）并迁移现有配置到 persist
* fc438e3 progress.md 更新提交历史
* abcbe8e 同步 README 第三方版本与日期列
* bca53ac 自动更新第三方软件
* ced3e7a progress.md 更新提交历史
* dc4e469 同步 README 第三方版本与日期列
* 702b45f 自动更新第三方软件
* cc28fb8 winshun: update to 0.99.41
* 01fffcb progress.md 更新提交历史
* 8efe148 新增收录 motty 0.5.23（SSH/SFTP/VNC 原生桌面客户端）+ motty-data 持久化到 persist
* cd50ded progress.md 更新提交历史
* 5ac7cda 同步 README 第三方版本与日期列
* cebdd81 自动更新第三方软件
* 8a8bce0 progress.md 更新提交历史
* 4fc3c48 同步 README 第三方版本与日期列
* 7a98e8d 自动更新第三方软件
* d7675fe progress.md 更新提交历史
* 85dfeb8 同步 README 第三方版本与日期列
* 41fb3db 自动更新第三方软件
* f33aee0 progress.md 更新提交历史
* 0c5a263 同步 README 第三方版本与日期列
* c626496 自动更新第三方软件
* 808d9d4 progress.md 更新提交历史
* 23d2921 同步 README 第三方版本与日期列
* d94c91a 自动更新第三方软件
* 6d5c880 progress.md 更新提交历史
* 0394e41 同步 README 第三方版本与日期列
* f372932 自动更新第三方软件
* f6d3879 winshun: update to 0.99.39
* e2eb887 progress.md 更新提交历史
* 4543739 同步 README 第三方版本与日期列
* 3b3a3bb 自动更新第三方软件
* d429710 progress.md 更新提交历史
* 30aaf26 同步 README 第三方版本与日期列
* e3f99b2 自动更新第三方软件
* 8e8efd4 progress.md 更新提交历史
* bf83700 同步 README 第三方版本与日期列
* 40ad784 自动更新第三方软件
* 1abe473 progress.md 更新提交历史
* 930dac6 progress.md 更新提交历史
* 360d567 同步 README 第三方版本与日期列
* 71f3c9e 自动更新第三方软件
* 1072062 progress.md 更新提交历史
* 58e31ce 修复 CI 告警：egolite 0.6.6.32 自托管包更新 + magpiee 适配 v0.7.2-hotfix-experimental 热修资产
* 95732fc progress.md 更新提交历史
* 6e68dfd 同步 README 第三方版本与日期列
* 896dd55 自动更新第三方软件
* d500d55 progress.md 更新提交历史
* 9ad3958 progress.md 当前状态截止日期更新为 2026-12-30
* f56bdab progress.md 更新提交历史
* 9d50a09 修复直连模式下 sysinternals 等 bucket 的代理 remote 残留：两脚本补直连回切（含非主人 myscoop）并扩展代理前缀匹配
* 43a87d0 progress.md 更新提交历史
* a8d4023 同步 README 第三方版本与日期列
* 44a2943 自动更新第三方软件
* a79a8db progress.md 更新提交历史
* fc77050 同步 README 第三方版本与日期列
* 24cbd91 自动更新第三方软件
* f516c39 progress.md 更新提交历史
* ec56741 同步 README 第三方版本与日期列
* 63915d8 自动更新第三方软件
* 9dbc213 progress.md 更新提交历史
* 2923095 同步 README 第三方版本与日期列
* 30c9962 自动更新第三方软件
* 6662013 progress.md 更新提交历史
* 533223e 同步 README 第三方版本与日期列
* ca71eae 自动更新第三方软件
* 07fcfb0 progress.md 更新提交历史
* 1fec692 同步 README 第三方版本与日期列
* 3ae0d57 自动更新第三方软件
* 1c37d8b progress.md 更新提交历史
* e19132e 同步 README 第三方版本与日期列
* 6574a94 自动更新第三方软件
* ad36e8f progress.md 更新提交历史
* f54c7fc 同步 README 第三方版本与日期列
* 1e82b63 自动更新第三方软件
* 191727e progress.md 更新提交历史
* f985442 同步 README 第三方版本与日期列
* 653820c 自动更新第三方软件
* 80681e0 progress.md 更新提交历史
* 7aeeb29 同步 README 第三方版本与日期列
* 2b7f497 自动更新第三方软件
* beab291 progress.md 更新提交历史
* 22fee8f 同步 README 第三方版本与日期列
* a5d6222 自动更新第三方软件
* f6161df progress.md 更新提交历史
* 82b2239 同步 README 第三方版本与日期列
* ab97dc6 自动更新第三方软件
* d0cb949 progress.md 更新提交历史
* 7626b13 同步 README 第三方版本与日期列
* cf70083 自动更新第三方软件
* 6890a5a progress.md 更新提交历史
* df327ce 同步 README 第三方版本与日期列
* 764af81 自动更新第三方软件
* 50af826 progress.md 更新提交历史
* b11a043 同步 README 第三方版本与日期列
* f65d350 自动更新第三方软件
* dfa01ec progress.md 更新提交历史
* a3db704 同步 README 第三方版本与日期列
* 7fbee7a 自动更新第三方软件
* 9673552 winshun: update to 0.99.30
* 2021c2e progress.md 更新提交历史
* 323e91a 回退 netcatty 到 1.2.4：上游撤下 v2.0.0 release 导致直链与镜像全部 404
* 6dae41d progress.md 更新提交历史
* 95d5bd8 修复 netcatty 2.0.0 资产改名：改为 Rust 版 zip 便携（Netcatty-$version-win-x64.zip），删除 NSIS 解包 pre_install
* bf2d7ed progress.md 更新提交历史
* 6c18232 同步 README 第三方版本与日期列
* b78a96c 自动更新第三方软件
* 2076c1c progress.md 更新提交历史
* cfd8217 同步 README 第三方版本与日期列
* b52c455 自动更新第三方软件
* 6006ff2 progress.md 更新提交历史
* a39c381 同步 README 第三方版本与日期列
* bec72b1 自动更新第三方软件
* ab0653d progress.md 更新提交历史
* 86bbc29 同步 README 第三方版本与日期列
* 434353b 自动更新第三方软件
* 657c4b6 progress.md 更新提交历史
* cf37eb7 同步 README 第三方版本与日期列
* 59614e7 自动更新第三方软件
* 30859ff progress.md 更新提交历史
* d71e449 javsub: 添加 persist（config/models/outputs/cache）并迁移现有数据到 persist
* 2ffb231 progress.md 更新提交历史
* fd61b39 同步 README 第三方版本与日期列
* 149fac0 自动更新第三方软件
* ff03527 progress.md 更新提交历史
* 8b670f1 新增收录 javsub 1.1.9（jav-sub 修改版，日语视频字幕生成）：README 第三方表置顶并重编号（124→125），计数 210→211
* 714ca60 progress.md 更新提交历史
* dd7c688 同步 README 第三方版本与日期列
* dfebbcb 自动更新第三方软件
* dafe31d progress.md 更新提交历史
* 4664340 修复 CI 告警：ghx 2.3.2 资产改名适配（ghx-$version.zip）+ egolite 0.6.6.28 自托管包更新
* 8878b0d progress.md 更新提交历史
* ee6604e 同步 README 第三方版本与日期列
* 0d193ca 自动更新第三方软件
* 3b200d8 progress.md 更新提交历史
* 13c78eb 同步 README 第三方版本与日期列
* d3c3cda 自动更新第三方软件
* 9778852 progress.md 更新提交历史
* d14a64d 同步 README 第三方版本与日期列
* ec43e29 自动更新第三方软件
* 9681773 progress.md 更新提交历史
* efd3e39 同步 README 第三方版本与日期列
* 868612c 自动更新第三方软件
* 57b78b8 progress.md 更新提交历史
* ef0f5b5 同步 README 第三方版本与日期列
* 8edba9e 自动更新第三方软件
* 41319c4 progress.md 更新提交历史
* 6f54758 同步 README 第三方版本与日期列
* ed7a7b2 自动更新第三方软件
* 4dc2775 progress.md 更新提交历史
* 270cdcf handy: 新增 VMware Workstation 一键汉化脚本 v1.2.4（用户自放），README 目录树同步
* 4278ab2 progress.md 更新提交历史
* 85adc08 新建 handy/ 收纳个人随手工具：10 个脚本从根目录迁入，README 同步（symlink.bat 只扫根目录不受影响）
* 65012bd progress.md 更新提交历史
* 27087ff ghx: 修复 2.3.1 解压失败（上游 zip 改为扁平结构，删除 extract_dir）
* a500b57 progress.md 更新提交历史
* 23d3cc1 winshun: 修复卸载卡在 pre_uninstall（Start-Process -Wait 会等重启后的 explorer，改 -PassThru + WaitForExit）
* ab2d685 winshun: update to 0.99.28
* 3daafe9 progress.md 更新提交历史
* 740f9a8 同步 README 第三方版本与日期列
* 479006f 自动更新第三方软件
* a53f859 progress.md 更新提交历史
* b3ed446 同步 README 第三方版本与日期列
* 6a08418 自动更新第三方软件
* 125310e progress.md 更新提交历史
* 8ed135a 同步 README 第三方版本与日期列
* 37f9d75 自动更新第三方软件
* 52a0f29 progress.md 更新提交历史
* b3b583e 同步 README 第三方版本与日期列
* 71314ea 自动更新第三方软件
* a3d580e progress.md 更新提交历史
* 5eb851e 同步 README 第三方版本与日期列
* b78dc18 自动更新第三方软件
* 6e692a9 progress.md 更新提交历史
* ac201f4 同步 README 第三方版本与日期列
* 3ab0d82 自动更新第三方软件
* e8afe0f progress.md 更新提交历史
* 9008cef 同步 README 第三方版本与日期列
* 528e687 自动更新第三方软件
* 8873bda progress.md 更新提交历史
* 2bf0d65 同步 README 第三方版本与日期列
* f90a4b2 自动更新第三方软件
* cd58a21 progress.md 更新提交历史
* 195f527 同步 README 第三方版本与日期列
* 7406d01 自动更新第三方软件
* f410e0f progress.md 更新提交历史
* 8e3e951 同步 README 第三方版本与日期列
* 42b7dc2 自动更新第三方软件
* 13b761b progress.md 更新提交历史
* aa961cb 同步 README 第三方版本与日期列
* 139b409 自动更新第三方软件
* f6075c1 progress.md 更新提交历史
* 20abc21 同步 README 第三方版本与日期列
* 43ecafd 自动更新第三方软件
* 11a363c progress.md 更新提交历史
* 39c3583 同步 README 第三方版本与日期列
* a7ac3ba 自动更新第三方软件
* ea3a6c7 progress.md 更新提交历史
* caebbf8 同步 README 第三方版本与日期列
* e11e14e 自动更新第三方软件
* 136d5a9 progress.md 更新提交历史
* e589b95 新增收录 moli（Moli 1.1.35，面向 AI Agent 的无头浏览器，zip 便携）
* fd820e0 progress.md 更新提交历史
* 2ba8ae2 同步 README 第三方版本与日期列
* 968219f 自动更新第三方软件
* 58bbab2 progress.md 更新提交历史
* 87aa152 修复 minidock 4.0.0 改名：单 exe 资产 MiniDock-4.0.0.exe
* f3d5a83 progress.md 更新提交历史
* cced8f2 同步 README 第三方版本与日期列
* 3ed6b7e 自动更新第三方软件
* 3296e1c progress.md 更新提交历史
* 15a48b1 同步 README 第三方版本与日期列
* 3efd597 自动更新第三方软件
* 93f1707 progress.md 更新提交历史
* bab90c5 同步 README 第三方版本与日期列
* 14477f4 自动更新第三方软件
* f5d9cf6 progress.md 更新提交历史
* b9aec0a 同步 README 第三方版本与日期列
* dd80a3c 自动更新第三方软件
* 44f5edc progress.md 更新提交历史
* fec66e2 同步 README 第三方版本与日期列
* 3035d9e 自动更新第三方软件
* c3ef39f progress.md 更新提交历史
* 79b8b30 同步 README 第三方版本与日期列
* 15fdea2 自动更新第三方软件
* 6914077 progress.md 更新提交历史
* f125636 同步 README 第三方版本与日期列
* 7a7f3ec 自动更新第三方软件
* 502b505 progress.md 更新提交历史
* dcb959a 同步 README 第三方版本与日期列
* 5c9223c 自动更新第三方软件
* a1a33cd progress.md 更新提交历史
* 084d57c 同步 README 第三方版本与日期列
* 75d41aa 自动更新第三方软件
* a3e0283 progress.md 更新提交历史
* 170afcf 同步 README 第三方版本与日期列
* 0dca016 自动更新第三方软件
* abd13d7 progress.md 更新提交历史
* d0cbdbd 同步 README 第三方版本与日期列
* 30077c7 自动更新第三方软件
* d5f5917 progress.md 更新提交历史
* 6d6a724 同步 README 第三方版本与日期列
* 0530241 自动更新第三方软件
* 8907a86 progress.md 更新提交历史
* 96cda72 同步 README 第三方版本与日期列
* cf23903 自动更新第三方软件
* 34ef823 progress.md 更新提交历史
* 21e4b48 修复 ecopaste 2.1.0 资产改名；cinetry 加 tag_regex 升 0.9.0.4；egolite 升 0.6.5.39
* ec0177b progress.md 更新提交历史
* 3e2ae8e 同步 README 第三方版本与日期列
* b4a167d 自动更新第三方软件
* 21fc375 progress.md 更新提交历史
* dc86d08 同步 README 第三方版本与日期列
* 7376bf7 自动更新第三方软件
* f79b72d progress.md 更新提交历史
* d8b6ea3 同步 README 第三方版本与日期列
* cb5163d 自动更新第三方软件
* 97d27cf progress.md 更新提交历史
* caddcd6 同步 README 第三方版本与日期列
* c70702c 自动更新第三方软件
* 8bd94eb progress.md 更新提交历史
* 349d915 同步 README 第三方版本与日期列
* 64f8e3d 自动更新第三方软件
* 8b862bf progress.md 更新提交历史
* fd0ac19 同步 README 第三方版本与日期列
* 70989bf 自动更新第三方软件
* a2e2756 progress.md 更新提交历史
* 19e6788 新增收录 framerust（Frame Rust 2.3.3，zip 便携）
* fd7a34f progress.md 更新提交历史
* fbe037e 同步 README 第三方版本与日期列
* 2a62d70 自动更新第三方软件
* 67f3e90 progress.md 更新提交历史
* ea4fe64 新增收录 concat（Concat 0.2.14，Inno 解包）
* 7c40c2d progress.md 更新提交历史
* aef35da 新增收录 reimsgo（Reims-Go 0.3.1-alpha.5，zip 便携；修 tag_regex 防降级与固定 bin）
* 7a98a9e progress.md 更新提交历史
* 42261d2 同步 README 第三方版本与日期列
* 9f2f298 自动更新第三方软件
* 440b7b2 progress.md 更新提交历史
* ad1b907 同步 README 第三方版本与日期列
* 03aea81 自动更新第三方软件
* 254e92f progress.md 更新提交历史
* 172ead0 新增收录 dotisle（DotIsle 点屿 5.6.2，7z 便携）
* 951cf34 progress.md 更新提交历史
* 27707b8 --fill-bin/--dl 支持 7z 探测补全；exe 候选过滤助手并短名优先
* be2a537 progress.md 更新提交历史
* 5eaa407 新增收录 obscura（Obscura 0.2.9，zip 便携）
* 4aa740e progress.md 更新提交历史
* e52c63b 同步 README 第三方版本与日期列
* 0d26069 自动更新第三方软件
* 9f62387 progress.md 更新提交历史
* f69e3dc 同步 README 第三方版本与日期列
* f29de27 自动更新第三方软件
* d452cb2 progress.md 更新提交历史
* e7082c9 同步 README 第三方版本与日期列
* 4fc17f8 自动更新第三方软件
* 2063605 progress.md 更新提交历史
* 521c7a7 同步 README 第三方版本与日期列
* cfa0320 自动更新第三方软件
* 903c70b progress.md 更新提交历史
* 73d572f 同步 README 第三方版本与日期列
* 1c87115 自动更新第三方软件
* 3295fab progress.md 更新提交历史
* 7430dcf 同步 README 第三方版本与日期列
* 715b927 自动更新第三方软件
* bc9c2f1 progress.md 更新提交历史
* d59f250 同步 README 第三方版本与日期列
* 2f87eda 自动更新第三方软件
* 40c4e00 progress.md 更新提交历史
* 7092875 同步 README 第三方版本与日期列
* 8a7c69c 自动更新第三方软件
* bacfd98 progress.md 更新提交历史
* 1fe249d 同步 README 第三方版本与日期列
* 57e9af9 自动更新第三方软件
* 07d35fe progress.md 更新提交历史
* 78e8c96 同步 README 第三方版本与日期列
* f1446cc 自动更新第三方软件
* befeb5d progress.md 更新提交历史
* 15ebf14 同步 README 第三方版本与日期列
* 71953e8 自动更新第三方软件
* e746cae progress.md 更新提交历史
* 30d57c7 同步 README 第三方版本与日期列
* acb41c4 自动更新第三方软件
* 5f92da4 progress.md 更新提交历史
* 6fd9953 新增收录 recomplauncher（RecompLauncher 0.95.0-beta.2，NSIS 解包）
* c49576e progress.md 更新提交历史
* 05e00f7 同步 README 第三方版本与日期列
* 12fc5b2 自动更新第三方软件
* d946f9a progress.md 更新提交历史
* 2cdd075 修复资产过滤（.js/.css 网页源码）；新增收录 mamekeynote（MameKeyNote 0.2.7）
* 88dadad progress.md 更新提交历史
* 044dac7 新增收录 mypic（MyPic 1.0.4，zip 便携）
* 0c81e3b progress.md 更新提交历史
* 3480c59 同步 README 第三方版本与日期列
* 42aa401 自动更新第三方软件
* 3764124 progress.md 更新提交历史
* 06324e1 新增收录 tailremote（TailRemote 2.2.0，zip 便携）
* 8b5ab19 progress.md 更新提交历史
* fa43ffb 同步 README 第三方版本与日期列
* 5e5b72b 自动更新第三方软件
* 63eae0e progress.md 更新提交历史
* 32838a6 同步 README 第三方版本与日期列
* feabff4 自动更新第三方软件
* 42c1c8b progress.md 更新提交历史
* 0b4e8fa 同步 README 第三方版本与日期列
* d395927 自动更新第三方软件
* e80b76b progress.md 更新提交历史
* eae25b1 同步 README 第三方版本与日期列
* 7b48cd4 自动更新第三方软件
* e3d00e1 progress.md 更新提交历史
* f8dda75 同步 README 第三方版本与日期列
* ce331dc 自动更新第三方软件
* 5bebeea progress.md 更新提交历史
* 17c0a02 同步 README 第三方版本与日期列
* 19fa89a 自动更新第三方软件
* 06f3e01 progress.md 更新提交历史
* 47aa914 同步 README 第三方版本与日期列
* cd6e9e3 自动更新第三方软件
* ca863fe progress.md 更新提交历史
* 9a1c84a 修复 vmware 26H2 资产命名；egolite 升级 0.6.5.36
* 2d8453b progress.md 更新提交历史
* d8d8f4b 同步 README 第三方版本与日期列
* d1993f0 winshun: Update to version 0.98.3
* 99af288 progress.md 更新提交历史
* 1101594 新增收录 kwikpaste（KwikPaste 2.1.1，补 persist data）
* a004fcd progress.md 更新提交历史
* 9c72676 新增收录 deskbox（DeskBox 1.6.3，Inno 解包）
* 47683b3 progress.md 更新提交历史
* dd7c965 同步 README 第三方版本与日期列
* 7682d4a 自动更新第三方软件
* dc8e6bd progress.md 更新提交历史
* af93225 同步 README 第三方版本与日期列
* 11e9300 自动更新第三方软件
* 46e52a8 progress.md 更新提交历史
* e22fb9a 同步 README 第三方版本与日期列
* 014c5f3 自动更新第三方软件
* cfb5e9d progress.md 更新提交历史
* 9db9336 同步 README 第三方版本与日期列
* 9e56332 自动更新第三方软件
* ca82563 progress.md 更新提交历史
* 7967a74 同步 README 第三方版本与日期列
* 57b8ab5 自动更新第三方软件
* 82410b9 progress.md 更新提交历史
* 9e61c83 同步 README 第三方版本与日期列
* 58774ae 自动更新第三方软件
* 3250152 progress.md 更新提交历史
* f216c45 同步 README 第三方版本与日期列
* 19dc495 自动更新第三方软件
* e0c3069 progress.md 更新提交历史
* 522a1d5 同步 README 第三方版本与日期列
* e354380 自动更新第三方软件
* ab45ae0 progress.md 更新提交历史
* 4f095dd progress.md 更新提交历史
* a9387e8 同步 README 第三方版本与日期列
* c5d18f5 自动更新第三方软件
* d99e63f progress.md 更新提交历史
* e22e5e7 同步 README 第三方版本与日期列
* b0f4958 自动更新第三方软件
* 1dbccff winshun: Update to version 0.96.1
* 493b3bc progress.md 更新提交历史
* 8679cd5 同步 README 第三方版本与日期列
* 0a4b618 自动更新第三方软件
* 27d0c69 progress.md 更新提交历史
* 99f7376 progress.md 更新提交历史
* 9e93502 同步 README 第三方版本与日期列
* d210e1a 自动更新第三方软件
* 4a4b001 progress.md 更新提交历史
* 093f2ea 同步 README 第三方版本与日期列
* 7088eae 自动更新第三方软件
* 4f9a60d progress.md 更新提交历史
* 94a92e6 同步 README 第三方版本与日期列
* 936a1b0 自动更新第三方软件
* 793acf3 progress.md 更新提交历史
* fb2f5dd 同步 README 第三方版本与日期列
* b613c92 自动更新第三方软件
* 0b7781b progress.md 更新提交历史
* a3abc0a 移除 sumail（上游仓库已设为私有）；README 重编号与计数同步
* 7a515f1 progress.md 更新提交历史
* 25f723c 精简 README 类型列为统一短标签（恢复原 Markdown 表格）
* 3a5201c Revert "README 清单表改为 HTML 表格：类型列收窄，消除横向滚动"
* afeec70 progress.md 更新提交历史
* cddf992 README 清单表改为 HTML 表格：类型列收窄，消除横向滚动
* 4d80c6f progress.md 更新提交历史
* d7c9997 同步 README 第三方版本与日期列
* 3e2445f 自动更新第三方软件
* 85cbec6 progress.md 更新提交历史
* 35d4e68 同步 README 第三方版本与日期列
* 47337e9 自动更新第三方软件
* df827eb progress.md 更新提交历史
* 67ffa91 同步 README 第三方版本与日期列
* 6d54451 自动更新第三方软件
* 74adaf2 progress.md 更新提交历史
* bdbe155 同步 README 第三方版本与日期列
* 18838cc 自动更新第三方软件
* 1c09e9e progress.md 更新提交历史
* d308440 同步 README 第三方版本与日期列
* 4fea3de 自动更新第三方软件
* fea66f9 winshun: Update to version 0.95.1
* 157a97c progress.md 更新提交历史
* 944629f 新增收录 letrecovery（LetRecovery 2026.11.14，7z 便携官方 release）
* 42e9a99 progress.md 更新提交历史
* ae264a4 cmm-plus 升级 1.9.1：解除 1.8.1 固定，修复 UAC 关闭环境启动问题
* 1715193 progress.md 更新提交历史
* 9bcfc50 同步 README 第三方版本与日期列
* e40ad37 自动更新第三方软件
* 660c17f progress.md 更新提交历史
* b37b284 同步 README 第三方版本与日期列
* 6f072d7 自动更新第三方软件
* d3af06b progress.md 更新提交历史
* 28a37e8 新增收录 ghx（ghx 2.0.3，GitHub 加速器，zip 官方 release）
* e93d287 progress.md 更新提交历史
* 62b800d 同步 README 第三方版本与日期列
* cd41901 自动更新第三方软件
* 627ebd6 (backup-20261215-ghx) winshun: Update to version 0.94.2
* c5c9732 progress.md 更新提交历史
* f8efd61 同步 README 第三方版本与日期列
* 1e403c8 自动更新第三方软件
* 9fae101 progress.md 更新提交历史
* 07d0381 同步 README 第三方版本与日期列
* f4c01f4 自动更新第三方软件
* 65c2e3d winshun: Update to version 0.94.1
* 88e17cd progress.md 更新提交历史
* 277744e progress.md 更新提交历史
* 230d545 同步 README 第三方版本与日期列
* c28b1a8 自动更新第三方软件
* d03bb0c progress.md 更新提交历史
* 9ca48b2 新增收录 winrust（WinRust 0.8.2，官方交互式安装器）
* d71b17e progress.md 更新提交历史
* 46e775b 同步 README 第三方版本与日期列
* f2e3ca2 自动更新第三方软件
* 4d7d15e progress.md 更新提交历史
* 391ee6c 同步 README 第三方版本与日期列
* fbb1992 自动更新第三方软件
* 3b9b0ed progress.md 更新提交历史
* 22c7705 同步 README 第三方版本与日期列
* cca0df6 自动更新第三方软件
* f0fe3cc progress.md 更新提交历史
* 23783e9 新增收录 kurocat（KuroCat 5.2.4，官方 NSIS 解包）
* 865df21 progress.md 更新提交历史
* feda6f9 新增 --add 资产交互选择（★ 勾选，默认第 1 项）
* 8be74d6 progress.md 更新提交历史
* 5f50797 同步 README 第三方版本与日期列
* db83dba 自动更新第三方软件
* ee3d143 progress.md 更新提交历史
* 24ca753 同步 README 第三方版本与日期列
* c919bb3 自动更新第三方软件
* 300a1ad progress.md 更新提交历史
* 894cef2 同步 README 第三方版本与日期列
* a523005 自动更新第三方软件
* fe77492 progress.md 更新提交历史
* 37605ee 同步 README 第三方版本与日期列
* 62c5ccc 自动更新第三方软件
* 3c83685 progress.md 更新提交历史
* 20e024d 同步 README 第三方版本与日期列
* a8157f9 自动更新第三方软件
* 331a84b progress.md 更新提交历史
* 9a1dd46 修复 dsh stable 路径 404；升级 egolite 0.6.5.30
* 97a3aed progress.md 更新提交历史
* 982d009 同步 README 第三方版本与日期列
* a4c93ec 自动更新第三方软件
* f15a1df progress.md 更新提交历史
* db6f97e 同步 README 第三方版本与日期列
* 475ebe6 自动更新第三方软件
* ea3a04b progress.md 更新提交历史
* 49bfccc 同步 README 第三方版本与日期列
* 1e33ca2 自动更新第三方软件
* b8df874 progress.md 更新提交历史
* fec05d4 同步 README 第三方版本与日期列
* e7da216 自动更新第三方软件
* 9c52643 progress.md 更新提交历史
* dfec782 同步 README 第三方版本与日期列
* 1176db9 自动更新第三方软件
* cd1ad7a progress.md 更新提交历史
* 01bc7ac 同步 README 第三方版本与日期列
* 27e5600 自动更新第三方软件
* f6c115a progress.md 更新提交历史
* 06a2f9c 同步 README 第三方版本与日期列
* f6c36f3 自动更新第三方软件
* 8a4e47e progress.md 更新提交历史
* 4980a19 同步 README 第三方版本与日期列
* 7a220bd 自动更新第三方软件
* f4f97ec progress.md 更新提交历史
* c746bb4 同步 README 第三方版本与日期列
* 67f2ca3 自动更新第三方软件
* 39a97c4 zhiyuime 1.7.80
* 0ed4d92 progress.md 更新提交历史
* 80e4743 同步 README 第三方版本与日期列
* 3b31066 自动更新第三方软件
* 58a902b progress.md 更新提交历史
* 83f1a9d 同步 README 第三方版本与日期列
* 2ba03de 自动更新第三方软件
* 89cc866 progress.md 更新提交历史
* 13b6814 同步 README 第三方版本与日期列
* 3b793c5 自动更新第三方软件
* fb113b7 progress.md 更新提交历史
* 4c27683 同步 README 第三方版本与日期列
* 63bd723 自动更新第三方软件
* 615ad48 progress.md 更新提交历史
* 81c772a 修复 raptim 0.1.6 打包方式变更：改为 portable zip，bin raptim.exe
* 419f383 progress.md 更新提交历史
* a2002ae 同步 README 第三方版本与日期列
* f8ffa18 自动更新第三方软件
* d322baf progress.md 更新提交历史
* 5756f6c 同步 README 第三方版本与日期列
* cb3e879 自动更新第三方软件
* b374eaa progress.md 更新提交历史
* 7a40682 同步 README 第三方版本与日期列
* 51b80e7 自动更新第三方软件
* 6b83470 progress.md 更新提交历史
* 1850310 同步 README 第三方版本与日期列
* ac250f2 自动更新第三方软件
* 45d736b progress.md 更新提交历史
* 0955682 同步 README 第三方版本与日期列
* 1f9e533 自动更新第三方软件
* d3ba98c progress.md 更新提交历史
* 298c3a2 progress.md 更新提交历史
* 1da6498 同步 README 第三方版本与日期列
* faf2462 自动更新第三方软件
* c7164ac progress.md 更新提交历史
* 352ab3c nowsubb
* 1658d30 progress.md 更新提交历史
* 4f0cadc 同步 README 第三方版本与日期列
* 17596b8 自动更新第三方软件
* 2d5f16f progress.md 更新提交历史
* a0b1a5f nowsubb
* 28c99c3 progress.md 更新提交历史
* e4e17d7 nowsub/nowsubb 说明模型引擎均在各自 persist，升级不重下载
* a58b74c progress.md 更新提交历史
* 756b6a4 同步 README 第三方版本与日期列
* c82f0e4 自动更新第三方软件
* 1385599 progress.md 更新提交历史
* f0dc3d7 nowsubb
* 96c449a progress.md 更新提交历史
* bddcc3b nowsubb
* 5f23b07 progress.md 更新提交历史
* 882a5f2 新增 nowsubb：参考 nowsub 固定名+persist，与官方版配置共存
* 1f7952c progress.md 更新提交历史
* bc14887 同步 README 第三方版本与日期列
* d493699 自动更新第三方软件
* f04e45a progress.md 更新提交历史
* 15b2fbb 修复 winsdk 2.7.2 hash 失败：展开版本变量并加 HTML 下载守卫
* 8d05ae2 winshun: Update to version 0.78.2
* f0d9bb3 progress.md 更新提交历史
* 21826e2 opaldesk checkver 限定 v1.0.x 应用发布，避开插件 release
* c24410c progress.md 更新提交历史
* ae21f7d 同步 README 第三方版本与日期列
* 2f8e3aa 自动更新第三方软件
* 3ff37b1 progress.md 更新提交历史
* 5b9928c 同步 README 第三方版本与日期列
* b34fd4e 自动更新第三方软件
* 6c174ef progress.md 更新提交历史
* 33bec94 同步 README 第三方版本与日期列
* b311282 自动更新第三方软件
* 83edcbb progress.md 更新提交历史
* 1f15a93 同步 README 第三方版本与日期列
* dd99c9f 自动更新第三方软件
* 00dcd15 progress.md 更新提交历史
* d5a7386 同步 README 第三方版本与日期列
* d15cada 自动更新第三方软件
* abc5845 progress.md 更新提交历史
* 7ecc2f9 egolite 升级 0.6.4.33（打包自托管资产）
* d19c178 progress.md 更新提交历史
* 7f23602 CI 日志补全清单名：内容未变跳过时输出 manifest 与版本变化
* 8a5fd6a progress.md 更新提交历史
* 46aa68a 同步 README 第三方版本与日期列
* c533044 自动更新第三方软件
* 4196b12 progress.md 更新提交历史
* 21b31ce 同步 README 第三方版本与日期列
* 31221f6 自动更新第三方软件
* dad3cc4 progress.md 更新提交历史
* ee502e1 同步 README 第三方版本与日期列
* 1e78808 自动更新第三方软件
* 8c0afd8 progress.md 更新提交历史
* 540bf09 同步 README 第三方版本与日期列
* c47be29 自动更新第三方软件
* 2723fbc progress.md 更新提交历史
* 257f0ac 同步 README 第三方版本与日期列
* cd5abea 自动更新第三方软件
* 40cd8c6 progress.md 更新提交历史
* 99ec51c 同步 README 第三方版本与日期列
* b982130 自动更新第三方软件
* 330f96d progress.md 更新提交历史
* 9fac87a 同步 README 第三方版本与日期列
* 23e5e93 自动更新第三方软件
* c302684 progress.md 更新提交历史
* 2c0d7aa 同步 README 第三方版本与日期列
* caf2c56 自动更新第三方软件
* f352676 progress.md 更新提交历史
* 03d18ca 同步 README 第三方版本与日期列
* 9a32817 自动更新第三方软件
* a7e501e winshun: Update to version 0.73.1
* 7954683 progress.md 更新提交历史
* 8823f86 同步 README 第三方版本与日期列
* e81cdea 自动更新第三方软件
* 3e79f5b progress.md 更新提交历史
* 7b34168 同步 README 第三方版本与日期列
* 60fec08 自动更新第三方软件
* 5cf82e8 progress.md 更新提交历史
* c44aa1d 同步 README 第三方版本与日期列
* de847ad 自动更新第三方软件
* 8b61c8f progress.md 更新提交历史
* 3fe4f8f progress.md 更新提交历史
* 60f1db1 同步 README 第三方版本与日期列
* 8857a60 自动更新第三方软件
* a783b3b progress.md 更新提交历史
* 456b9c9 同步 README 第三方版本与日期列
* 5f96a7c 自动更新第三方软件
* 3f656b2 progress.md 更新提交历史
* b34b865 同步 README 第三方版本与日期列
* 55d347c 自动更新第三方软件
* 508d622 progress.md 更新提交历史
* 6999479 同步 README 第三方版本与日期列
* 625ff95 自动更新第三方软件
* 4660ba7 progress.md 更新提交历史
* fc9864b 同步 README 第三方版本与日期列
* ded62ab 自动更新第三方软件
* a56836e winshun 0.70.2
* b70e902 progress.md 更新提交历史
* 2c4dcb9 同步 README 第三方版本与日期列
* 483b8ce 自动更新第三方软件
* 13002ce progress.md 更新提交历史
* 9ad8b2f 同步 README 第三方版本与日期列
* a42c91c 自动更新第三方软件
* 280e4f0 progress.md 更新提交历史
* 09ebccc 同步 README 第三方版本与日期列
* 79f67f9 自动更新第三方软件
* 7cef417 progress.md 更新提交历史
* 2bab2cc 同步 README 第三方版本与日期列
* 05ca90c 自动更新第三方软件
* 8a95308 progress.md 更新提交历史
* 13f3ff7 同步 README 第三方版本与日期列
* 1229478 自动更新第三方软件
* 16b841e progress.md 更新提交历史
* 3310c5f 同步 README 第三方版本与日期列
* 59f85ce 自动更新第三方软件
* 52e9e4e progress.md 更新提交历史
* 1eb6193 恢复 sdkm 自动 init：上游 0.6.5 已修复 PATH 类型覆盖 bug
* ca629a9 winshun 0.69.1
* 76a310a progress.md 更新提交历史
* 92c034a 同步 README 第三方版本与日期列
* 1e2238c 自动更新第三方软件
* 04a778c winshun 0.67.4
* ebc2744 progress.md 更新提交历史
* 9bbfb8a 同步 README 第三方版本与日期列
* 26eb287 自动更新第三方软件
* ac1d2e6 progress.md 更新提交历史
* 3e267cc 同步 README 第三方版本与日期列
* c0ace57 自动更新第三方软件
* 1f7e904 progress.md 更新提交历史
* 45f1399 同步 README 第三方版本与日期列
* 9a7c541 自动更新第三方软件
* f40db2b progress.md 更新提交历史
* 9817c32 修复 nowsub 便携判定：固定名改为 NowSub-portable.exe
* 417a1a5 progress.md 更新提交历史
* 1ef42fd 修复 README 冲突残留；nowsub 持久化 nowsub-data（配置/模型/皮肤）
* ef207c6 新增收录 nowsub 0.2.27（NowSub，第三方官方，portable zip）
* 371cf50 progress.md 更新提交历史
* affec8d 同步 README 第三方版本与日期列
* c4156e7 自动更新第三方软件
* adc643e progress.md 更新提交历史
* 3baf51b 新增收录 opaldesk 1.0.31（OpalDesk，第三方官方，NSIS 解包）
* c6dbedf progress.md 更新提交历史
* e7691b7 同步 README 第三方版本与日期列
* 7cd8c90 自动更新第三方软件
* e1fe6d7 winshun 0.67.3
* f815b30 winshun 0.67.2
* 03506b7 progress.md 更新提交历史
* c5dde7d 同步 README 第三方版本与日期列
* 4e6a3dd 自动更新第三方软件
* ec1a16d winshun 0.67.1
* 75a3cd2 winshun 0.66.1
* 24f2258 progress.md 更新提交历史
* 0453717 同步 README 第三方版本与日期列
* e49e067 自动更新第三方软件
* 22f37ec winshun 0.65.1
* 8145099 winshun 0.64.1
* 5271866 progress.md 更新提交历史
* 40a9f63 kvninfer 固定 0.19.1（poly2 为 PolyStrata 专用线）
* d4e7356 progress.md 更新提交历史
* 245c211 同步 README 第三方版本与日期列
* 78e574f 自动更新第三方软件
* 6e9c82b progress.md 更新提交历史
* 08c3c69 同步 README 第三方版本与日期列
* 233a408 自动更新第三方软件
* 6301252 progress.md 更新提交历史
* 7df821e 同步 README 第三方版本与日期列
* f597baa 自动更新第三方软件
* 5d2aade progress.md 更新提交历史
* a5cf193 同步 README 第三方版本与日期列
* 40de48f 自动更新第三方软件
* c5ceb83 progress.md 更新提交历史
* 3095a34 同步 README 第三方版本与日期列
* 6434e42 自动更新第三方软件
* 7d0f799 progress.md 更新提交历史
* 97598fe 同步 README 第三方版本与日期列
* 88d85a2 自动更新第三方软件
* bd067dd progress.md 更新提交历史
* 57c125b 代理模式：已知代理的 remote 也切到当前所选代理
* 11b6c37 progress.md 更新提交历史
* e3cac2f 同步 README 第三方版本与日期列
* e16ce2e 自动更新第三方软件
* 0f9628f progress.md 更新提交历史
* f346126 代理模式下 main/extras/versions 优先 nju 镜像
* 3bca712 progress.md 更新提交历史
* 38fd8c4 代理模式主动把官方 github.com 的 bucket remote 切到所选代理
* 0b2afeb progress.md 更新提交历史
* 70a567c README 补充代理选择影响范围说明（保持只修复不可达）
* d4a2661 progress.md 更新提交历史
* 569e41d restore 支持真直连（不经 nju/gitee）；修复 symlink.bat 的 nul 重定向
* 52cc057 progress.md 更新提交历史
* bece422 新增收录 raptim 0.1.1（Raptim，第三方官方，单 exe）
* 9edb4ec progress.md 更新提交历史
* 93bbe83 同步 README 第三方版本与日期列
* 99a5398 自动更新第三方软件
* 0daeedd progress.md 更新提交历史
* 29da4a6 修复 tubatools 1.9.3 x64/arm64 hash 漂移（上游重传资产）
* 82f6268 progress.md 更新提交历史
* 551322f 同步 README 第三方版本与日期列
* 59d2d5d 自动更新第三方软件
* 1b6d229 winshun 0.63.1
* 2975ce4 progress.md 更新提交历史
* 454cfae switchhosts
* 1c04ccd progress.md 更新提交历史
* 0179510 switchhosts
* 9c343f0 progress.md 更新提交历史
* 2f64949 同步 README 第三方版本与日期列
* 3cfdb69 自动更新第三方软件
* 09475a9 progress.md 更新提交历史
* 4ebb933 同步 README 第三方版本与日期列
* 749956f 自动更新第三方软件
* d0ba5b4 progress.md 更新提交历史
* e82a070 cmm-plus 回退 1.8.1（1.9.0 便携版需 UAC，用户保持 UAC 关闭）
* 37cb2d9 progress.md 更新提交历史
* 664b7e9 修复 cmm-plus 1.9.0 资产改名；egolite 升级到 0.6.4.28
* b0f32b3 progress.md 更新提交历史
* 71fa15c 修复系统 PATH 类型；sdkm 移除自动 init 避免再次损坏
* 2bb0b77 progress.md 更新提交历史
* 035ffa2 同步 README 第三方版本与日期列
* efba0f7 自动更新第三方软件
* 8b50008 progress.md 更新提交历史
* 6b6b423 同步 README 第三方版本与日期列
* c41ef35 自动更新第三方软件
* f4cc5e4 progress.md 更新提交历史
* 062ab2f 回退 amcfymusic 改名为 amcfy-music，恢复原清单内容
* 10a4bab progress.md 更新提交历史
* 10cd873 amcfy-music 重命名为 amcfymusic（清单已是第三方官方方式）
* bfbbfe2 README: winshun 0.62.1 date
* 30e8e26 README: winshun 0.62.1
* 0362a90 winshun: 0.62.1
* fb98368 progress.md 更新提交历史
* 058e844 switchhosts
* 98b4e86 progress.md 更新提交历史
* 3e8cfde 新增收录 vibebar 0.1.5（VibeBar，第三方官方，NSIS 解包）
* 2172a3d progress.md 更新提交历史
* cc0c5ea 同步 README 第三方版本与日期列
* 09d38fc 自动更新第三方软件
* 527627c progress.md 更新提交历史
* 542d0b9 同步 README 第三方版本与日期列
* eb60d69 自动更新第三方软件
* 5c0d753 progress.md 更新提交历史
* b2fe384 myscoop 桶按 SSH 身份自动选择源（主人优先 SSH）
* 346c346 progress.md 更新提交历史
* f8ee052 switchhosts
* 575022f progress.md 更新提交历史
* 7eb422e 同步 README 第三方版本与日期列
* 8ff81f6 自动更新第三方软件
* 95f3e23 progress.md 更新提交历史
* 1c2ee9a 移除 添加gitbash右键菜单.reg，README 补充 Git 自带注册表脚本说明
* c02e551 progress.md 更新提交历史
* 760563c 同步 README 第三方版本与日期列
* 1bfbab5 自动更新第三方软件
* 4ae27de progress.md 更新提交历史
* de678c3 修复 Scoop 非 git 安装首次自更新覆盖补丁；加固 symlink.bat
* 92b91b5 progress.md 更新提交历史
* 503987e 新增收录 imeindicator 0.11.0（IME Indicator，第三方官方，单 exe）
* 1278827 progress.md 更新提交历史
* a723f7b progress.md 更新提交历史
* c77f754 同步 README 第三方版本与日期列
* f66e4cc 自动更新第三方软件
* 591eb5c progress.md 更新提交历史
* f46161c 新增收录 komistore 1.9.4（Komi Store，第三方官方，portable zip）
* 6b89925 README: winshun 0.60.1
* e078352 winshun: 0.60.1
* ccac7ff progress.md 更新提交历史
* eea5c6a 同步 README 第三方版本与日期列
* 5e586c1 自动更新第三方软件
* cbf88c4 progress.md 更新提交历史
* ee77d1a 同步 README 第三方版本与日期列
* e09d7ab 自动更新第三方软件
* b54228f progress.md 更新提交历史
* 2f9b57f 同步 README 第三方版本与日期列
* b158315 自动更新第三方软件
* a9ebc2e progress.md 更新提交历史
* de28b5a egolite 升级到 0.6.4.23（自托管包重打包）
* eaad6cf progress.md 更新提交历史
* 79e7b98 同步 README 第三方版本与日期列
* 056ef2e 自动更新第三方软件
* 8b3444f progress.md 更新提交历史
* 43a1d5c 同步 README 第三方版本与日期列
* d66d027 自动更新第三方软件
* b542ad5 progress.md 更新提交历史
* 79cd343 同步 README 第三方版本与日期列
* 82c50d2 自动更新第三方软件
* 5d834e6 progress.md 更新提交历史
* 0e87fd6 同步 README 第三方版本与日期列
* 5c75c0d 自动更新第三方软件
* 1a3a89b progress.md 更新提交历史
* 6a7290a 同步 README 第三方版本与日期列
* e053c79 自动更新第三方软件
* 73d5529 progress.md 更新提交历史
* 2b134f3 同步 README 第三方版本与日期列
* ec45bdd 自动更新第三方软件
* 45399bf winshun: 0.57.1
* 48907b4 progress.md 更新提交历史
* 18a84cd switchhosts
* 1234afa progress.md 更新提交历史
* 23ad53c README 快速安装子块补层级序号（1.1/1.2/1.3）
* ce6b104 progress.md 更新提交历史
* 85ecc83 新增外部触发脚本模板与 Fork 复用说明；README 标题加层级序号
* 75c1aec progress.md 更新提交历史
* a1a1d35 同步 README 第三方版本与日期列
* bd20bf0 自动更新第三方软件
* fbc9800 progress.md 更新提交历史
* 6d5e077 同步 README 第三方版本与日期列
* 6aaba26 自动更新第三方软件
* 01cf05c progress.md 更新提交历史
* 017c887 同步 README 第三方版本与日期列
* 3e452b8 自动更新第三方软件
* 7197cee progress.md 更新提交历史
* 15a93cc 同步 mykeymap 2.0-beta36 文档版本与进展记录
* 5827c03 mykeymap: 2.0-beta36
* d615009 progress.md 更新提交历史
* 74946a3 同步 README 第三方版本与日期列
* 4ffc0e8 自动更新第三方软件
* 3017760 winshun: 0.55.1
* 0fb495c progress.md 更新提交历史
* 154c66d 同步 README 第三方版本与日期列
* 4e1a9ec 自动更新第三方软件
* 36f29c1 progress.md 更新提交历史
* 56a466b 新增收录 ncduwin 2.0.2（第三方官方，portable zip）
* e171ade progress.md 更新提交历史
* 5ef4d24 switchhosts
* a9918a6 progress.md 更新提交历史
* 1c35459 同步 README 第三方版本与日期列
* bd2892d 自动更新第三方软件
* f3dc133 progress.md 更新提交历史
* acb74b0 同步 README 第三方版本与日期列
* c8f0e16 自动更新第三方软件
* 4d755e3 progress.md 更新提交历史
* abc29e2 同步 zhiyuime 1.7.79 文档版本与进展记录
* 9879226 zhiyuime 1.7.79
* 3159693 progress.md 更新提交历史
* b22ad5d 同步 README 第三方版本与日期列
* 351e5af 自动更新第三方软件
* 0d52f87 progress.md 更新提交历史
* b47e081 新增收录 yisheng 0.11.0（译声实时翻译，第三方官方，Inno 解包）
* b85bd6d zhiyuime 1.7.78
* b2ae58f progress.md 更新提交历史
* 102e115 新增收录 zclip 2.9.0（第三方官方，NSIS 解包）
* 2267282 progress.md 更新提交历史
* 1c48653 elyoffice 启动改进：VBS 启动器 + 应用图标（替代 cmd 包装）
* 5379b15 progress.md 更新提交历史
* 2880481 修复 elyoffice 无法启动（LOK 引擎需 ELY_LOK_DIR）
* 5428626 progress.md 更新提交历史
* a7bceb5 is_windows_asset 全量加固：补齐非 Windows 格式/平台标识排除
* d0165a8 progress.md 更新提交历史
* 37bee27 修复 .pkg 过滤 + 收录 elyoffice（NSIS 解包，七应用套件）
* 1c28f1b progress.md 更新提交历史
* 03bc594 同步 README 第三方版本与日期列
* 796fcb2 自动更新第三方软件
* 5c0192c progress.md 更新提交历史
* a0c59c7 同步 README 第三方版本与日期列
* efd52be 自动更新第三方软件
* 6a361e7 progress.md 更新提交历史
* 0e905e6 同步 README 第三方版本与日期列
* 5bbc77a 自动更新第三方软件
* b147c42 progress.md 更新提交历史
* 83a918b 同步 README 第三方版本与日期列
* 377bcdb 自动更新第三方软件
* 7200d2c progress.md 更新提交历史
* ada4aae minidock: 2.9.0（上游改 portable.zip，适配模板与重命名）
* 7dc7220 progress.md 更新提交历史
* 0bff488 同步 README 第三方版本与日期列
* cbe8c77 自动更新第三方软件
* 180b0c7 winshun: 0.53.1
* 6e60650 progress.md 更新提交历史
* 323741a hipc: 迁移为多版本自托管（固定 tag vHiPC）
* de3cfef progress.md 更新提交历史
* abc3768 mykeymap: 2.0-beta35（修复目标不存在导致键鼠卡死）
* e7a9c82 progress.md 更新提交历史
* 00dacbb 同步 README 第三方版本与日期列
* a098fe4 自动更新第三方软件
* f30140b progress.md 更新提交历史
* 8629198 同步 README 第三方版本与日期列
* c367742 自动更新第三方软件
* b2d09a7 progress.md 更新提交历史
* bd2c034 README 通用方式标注 Win7 需先安装 WMF 5.1
* a819a78 progress.md 更新提交历史
* b2d469d README 通用方式说明修正（命令内已含执行策略设置）
* 866e3a1 progress.md 更新提交历史
* b7ad631 README 增加通用方式一条命令安装（镜像/直连两条）
* 088aabf progress.md 更新提交历史
* 32574ae 同步 README 第三方版本与日期列
* 2426b9e 自动更新第三方软件
* a075d07 progress.md 更新提交历史
* 6791d98 同步 README 第三方版本与日期列
* 27fbeaf 自动更新第三方软件
* 1d2b51a progress.md 更新提交历史
* c04a65d 同步 README 第三方版本与日期列
* 7b0e958 自动更新第三方软件
* 9185f43 progress.md 更新提交历史
* 0bb7c4a 同步 README 第三方版本与日期列
* 5f58b3c 自动更新第三方软件
* 4852b61 winshun: 0.51.1
* 5632566 progress.md 更新提交历史
* d7939dc symlink.bat：精简开头注释（保留代码页记录/恢复逻辑）
* b2c03cd progress.md 更新提交历史
* 8062d17 修复 Win7 上 symlink.bat 代码页残留导致脚本中断
* bc9447d progress.md 更新提交历史
* 7e65095 README 同步脚本新能力
* 0df4b50 progress.md 更新提交历史
* 33c8ae5 bucket remote 自检与自动换源
* b9d2314 progress.md 更新提交历史
* f625d7f 修复跨账号场景 safe.directory 未写入
* 05969b4 progress.md 更新提交历史
* 6b6ff03 交互式代理选择 + 直连选项 + Git 安装后补 safe.directory
* 06bbe06 progress.md 更新提交历史
* 258a94e 修复跨账号使用时的 git dubious ownership
* 15e691d progress.md 更新提交历史
* 41080e0 同步 README 第三方版本与日期列
* f1b13db 自动更新第三方软件
* 539daed progress.md 更新提交历史
* 4a0cf57 bucket 恢复后自动应用镜像补丁 + 智能模式生成器改造
* f456481 progress.md 更新提交历史
* ad2eba6 restore 脚本重建成功后自动清理 buckets_backup
* c0bedde progress.md 更新提交历史
* 66cd17d 修复 restore 脚本全新安装失败（残留目录 + 安装器直连 GitHub）
* 87d5eb9 progress.md 更新提交历史
* f365e02 修复 restore 脚本未处理非 git bucket 导致 main 被 Scoop 删除
* 80a3d4b progress.md 更新提交历史
* 05b9ba2 restore 脚本 bucket 源支持加速代理 + 浅克隆
* c2dc71d progress.md 更新提交历史
* 37542f8 修复 restore 脚本因损坏 bucket 中断
* b8e6fb1 progress.md 更新提交历史
* bb61512 修复 restore 脚本在其他电脑误判 bucket 不存在
* 026dda7 progress.md 更新提交历史
* 2483e31 同步 README 第三方版本与日期列
* f5b5c14 自动更新第三方软件
* f8ae5d7 progress.md 更新提交历史
* 5252258 恢复脚本镜像预下载 7zip/git + symlink.bat 非管理员兼容
* a108852 progress.md 更新提交历史
* 674d9e7 恢复脚本镜像下载 + symlink.bat 路径兼容任意机器
* 656e640 progress.md 更新提交历史
* a69f0e5 同步 README 第三方版本与日期列
* 1258f62 自动更新第三方软件
* 81d855d winshun: 0.50.1
* 1992a59 progress.md 更新提交历史
* 223ae77 egolite：排除 Current 冗余主体重新打包（298MB→162MB），hash 同步
* b1aa7b3 pack-egolite：排除 Current/SetupMetrics 冗余副本（0.6.4.22 起安装器双份主体，包体积翻倍）
* 2e21612 progress.md 更新提交历史
* c0d9b97 egolite 升级到 0.6.4.22（CI 自动打包）
* e1cff8f progress.md 更新提交历史
* 02cdd7a 同步 README 第三方版本与日期列
* 52b8833 自动更新第三方软件
* ad69aba progress.md 更新提交历史
* 0e77744 同步 README 第三方版本与日期列
* 5c8e131 自动更新第三方软件
* b0cc905 progress.md 更新提交历史
* 2e25aed 同步 README 第三方版本与日期列
* 9d9e23f 自动更新第三方软件
* 0af8faf progress.md 更新提交历史
* 95ac3f9 同步 README 第三方版本与日期列
* 548c72e 自动更新第三方软件
* 847e43e progress.md 更新提交历史
* acadb4a 同步 README 第三方版本与日期列
* 962bf86 自动更新第三方软件
* 01bf8d6 progress.md 更新提交历史
* 0e8c860 fetch_json/fetch_text 重试扩展到全部 5xx（修复 525 等 Cloudflare 边缘错误）
* f99a66d progress.md 更新提交历史
* 00d2f7c 同步 README 第三方版本与日期列
* 0f7105f 自动更新第三方软件
* 294f2b3 winshun: 0.49.1
* cc00b9b progress.md 更新提交历史
* 9bbedf4 同步 README 第三方版本与日期列
* 56d179c 自动更新第三方软件
* c2a67ea winshun: 0.48.1
* 06ea769 progress.md 更新提交历史
* 7619159 修复 minidock/taskbarpopup 上游改名导致的更新失败
* 6d3146f progress.md 更新提交历史
* 5acbdfd 同步 README 第三方版本与日期列
* 117fe74 自动更新第三方软件
* 3a6a52c progress.md 更新提交历史
* 10b6852 同步 README 第三方版本与日期列
* e6ac489 自动更新第三方软件
* 4c5d20e progress.md 更新提交历史
* c63a200 同步 README 第三方版本与日期列
* b2d4f7a 自动更新第三方软件
* 3929f7a progress.md 更新提交历史
* bd699fc 同步 README 第三方版本与日期列
* 7a8c798 自动更新第三方软件
* 651871b progress.md 更新提交历史
* 75ec4d4 修复 finch 1.8.2 hash 校验失败（上游重传资产）
* 0cf4ade winshun: 0.47.1
* c2d53d5 progress.md 更新提交历史
* fda7f14 同步 README 第三方版本与日期列
* 10ecce0 自动更新第三方软件
* be4eea1 progress.md 更新提交历史
* 7cd3c57 fetch_text 增加网络层重试（修复 CI 抓国内站点握手超时）
* 68918f8 progress.md 更新提交历史
* f6f7d7a win7chrome：post_install 自动启动安装器
* 2d8aecf progress.md 更新提交历史
* a323fd0 新增收录 win7chrome（Chrome 109 for Win7，下载即用）
* 6331b4e progress.md 更新提交历史
* a3cf938 同步 README 第三方版本与日期列
* 9f3ea3a 自动更新第三方软件
* e9579d4 progress.md 更新提交历史
* 34cefe3 myscoop-update.py：--add 单 exe 版本名资产自动固定 bin
* 753a8e5 progress.md 更新提交历史
* 47a58f5 新增收录 arke 0.9.1（第三方官方）
* 88380c1 progress.md 更新提交历史
* b264ed0 winshun: 0.45.1
* cb08332 progress.md 更新提交历史
* 3801615 progress.md 更新提交历史
* a34d6ff 同步 README 第三方版本与日期列
* b705fa6 自动更新第三方软件
* fb95d7a progress.md 更新提交历史
* 0d14cab 同步 README 第三方版本与日期列
* fef632d 自动更新第三方软件
* 0970b81 progress.md 更新提交历史
* e87b96e README 快速安装章节补充执行策略前置说明
* 8274b46 progress.md 更新提交历史
* 3755f5c README 快速安装章节移到顶部（简介下方）
* 257b171 progress.md 更新提交历史
* e0d57f2 新增 restore-scoop-backup.ps1 一键恢复脚本；README 增加快速安装章节
* 1daad3e progress.md 更新提交历史
* 07b807d 同步 README 第三方版本与日期列
* 344aeb0 自动更新第三方软件
* cfc1067 恢复桶名匹配三层逻辑并做安装源多源兼容
* 42793e8 progress.md 更新提交历史
* 2b75c10 智能模式Scoop(3).ps1：更新 Scoop 安装源与桶名匹配逻辑
* 539cb29 progress.md 更新提交历史
* d74aa67 新增收录 win7wmf（Win7 WMF 5.1 KB3191566，自托管）
* d5fd580 progress.md 更新提交历史
* 069fc0f 同步 README 第三方版本与日期列
* e812523 自动更新第三方软件
* 2ad9f8b progress.md 更新提交历史
* 496016f 同步 README 第三方版本与日期列
* d6b7678 自动更新第三方软件
* 95cf139 progress.md 更新提交历史
* 8dc4082 同步 README 第三方版本与日期列
* eb7df0e 自动更新第三方软件
* 5123dbb progress.md 更新提交历史
* 8f9bcb8 progress.md 更新提交历史
* da67d25 同步 README 第三方版本与日期列
* 07eea56 自动更新第三方软件
* a03e606 progress.md 更新提交历史
* 4259c40 同步 README 第三方版本与日期列
* a51414e 自动更新第三方软件
* a021acc progress.md 更新提交历史
* eff7751 cfwarp 迁移为多版本固定 tag（sublime 模式）
* 8fb9a5e progress.md 更新提交历史
* dc76219 同步 README 第三方版本与日期列
* c672f7c 自动更新第三方软件
* 5edc2ae progress.md 更新提交历史
* e0e81f2 修复 omniget 1.0.0 改名后的 shim 失败
* 6b1d81d progress.md 更新提交历史
* b8c57f0 sublime-text 加 autoupdate.hash 指向 SHA256SUMS
* c9d675b progress.md 更新提交历史
* 897f374 同步 README 第三方版本与日期列
* ee01b14 自动更新第三方软件
* eb52a99 progress.md 更新提交历史
* f9b1837 同步 README 第三方版本与日期列
* 01874f6 自动更新第三方软件
* 4bb7452 progress.md 更新提交历史
* 4da4f86 铁律新增第 28 条：用户说「已验证」时禁止安装处理
* 6157b7e progress.md 更新提交历史
* b9b4642 新增收录 nectarlink 0.1.6-nightly.12（第三方官方）
* b22c5f0 progress.md 更新提交历史
* e4c1f63 hcsstudio 迁移为多版本固定 tag（sublime-text 模式）
* be96cfc progress.md 更新提交历史
* 28135e7 同步 README 第三方版本与日期列
* 8d0018d 自动更新第三方软件
* 655cd3e progress.md 更新提交历史
* e72fbcf 同步 README 第三方版本与日期列
* fa313f2 自动更新第三方软件
* be855e9 progress.md 更新提交历史
* c33c9eb progress.md 更新提交历史
* 50343ff 同步 README 第三方版本与日期列
* 8585208 自动更新第三方软件
* a3f4592 progress.md 更新提交历史
* 74218f9 同步 README 第三方版本与日期列
* e8aa1a3 自动更新第三方软件
* 1f454c9 progress.md 更新提交历史
* 67b1685 同步 README 第三方版本与日期列
* 373dd04 自动更新第三方软件
* 3bbc064 progress.md 更新提交历史
* b51a4bf 修复资产评分并收录 mdm 0.5.2
* 69fc798 progress.md 更新提交历史
* 94e40fe 同步 README 第三方版本与日期列
* f286a0c 自动更新第三方软件
* 92b2b63 progress.md 更新提交历史
* a608fef 新增收录 CrossDesk 1.7.6-20261112（第三方官方）
* 2069f49 progress.md 更新提交历史
* cbeed43 修正铁律两处冲突
* dd6f366 progress.md 更新提交历史
* 68fe621 铁律收敛到 SKILL.md 单处维护（27 条）
* 31713f0 progress.md 更新提交历史
* 74f55b6 清理废弃 release/tag 并记录为铁律
* 1fabab1 progress.md 更新提交历史
* 2c79539 清理文档过时项
* 22f2c69 progress.md 更新提交历史
* a88c987 修复 minidock 自动更新告警：上游资产名改为固定 MiniDock.exe
* 61c9c50 progress.md 更新提交历史
* 3ef7cb6 修复 README 乱码并整理文档结构
* 7cd07c7 progress.md 更新提交历史
* 05c0eb3 同步 README 第三方版本与日期列
* 4fb7a5a 自动更新第三方软件
* 4550b1a progress.md 更新提交历史
* 31c73f0 README 二轮精简：722 → 540 行
* cef3078 progress.md 更新提交历史
* 7830c4d README 去重精简：1256 → 722 行
* 947d314 progress.md 更新提交历史
* 77af884 新增收录 winc 0.1.857（第三方官方，仅 x64）
* 8e74861 progress.md 更新提交历史
* 5fb7b3e progress.md 更新提交历史
* 7693815 progress.md 更新提交历史
* 5633be5 同步 README 第三方版本与日期列
* 1dd95d6 自动更新第三方软件
* cee0a32 winshun: 0.44.2
* f6f1e13 progress.md 更新提交历史
* 76b87d5 同步 README 第三方版本与日期列
* e8ba8e3 自动更新第三方软件
* b23bb02 winshun: 0.44.1
* adc0ecf progress.md 更新提交历史
* fa64b1e 同步 README 第三方版本与日期列
* 50ef340 自动更新第三方软件
* acb0797 progress.md 更新提交历史
* 8ac9aae 文档同步：homepage 改指 GitHub 仓库；SKILL 修正 MyKeymap 包类型
* 27d73e0 progress.md 更新提交历史
* 8bf573d 同步 README 第三方版本与日期列
* 2a7f077 自动更新第三方软件
* 103a675 winshun: 0.43.1
* e5418ef progress.md 更新提交历史
* a23789f mykeymap
* eb977a4 progress.md 更新提交历史
* 34fd100 mykeymap 迁移为第三方官方（自建构建仓库 w3c0929/MyKeymap）
* 56263ca progress.md 更新提交历史
* 6c6431a 修复资产评分把签名文件当安装包；收录 quietmd 0.1.13
* 9c8b137 progress.md 更新提交历史
* 16829f4 同步 README 第三方版本与日期列
* 77e7304 自动更新第三方软件
* 1793fb8 progress.md 更新提交历史
* e7055ae 同步 README 第三方版本与日期列
* aee01c0 自动更新第三方软件
* 7212f31 progress.md 更新提交历史
* 0fe2567 同步 README 第三方版本与日期列
* 0aef780 自动更新第三方软件
* 877548d progress.md 更新提交历史
* 21a96dd 同步 README 第三方版本与日期列
* 305311b 自动更新第三方软件
* b7a0450 progress.md 更新提交历史
* 5a8a67d 同步 README 第三方版本与日期列
* 529a2dd 自动更新第三方软件
* 82b1062 progress.md 更新提交历史
* 1e4743c 同步 README 第三方版本与日期列
* 1548045 自动更新第三方软件
* 4b5ae43 winshun: 0.42.2
* 6c73e56 progress.md 更新提交历史
* 1da87af 新增收录 Atrium Desktop 2.7.0（第三方官方）
* aea763e winshun: 0.42.1
* f87b210 progress.md 更新提交历史
* 9741632 同步 README 第三方版本与日期列
* 2ddc1b9 自动更新第三方软件
* ddf144a progress.md 更新提交历史
* a32e3b1 同步 README 第三方版本与日期列
* 160d590 自动更新第三方软件
* 516a81b progress.md 更新提交历史
* 52657df 同步 README 第三方版本与日期列
* ca2e3ec 自动更新第三方软件
* 8533423 progress.md 更新提交历史
* 9068a86 新增收录 MoJian3D 0.1.6（第三方官方）
* ba7220b progress.md 更新提交历史
* 0aadeca 同步 README 第三方版本与日期列
* ae51b59 自动更新第三方软件
* 997c557 progress.md 更新提交历史
* be973f6 同步 README 第三方版本与日期列
* 875e8c9 自动更新第三方软件
* 1e278de winshun: update to 0.41.1
* 03e91d9 progress.md 更新提交历史
* 8263acd 同步 README 第三方版本与日期列
* 9f516c4 自动更新第三方软件
* 6d2394d progress.md 更新提交历史
* bb7022a README：补充 scoop-search 在自定义 Scoop 目录下的 SCOOP 环境变量设置
* e8bdf73 progress.md 更新提交历史
* 6be53ba 同步 README 第三方版本与日期列
* 4205127 自动更新第三方软件
* 591f8bd winshun: update to 0.40.1
* 1d5c82e progress.md 更新提交历史
* 7eeea8d 同步 README 第三方版本与日期列
* 92871e9 自动更新第三方软件
* 13179d2 winshun: update to 0.39.1
* af48cb3 progress.md 更新提交历史
* fe1a0d1 同步 README 第三方版本与日期列
* 1f6f97e 自动更新第三方软件
* 35d6f17 winshun: update to 0.38.1
* bffbc5a progress.md 更新提交历史
* dee9098 同步 README 第三方版本与日期列
* 26f4a73 自动更新第三方软件
* c5547e1 progress.md 更新提交历史
* d9b3e9c progress.md 更新提交历史
* 9aee27d 同步 README 第三方版本与日期列
* 6a757be 自动更新第三方软件
* 85a8f09 progress.md 更新提交历史
* f23a206 同步 README 第三方版本与日期列
* bd15c44 自动更新第三方软件
* 63cada8 winshun: update to 0.37.1
* 48b51f7 progress.md 更新提交历史
* 615cc86 同步 README 第三方版本与日期列
* 7f81d52 自动更新第三方软件
* 79c9165 progress.md 更新提交历史
* 1dfe49f progress.md 更新提交历史
* ab46bfa 同步 README 第三方版本与日期列
* 3828424 自动更新第三方软件
* 40d9dac progress.md 更新提交历史
* 5ba4a7c 同步 README 第三方版本与日期列
* 8d81c07 自动更新第三方软件
* 901f347 progress.md 更新提交历史
* 5c32954 修复 substitute_version 只认 $version
* bcbefab progress.md 更新提交历史
* 1d4f66c winsdk 修复：URL 模板变量错误导致 hash 失败
* 8d0bf75 winshun: update to 0.36.1
* 161b7f5 progress.md 更新提交历史
* 27f0db8 同步 README 第三方版本与日期列
* a29427f 自动更新第三方软件
* c1d2903 winshun: update to 0.35.1
* 15dae7d progress.md 更新提交历史
* 6989156 同步 README 第三方版本与日期列
* 1f13998 自动更新第三方软件
* e72c696 progress.md 更新提交历史
* deee845 同步 README 第三方版本与日期列
* 9172313 自动更新第三方软件
* c359b47 progress.md 更新提交历史
* 12577c8 同步 README 第三方版本与日期列
* 2d1b125 自动更新第三方软件
* ebd943b progress.md 更新提交历史
* 006ecbf 同步 README 第三方版本与日期列
* f36fc8f 自动更新第三方软件
* 5f35a8d progress.md 更新提交历史
* 0a1d83d 同步 README 第三方版本与日期列
* 0d16b1e 自动更新第三方软件
* 66394ce progress.md 更新提交历史
* 5003f1d egolite 升级到 0.6.3.17（CI 自动打包）
* 3f7e2a5 pack-egolite：gh 命令显式指定仓库（无 checkout 时无法推断）
* c1fc82b pack-egolite：修正打包根目录为 Application 并加隐私自查
* 9a4a049 pack-egolite：改进安装目录探测（注册表+全盘搜索）
* 41ee35f 新增 pack-egolite workflow：从官方 Web 安装器打包自托管包
* ce8525f progress.md 更新提交历史
* 8904d9f progress：记录 egolite 官方版本检测方案与调查结论
* 968a86f progress.md 更新提交历史
* a282a86 progress.md 更新提交历史
* 922860a egolite：checkver 改用 PE 字节搜索提取版本（Linux runner 不支持 FileVersionInfo）
* b346243 progress.md 更新提交历史
* 0d60731 同步 README 第三方版本与日期列
* 0e43816 自动更新第三方软件
* 27429b4 egolite：checkver 改为读官方安装器版本
* a950295 progress.md 更新提交历史
* 2a9fc93 收录 windinput 清风输入法；anclicker 改用官方 CDN 源
* c13055f progress.md 更新提交历史
* c60cf29 同步 README 第三方版本与日期列
* e75cf21 自动更新第三方软件
* c888d76 progress.md 更新提交历史
* a0e309a 同步 README 第三方版本与日期列
* 1d69987 自动更新第三方软件
* 4d0d185 winshun: update to 0.33.1
* 0f683f0 progress.md 更新提交历史
* 9b2117a progress.md 更新提交历史
* 951c5cc 同步 README 第三方版本与日期列
* 2314fce 自动更新第三方软件
* 8f702b3 progress.md 更新提交历史
* c8b81b2 同步 README 第三方版本与日期列
* 3d25840 自动更新第三方软件
* bd75c73 progress.md 更新提交历史
* a7d2ff6 同步 README 第三方版本与日期列
* 2162a61 自动更新第三方软件
* 4f3c6d5 winshun: update to 0.32.1
* 4d5e6e4 progress.md 更新提交历史
* 857a092 同步 README 第三方版本与日期列
* f7e14c6 自动更新第三方软件
* 1953e60 progress.md 更新提交历史
* c340b89 switchhosts
* 11eeeb2 progress.md 更新提交历史
* 7b83c56 同步 README 第三方版本与日期列
* f1f5c9b 自动更新第三方软件
* 736618d progress.md 更新提交历史
* 9d85482 livezoom
* a430dd3 progress.md 更新提交历史
* e61b307 livezoom
* 7853ab9 progress.md 更新提交历史
* 2564342 同步 README 第三方版本与日期列
* 85707b9 自动更新第三方软件
* 15b72dd progress.md 更新提交历史
* 0780158 同步 README 第三方版本与日期列
* cc49e90 自动更新第三方软件
* 6d4008b progress.md 更新提交历史
* 3cea5ba 同步 README 第三方版本与日期列
* ce10c20 自动更新第三方软件
* c35617e progress.md 更新提交历史
* e2589cb 同步 README 第三方版本与日期列
* d740892 自动更新第三方软件
* 9f3fa6e progress.md 更新提交历史
* 88fe754 同步 README 第三方版本与日期列
* 22bee3e 自动更新第三方软件
* 6d3e22e progress.md 更新提交历史
* 042ba9f 同步 README 第三方版本与日期列
* c2bf9b7 自动更新第三方软件
* f69e5d6 progress.md 更新提交历史
* edb2585 移除 CI 注释与文档中的服务器信息
* 1245d20 progress.md 更新提交历史
* 2d01121 同步 README 第三方版本与日期列
* 87ccbf0 自动更新第三方软件
* 403e4f8 progress.md 更新提交历史
* 3c022a9 GitHub cron 改为每天 1 次兜底
* bedfcd7 progress.md 更新提交历史
* 92d435d 同步 README 第三方版本与日期列
* 7153d68 自动更新第三方软件
* 004bd61 README: winshun 0.31.2
* e5310f7 winshun: 0.31.2
* 7d7ac89 README: winshun 0.30.1
* b081c8b winshun: 0.30.1
* 2794351 progress.md 更新提交历史
* 35cf461 progress.md 更新提交历史
* 542eaa5 修正 progress 计数：174/89 → 173/88
* a443c93 progress.md 更新提交历史
* e905cc2 同步 README 第三方版本与日期列
* 7970bd5 自动更新第三方软件
* 339c12d progress.md 更新提交历史
* c63e62f 巡检频率由每天 1 次改为每 4 小时
* 6f0992d progress.md 更新提交历史
* c625f41 卸载 q-dir 并从仓库清理
* a1e3b87 progress.md 更新提交历史
* df6447f q-dir：修复配置不生效（Public 副本符号链接至 persist ini）
* 702edc4 progress.md 更新提交历史
* 4d1c1fc q-dir：记录 Public 自部署与 Start=0 说明（配置失效排查）
* aac0e6f progress.md 更新提交历史
* 2135316 myscoop 覆盖 q-dir：修 extras 12.84 的 64bit 解压 bug
* a7c149f progress.md 更新提交历史
* 9e377fe 同步 README 第三方版本与日期列
* 34960d8 自动更新第三方软件
* b891dee zhiyuime 1.7.77
* 47c631e README: winshun 0.29.1
* 54d1761 winshun: 0.29.1
* f85494a README: winshun 0.28.1
* cd2a2f4 winshun: 0.28.1
* 86622a1 README: winshun 0.27.3
* 250e4f2 winshun: 0.27.3
* 6e5f28e README: winshun 0.27.2
* b68c6bf winshun: 0.27.2
* e08d87f progress.md 更新提交历史
* b786240 同步 README 第三方版本与日期列
* fc74491 自动更新第三方软件
* 2d34c70 README: winshun 0.27.1
* 5487470 winshun: 0.27.1
* 6e6174b progress.md 更新提交历史
* 1ade46c winshun 更新到 0.26.3
* fa8759a progress.md 更新提交历史
* 7c4a2a8 argus：根治升级后旧特权组件残留
* e35776e progress.md 更新提交历史
* 62a31f2 修 uuyc 4.47.0 hash 校验失败：hash 用实测值 + checkver 改 302 地址
* 8a7d591 progress.md 更新提交历史
* 9832047 同步 README 第三方版本与日期列
* 972706a 自动更新第三方软件
* 4ce90e6 progress.md 更新提交历史
* 3c18dfd 收录 Argus 0.4.0（现代 Windows 任务管理器，单 exe）
* 9026bde progress.md 更新提交历史
* eb1ef8b winshun 更新到 0.26.2
* 7d399e8 progress.md 更新提交历史
* 9f58013 winshun 更新到 0.26.1
* 609dc1c progress.md 更新提交历史
* f691e3f winshun 更新到 0.26.0（仓库迁到 w3c0929/WinShun）
* 0e7e597 progress.md 更新提交历史
* 0ea0d70 todocue 补充生命周期钩子（post_install/pre_uninstall/uninstaller/suggest）
* 051c26c progress.md 更新提交历史
* 3c039e2 dsh 切换到官方 nightly 渠道（0.2.2-rc.2）
* bef5584 progress.md 更新提交历史
* 2c03a5a 同步 README 第三方版本与日期列
* df48f97 自动更新第三方软件
* 9e2aad0 progress.md 更新提交历史
* a9eab0a 修 CI minidock 崩溃（arch NameError）+ minidock 更新到 2.6.3
* ce07622 progress.md 更新提交历史
* e9ef334 同步 README 第三方版本与日期列
* 5d70db3 自动更新第三方软件
* 116cd6c progress.md 更新提交历史
* 592aa0a filee 更新到 2.5.1（仓库迁到 w3c0929/Filee）
* b482014 progress.md 更新提交历史
* 8724094 snowshot：仓库迁移到 mg-chao/snow-shot，新增 arm64，修 autoupdate
* e18b41f progress.md 更新提交历史
* 99936b9 收录 Snow Shot 1.5.4（截图/标注/钉图/OCR，仅 x64）
* 786d7ab progress.md 更新提交历史
* 3811a75 同步 README 第三方版本与日期列
* 51badd4 自动更新第三方软件
* 9549ab4 progress.md 更新提交历史
* 9f87a39 README 同步 zhiyuime 版本 → 1.7.76
* 924bf52 zhiyuime 1.7.76
* 0f8bb28 progress.md 更新提交历史
* 1018d98 README 同步 zhiyuime 版本 1.7.73 → 1.7.75
* c9658e7 zhiyuime 1.7.75
* be8a29b zhiyuime 1.7.74
* d566f9c progress.md 更新提交历史
* 3ed4a42 企业微信通知纳入 [提示]（均带 json/app 名）
* 3fe083e progress.md 更新提交历史
* d15fe56 CI 提示补充清单名：所有 [提示] 带 json/app 名
* d0ecfd6 progress.md 更新提交历史
* dd41249 CI 告警补充清单名：资产匹配失败带 json 名
* 300a325 progress.md 更新提交历史
* 1f52705 同步 README 第三方版本与日期列
* 3f67130 自动更新第三方软件
* 1901760 progress.md 更新提交历史
* 3f7d8b0 altsnap 1.68 第六次更新 hash（同版本重传）
* 594d5b7 progress.md 更新提交历史
* f5cc0a7 altsnap 1.68 第五次更新 hash（同版本重传）
* a0df07e progress.md 更新提交历史
* a0e9ca5 altsnap 1.68 第四次更新 hash（同版本重传，合并 progress 记录）
* 27d016c progress.md 更新提交历史
* c0c2f3c altsnap 1.68 第三次更新 hash（同版本重传）
* 53a0070 progress.md 更新提交历史
* 652f1d5 altsnap 1.68 再次更新 hash（上游重传）
* 1d8c527 progress.md 更新提交历史
* 34ca2ac 同步 README 第三方版本与日期列
* 2f2d53c 自动更新第三方软件
* ef8ae52 progress.md 更新提交历史
* d98114d altsnap 1.68 更新 hash（上游重传同版本资产）
* 40ec872 progress.md 更新提交历史
* c83ce44 收录 AltSnap 1.68（按住 Alt 拖动窗口，仅 x64）
* 4397ec0 progress.md 更新提交历史
* 3fb1176 收录 ELYTerminal 0.2.3（GPUI 终端，多架构便携 zip）
* af96dfc progress.md 更新提交历史
* 6245f58 收录 WhoShitsonMyC 1.1.8（磁盘空间变化对比，单 exe）
* ea4ff7a progress.md 更新提交历史
* 15935dc 收录 VMware Workstation 26H1；修工具两处（--add 合并 latest、排除 .bundle）
* c4b5feb progress.md 更新提交历史
* d15916c 修 CI 中 foxmail checkver.script 被跳过（Ubuntu 只有 pwsh）
* a122655 progress.md 更新提交历史
* a166ddb 同步 README 第三方版本与日期列
* 588f988 自动更新第三方软件
* 6b5f7b1 progress.md 更新提交历史
* f29fa4a README 增加 Fork 后配置企业微信 Webhook 的说明
* 5fb59f2 progress.md 更新提交历史
* 2f17f56 CI 增加异常推送企业微信（参考 webhook-receiver）
* 3242dda progress.md 更新提交历史
* 34e3c33 bandizip6 改回“下载安装器 + 手动安装”模式（模式 6）
* 0137066 progress.md 更新提交历史
* d3f2f5d 同步 README 第三方版本与日期列
* dcdb20c 自动更新第三方软件
* a841f08 zhiyuime 1.7.73
* ca2c27b progress.md 更新提交历史
* 81fe916 同步 README 第三方版本与日期列
* 0ff0129 自动更新第三方软件
* 196c671 progress.md 更新提交历史
* 8905a0c 同步 README 第三方版本与日期列
* 6a3553d 自动更新第三方软件
* 50f299b progress.md 更新提交历史
* 98d6eaf 同步 README 第三方版本与日期列
* e9aa286 自动更新第三方软件
* 3bfac36 progress.md 更新提交历史
* 148b6bf 收录 LiveZoom 0.2.1（直播屏幕平滑放大，Windows x64）
* 5c97c9c progress.md 更新提交历史
* 10edfce 同步 README 第三方版本与日期列
* a124a28 自动更新第三方软件
* 9a01938 progress.md 更新提交历史
* 83277fd 收录 TodoCue 0.10.0（本地任务管理，x64/arm64 NSIS 解包）
* 158e669 progress.md 更新提交历史
* ae33053 收录 Win顺 (WinShun) 0.22.0（文件/文件夹/内容搜索，仅 x64）
* 7d78d85 progress.md 更新提交历史
* 49fd1e4 收录 OmniGet 0.15.0（开源下载管理器，仅 x64）
* 2447eb5 progress.md 更新提交历史
* 8ff9801 同步 README 第三方版本与日期列
* 643fbd9 自动更新第三方软件
* d11e4ca progress.md 更新提交历史
* 95641bb 同步 README 第三方版本与日期列
* dd9c47e 自动更新第三方软件
* a443bc8 progress.md 更新提交历史
* 934069c 修 CI 自动更新推送冲突：并发串行化 + 先拉取再生成提交历史
* f12dc62 progress.md 更新提交历史
* aef985e 新增 foxmail 覆盖 extras（修复镜像滞后导致的 hash 失败）
* 256612b progress.md 更新提交历史
* 50d0dc0 同步 README 第三方版本与日期列
* 22e5ca8 自动更新第三方软件
* aa7c8e5 progress.md 更新提交历史
* c2cc001 修复 minidock / dsh 远端更新报错
* 4b40cf1 progress.md 更新提交历史
* 9f945e3 同步 README 第三方版本与日期列
* 7c13003 自动更新第三方软件
* c93ebdf progress.md 更新提交历史
* 74e296e bandizip6 / zhiyuime 卸载改为条件重启 Explorer
* a533f13 progress.md 更新提交历史
* 186b457 bandizip6 卸载时重启资源管理器，释放 DLL 锁并当场删除目录
* 09e675a progress.md 更新提交历史
* 5546676 bandizip6 锁文件自动清理：参考 zhiyuime 移到 persist + pre_install 清理
* 2f09e19 progress.md 更新提交历史
* b10efac 修 bandizip6 卸载卡死与 regsvr32 异步问题
* e4574aa progress.md 更新提交历史
* f1d45bf bandizip6 增加基础文件关联（ProgID + OpenWith + 默认应用）
* d18b3d9 progress.md 更新提交历史
* 29ddc8c 修 bandizip6：提权 Explorer 只认 HKLM，补 HKLM 同步 + 中文语言
* ffe7518 progress.md 更新提交历史
* fd27f19 修 bandizip6 右键菜单：确认注册在 HKCU 每用户，修正卸载反注册
* 64644a4 progress.md 更新提交历史
* 4c790fd bandizip6 改为自托管便携 7z + 自动注册右键菜单
* e113e87 progress.md 更新提交历史
* f7babf2 收录 NOIR 0.2.6（Android 应用隐私审计，portable zip）
* 20775e9 progress.md 更新提交历史
* ea9fe21 收录 LibreDWG 0.14.8829（GNU DWG 读写库 + CLI），仅补充 bin
* 01e4df5 progress.md 更新提交历史
* 8e28514 收录 Oink 0.3.2（跨 Mac/PC 共享键鼠、剪贴板、拖放、音频）
* 0b017f1 progress.md 更新提交历史
* a4f3991 修 winsdk 2.6.5 hash 校验失败：顶层 url 改为具体地址
* 001b2eb progress.md 更新提交历史
* 90a7e23 同步 README 第三方版本与日期列
* 823e489 自动更新第三方软件
* c0016f6 progress.md 更新提交历史
* d16257d rustfrp 照搬 frp 的配置方式：persist frpc.toml/frps.toml - 包内示例配置直接持久化到 D:\scoop\persist\rustfrp，不再生成/共用 client.toml - bin 改为 rustfrpc/rustfrps，避免覆盖 frp 的 frpc/frps；移除无用快捷方式 - 实测重装 Persisting 两个配置，rustfrpc verify -c frpc.toml 通过
* 4957a3b progress.md 更新提交历史
* da38ca9 rustfrp 改为安装时自动生成独立 client.toml 并 persist - 增加 persist: client.toml + pre_install 执行 frpc --gen-config - 首次安装生成独立模板到 D:\scoop\persist\rustfrp\client.toml，升级保留用户配置 - 不再复制/共用 frp 的配置；实测卸载重装生成成功，rustfrpc verify 通过
* 8d37c07 progress.md 更新提交历史
* dd9b7ac rustfrpc 配置：复制 frp 配置到 persist 并校验 - 复制 D:\scoop\persist\frp\frpc.toml -> D:\scoop\persist\rustfrp\client.toml - rustfrpc verify 通过（127.0.0.1:7000，test-tcp 本地 22 -> 远端 6000） - 清单 notes 记录配置路径与 frp/rustfrp 勿同时连同一 frps 的提醒；README/progress 同步
* 6e405d4 progress.md 更新提交历史
* b77a7da 收录 Rust-Frp 0.7.4（Rust 版 FRP 客户端/服务端） - 官方 zip（frpc.exe / frps.exe + 示例 toml）；bin=frpc.exe + 快捷方式 - hash 与下载文件一致（1ee260…） - README 第三方表置顶并全表重编号（1..74），计数 158→159/73→74；progress 同步
* 0f24818 progress.md 更新提交历史
* b188111 同步 README 第三方版本与日期列
* 9f95e5a 自动更新第三方软件
* 6f1efa2 progress.md 更新提交历史
* 2eb20a6 magpiee shim 改名 magpiee.exe，避免与 magpie 冲突 - magpiee 的 bin 从 Magpie.exe 改为 [["Magpie.exe","magpiee"]]，Scoop 生成 magpiee.exe - 与 yetone/magpie 的 magpie.exe 分开；重装验证两个 shim 各自指向正确 - README/progress 同步
* a97445a progress.md 更新提交历史
* c832f09 Magpie 更新至 0.1.2766（rebase 修复后同步最新）
* 3470929 Magpie 更新至 0.1.2765
* 3561218 progress.md 更新提交历史
* 516e202 同步 README 第三方版本与日期列
* 5f8a302 自动更新第三方软件
* 72bab0b progress.md 更新提交历史
* 33213a7 同步 README 第三方版本与日期列
* 05b5217 自动更新第三方软件
* fa08232 progress.md 更新提交历史
* 918b8af 收录 Magpie（yetone/magpie）0.1.2738：AI 模型路由/切换工具 - 多架构官方 release（amd64/arm64），补上 arm64 hash - pre_install 统一改名为 magpie.exe，bin/快捷方式指向它（避免 arm64 文件名不一致） - 与已有的 magpiee（SAOG0721/Magpie 游戏缩放实验 fork）是两个不同项目 - README 第三方表置顶并全表重编号（1..73），计数 157→158/72→73；progress 同步；下载 hash 验证通过
* 2de9434 progress.md 更新提交历史
* 3506ec8 magpie 清单改名 magpiee（避免与官方 Magpie 冲突） - bucket/magpie.json -> magpiee.json；description/快捷键改为 Magpiee，主程序仍为 Magpie.exe - README 安装命令改为 scoop install magpiee；progress 同步；计数不变 157/72/85
* a18f5ab progress.md 更新提交历史
* 51c6eef winsdk 升至 2.6.4，支持 @version 切换；移除重复 windowsappruntime - winsdk 2.6.4（hash 9bf9c28b…），checkver 改为 GitHub API tag + regex - autoupdate 使用 $majorVersion.$minorVersion/$version 生成 aka.ms 路径，支持 scoop install winsdk@2.4.0 / @2.6.4 - myscoop-update.py 新增 $majorVersion/$minorVersion/$patchVersion/$underscoreVersion/$cleanVersion 替换 - 删除重复的 windowsappruntime.json 与自托管 release v2.4.0；README 计数 157/72/85 - 实测 winsdk 更新到 2.6.4，post_install 静默安装正常；reset 可切换版本
* 226d4f9 progress.md 更新提交历史
* de07ef2 同步 README 第三方版本与日期列
* 57f008e 自动更新第三方软件
* d78a4d3 zhiyuime 1.7.72
* 0f2861d progress.md 更新提交历史
* bdd1ae3 winsdk 优化：安装后自动静默安装 Windows App Runtime - 原清单只下载 windowsappruntimeinstall-x64.exe，无 post_install，需手动双击 - 增加 post_install 执行 --quiet 静默安装（实测非管理员 exit 0） - 补全 description/homepage/license/notes；README/progress 同步 - 实测 scoop uninstall + install，post_install 正常完成
* d1f8dd1 mypsh推送
* d35b0e9 progress.md 更新提交历史
* 2917353 同步 README 第三方版本与日期列
* 436ae9b 自动更新第三方软件
* a8d7768 mypsh推送
* dd96ee9 progress.md 更新提交历史
* ad04e81 同步 README 第三方版本与日期列
* 6c7e923 自动更新第三方软件
* f5e6c8e progress.md 更新提交历史
* 43479d6 修复更新脚本资产匹配/片段保留 + 三个清单更新 - 新增 url_filename_clean/_with_fragment：剥离 #/rename 片段再匹配，回写真实 URL 时保留 #/dl.7z 等片段（修 wechat 被误判无资产、autoupdate 丢失） - inno-setup checkver 改为 url+regex（原 API 全 URL+jsonpath 被脚本报“无法解析 repo 地址”） - minidock 1.6.0：资产改名 MiniDock_v1.6.0.exe，新增 pre_install 改名稳定 MiniDock.exe - kvninfer 0.19.1：切换到 KVMem/NInfer 统一包 nvidia-40-unified，bin 仍 workers/ninfer/ninfer-kvmem-server.exe - wechat 4.2.0.12：保留 #/dl.7z 与 autoupdate；README/progress 同步
* 561a582 progress.md 更新提交历史
* 2f5eee9 同步 README 第三方版本与日期列
* 6819031 自动更新第三方软件
* 642fa72 progress.md 更新提交历史
* 8e36672 收录 XL Translator 10.4.0（大模型文档翻译） - 官方 Windows x64 NSIS 安装器，pre_install 7z 解包拍平；bin=translator.exe + 快捷方式 - README 第三方表置顶并全表重编号（1..72），计数 157→158/71→72；progress 同步 - hash 39a2b5… 与上游 digest 一致；scoop download hash 校验通过
* 67956b8 progress.md 更新提交历史
* de5da80 收录 DashBeam 0.7.2（近距离与跨网络文件分享） - 官方多架构 portable zip：x64 用 extract_dir=DashBeam，arm64 由 pre_install 拍平；bin=DashBeam.exe + 快捷方式 - README 第三方表置顶并全表重编号（1..71），计数 156→157/70→71；progress 同步
* 367b44a progress.md 更新提交历史
* eb9b9de 同步 README 第三方版本与日期列
* 6356892 自动更新第三方软件
* 8cf2839 progress.md 更新提交历史
* 9f4d60a 收录 EditHere 0.12.3（仅 x64）并修正多架构映射 - 官方仅提供 Windows x64 zip；原清单把 32bit/arm64 映射到 EditHere-web-agent.zip（纯文档包，无 exe），已改为仅 64bit - bin=EditHere.exe + 快捷方式；hash d15e4b0c… 实测通过 - README 第三方表置顶重编号（1..70），计数 155→156/69→70；progress 同步
* 9392063 progress.md 更新提交历史
* ea03b18 wechat 改为第三方官方：复制 extras 4.2.0.9 清单并修复脚本 - 删除旧自托管 release v4.1.11-wechat（含资产与标签） - 修复 installer 的 InstallPath 写法（New-Item→New-ItemProperty）与 uninstaller 缺少 -ErrorAction SilentlyContinue - README 从本地表迁移到第三方表（本地 87→86，第三方 68→69，总数 155 不变）；progress 同步
* 83c46ac progress.md 更新提交历史
* 6e0269f 同步 README 第三方版本与日期列
* f013274 自动更新第三方软件
* 58ce6b1 progress.md 更新提交历史
* d82ca44 收录 BrimDeck 1.2.2（Windows 11 灵动岛） - 官方多架构 release：x64 便携 zip（extract_dir=BrimDeck），32bit/arm64 为 Setup.exe；bin=BrimDeck.exe + 快捷方式 - README 第三方表置顶并全表重编号（1..68），计数 154→155/67→68；progress 同步
* 7d2b0dc progress.md 更新提交历史
* 0828bd2 覆盖 extras 的 inno-setup 7.1.1：改 installer 静默安装 - innounp 2.71.2 / innoextract 1.9 均不支持 Inno Setup 7.x 解包（报 setup files corrupted） - myscoop 新增同名清单覆盖 extras：installer.args /VERYSILENT ... /DIR=$dir；post_uninstall 调 unins000.exe - README 第三方表置顶重编号（1..67），计数 153→154/66→67；progress 同步 - 实测安装成功：ISCC/ISSigTool shim + ISIDE 快捷方式正常
* 2cb7ad3 progress.md 更新提交历史
* ed00af2 2345pic 增加 post_install：安装时注册图片格式关联 - 自动执行 2345PicLoader.exe -installReg（仅 HKCU，无需管理员；实测退出 0、无推广子进程） - 注册 95 种图片格式 ProgID，并把 .jpg 默认关联到 2345PicViewer.exe - 其它格式受 Windows 10/11 限制需手动在“默认应用 → 按文件类型”选择；notes 说明配置在 %APPDATA%\2345Pic - README 类型/更新列、progress 同步
* c8f59fa progress.md 更新提交历史
* 5337412 同步 README 第三方版本与日期列
* b137f48 自动更新第三方软件
* a38d2de 收录 MiHome-Windows 0.4.0（米家设备 Windows 桌面控制端） - 官方 portable zip release：extract_dir=MiHome-Windows，bin=MiHome-Windows.exe + 快捷方式 - README 第三方表置顶并全表重编号（1..66），计数 152→153/65→66；progress 同步 - hash 与上游 digest 一致（7c2c38…）
* 03d1586 inphic 增加 persist: Data（配置持久化）
* 00175e9 收录 INPHIC HUB 1.0.1.24（英菲克外设设置工具） - Inno Setup 安装器解包组装便携 7z：INPHIC.exe + DLL + Data + pic，安装器仅复制文件/建快捷方式，无服务或驱动安装 - 自托管 release v1.0.1.24-inphic，资产 inphic-1.0.1.24-portable.7z（sha256 afce9f34…） - bucket/inphic.json：bin=INPHIC.exe + 快捷方式；README 本地表置顶重编号（1..87），计数 151→152/86→87；progress 同步 - 实测：便携启动正常；scoop download inphic hash 校验通过
* 32b9ff1 MiniDock 更新至 1.4.0：作者撤下 v2.0.0 prerelease - 上游新发布稳定版 v1.4.0（tag v1.4.0），v2.0.0 prerelease 已删除 - 清单同步 version/url/hash（9971db46…），checkver 的 releases regex 自然取 1.4.0 - README 版本列、progress 同步；实测 scoop download minidock hash 通过
* 07c21bc 收录 MiniDock 2.0.0（极简 Windows dock 栏） - 官方单 exe release：MiniDock.exe，bin + 快捷方式，checkver/autoupdate - v2.0.0 为 prerelease：checkver.github 会落到稳定 tag MiniDock（release 名 v1.3.0），dry-run 实测会把 version 改成 "MiniDock"；改为 checkver.url 指向 releases 列表 + regex 取最新 vX.Y.Z（含 prerelease），autoupdate 仍用 v$version - README 第三方表置顶并全表重编号（1..65），计数 150→151/64→65；progress 同步 - 实测 scoop download minidock：hash 校验通过
* c058395 progress.md 更新提交历史
* aebb242 同步 README 第三方版本与日期列
* f1ed48b 自动更新第三方软件
* 43f3f2f 镜像选择修正：逐资产验证 + 缓存全量 EWMA 排序 + 直链兜底 - 热路径盲信旧 EWMA（cdn 58 MB/s 来自别的资产）→ cloudflared 在该镜像 0 MB/s 却直接选中；冷路径三候选全 <1MB/s 仍选最不差的 hk（SSL 失败），且候选未包含真正快的 acmsz - 所有存活缓存镜像按 EWMA 降序，其后为其余镜像；原始直链始终作为最后一个兜底 - 下载前对实际资产做 1.2s/4MB 同栈验证（固定 1MB/s 底线）；失败立即降权（EWMA→≤2、fails+1，3 次冷却 30 分钟），成功则 fails 清零 - 实测 cloudflared：第 1 次 10.6s（cdn 验证失败→acmsz），第 2 次 6.5s（直接 acmsz），hash 均正确 - 同步 README/SKILL/progress
* 662a5ab progress.md 措辞调整：代理环境泛化
* 9bf975d progress.md 更新提交历史
* 148faa7 同步 README 第三方版本与日期列
* 3a78ee5 自动更新第三方软件
* 6109fcb download.ps1 镜像测速重构：同栈 WebRequest + 3 次中位数 + EWMA 排名 - 原实现用 curl 测速：PowerShell 下是 WinGet 的 h2 构建、Git Bash 下是 Git 的无 h2 构建，导致“测 h2、下 h1.1”；且 curl 与 .NET 下载栈速度可差数倍（实测 SUSTech 31 vs 2 MB/s） - 改用下载器同栈 [Net.WebRequest]：Range GET 8MB、3 次采样取中位数；PS5.1 同步 Read+ReadWriteTimeout，pwsh7 ReadAsync+CancellationTokenSource - 排名缓存升级 mirror-rank.json v2（EWMA/fails/cooldown，键=镜像基址，自动迁移 mirror-cache.json）；10 分钟热路径 0 探测，冷启动 3 候选 - 下载按排名尝试、报错才换源；新增 10s 无数据停顿保护（MYSCOOP_STALL_TIMEOUT_MS 可覆盖） - aria2 共用排名但不做下载期换源；myscoop-update.py 暂不统一（urllib 自洽，可选后续只读共享） - 实测：真实 scoop download（aria2 关/开）、非 GitHub 直链、PS5.1/pwsh7、OpenClash 开/关均通过；同步 README/SKILL/progress
* 4cb6d86 静态直链 hash 相同但版本已变时提升版本：新增 checkver.hash_unchanged_bump（uuyc 4.44.0） - uuyc 的 dl/1 是静态 latest 直链，上游版本 4.43.1→4.44.0 但安装包字节未变（sha256 4f1b86d7…） - 原「幽灵更新」护栏在 hash 相同时不提升版本 → 每次检查重复下载 88MB 且永不收敛 - 新增清单级开关 hash_unchanged_bump：开启后 hash 相同也提升版本（url/hash 不变）；未开启清单（dsh）保持原护栏 - uuyc 已升至 4.44.0，复跑确认为 0 更新、无下载；顺带提交本轮自动更新（anclicker/bongocat/cherry/netcatty/prllama/rustmusic）与 README 同步
* e8afad3 progress.md 更新提交历史
* 998328b 同步 README 第三方版本与日期列
* 4c73808 自动更新第三方软件
* 3f0e824 修复 amcfy-music 无法匹配：上游 1.2.15 起同时改资产前缀与后缀 - 旧模板 Amcfy.Music_$version-windows.zip 对 Amcfy.Music-Windows-amd64_$version+$build.zip 失效（前缀/后缀护栏均不达标） - url 更新到 1.2.15，autoupdate 改为新命名并保留 +build；数字归一化命中后续版本，构建号漂移由模板自动刷新（方案A） - 模拟 1.2.14+10038 验证可正确升到 1.2.15 并刷新模板为 +10044 - 顺带提交待更新的 filee 2.1.0、rayburst 4.1.1 与 README 同步
* 60a139e progress.md 更新提交历史
* 64c24ad 同步 README 第三方版本与日期列
* 3b8f0b7 自动更新第三方软件
* 3d10386 mypsh推送
* de79653 修正 netcatty 处理方式：解包 electron-builder 内层 app-64.7z，配置持久化到 persist - 原清单直接运行 133MB 的 NSIS 便携包装 exe：每次启动向 temp 解压，且 bin 含版本号导致升级后 shim 失效 - pre_install 双层解包（NSIS -> app-64.7z）拍平，删除包装 exe，bin/快捷方式统一为 Netcatty.exe - 上游 portableData.cjs 检测 exe 同目录 data 即重定向 userData/sessionData：创建 data + persist 到 D:\scoop\persist\netcatty\data - 沙箱实测解包产物与便携数据重定向；README/progress 同步
* 2679732 progress.md 更新提交历史
* da36072 同步 README 第三方版本与日期列
* 7192f37 自动更新第三方软件
* 6204fc1 progress.md 更新提交历史
* 4079fcd 同步 README 第三方版本与日期列
* b6287b3 自动更新第三方软件
* d0fa139 修正 README 第三方官方表：sdkm 按规则置顶并全表重新编号（1..64）
* 77d0e66 progress.md 更新提交历史（含 sdkm 收录 55cd949）
* 55cd949 收录 sdkm 0.5.2：SDK 版本管理器，安装后自动执行 sdkm init - 官方 zip 内 .sdkm\sdkm.exe，extract_dir 拍平 + bin/shortcuts - post_install 以管理员权限（Start-Process -Verb RunAs）自动运行 sdkm init --force（跳过非专用目录交互确认）；失败仅告警不阻断安装 - persist store 持久化已装 SDK，升级不丢 - 删除残缺草稿 sdkmate.json；README 第三方表 63→64、总数 149→150，progress 同步 - 顺带补齐 miaomi 的 README 类型行与 progress 记录（模式 5a），修复 progress 中两处反斜杠转义损坏
* 0c89af9 miaomi 改为自动安装（NSIS 解包便携）：原清单仅下载 exe + 启动安装器需手动；实测为 NSIS 打包的 Clash Verge 套壳（clash-verge.exe + verge-mihomo.exe + resources），改用 pre_install 7z 解包拍平 + bin=clash-verge.exe + shortcuts，移除 post_install；scoop install 实测成功（shim clash-verge、bucket myscoop）；README 类型列与 progress 同步（附参考清单 cc-haha/sunpack/uuyc/zhiyuime）
* c235677 撤掉 symlink.bat 的 skip-worktree 段：实测真根因是 git shim 被指向 bash（已修）；撤掉后 scoop update 不再报 Is a directory，仅 Scoop 自更新被跳过（WARN Uncommitted changes detected），buckets 正常、整体成功
* 3a985d8 记录 scoop update 报 Is a directory 的真根因：10-20 执行过 scoop shim add git bash（语法 add <shim名> <目标>）→ 覆盖 git.shim 指向 bash → git -C 被 bash 当命令执行 → rev-parse 空 → Update failed；已改回 cmd\git.exe；教训与正确写法记入 progress
* f198a90 symlink.bat：补充 skip-worktree 注释说明（忽略补丁软链接的类型变更，避免 scoop update 报 Is a directory / CommitHash 空）
* b915885 修 scoop update 自更新失败 + symlink.bat 改进：软链接补丁使 git 记录类型变更（T）→ 自更新报 Is a directory / CommitHash 空；已撤链接恢复原版更新成功并重挂；symlink.bat 挂完链接后执行 git update-index --skip-worktree，忽略两个补丁文件的类型变更，scoop update 不再被卡（实测成功、git status 空、标记 S）；progress 记录根因与注意点
* be14254 progress.md 更新提交历史
* ee4e62f 同步 README 第三方版本与日期列
* 3122e2b 自动更新第三方软件
* 91a5fd5 镜像缓存 + 环形遍历：记录上次达标镜像到 %LOCALAPPDATA%\myscoop\mirror-cache.json（自动生成、TTL 1h 可配、Python/PS 共用），下次优先测它；不达标则从它的下一个绕到末尾再回到它的前一个（每项只测一次），全部不达标才直链；避免每个应用从头遍历；实测缓存生成/沿用/环形顺序均正确
* d671ecc progress.md 更新提交历史
* 317ef86 同步 README 第三方版本与日期列
* 2616c10 自动更新第三方软件
* 3d66306 mypsh推送
* 126c7c0 progress 补充：镜像测速窗口 3 秒 → 6 秒（代码已在 0897bb9 提交，此处补文档记录）
* 0897bb9 镜像测速窗口 3 秒 → 6 秒：myscoop-update.py 的 MIRROR_PROBE_WINDOW 与 download.ps1 的 $window 默认值改为 6；PS 侧测速范围 -r 由 4MB 提到 8MB（≥1MB/s×6s，防高速镜像提前下完测速块）；阈值 1MB/s 不变；SKILL/progress 同步
* 9fae61a progress.md 更新提交历史
* 2a89682 同步 README 第三方版本与日期列
* d5e8120 自动更新第三方软件
* 71086da zhiyuime 1.7.71
* 5648f7d progress.md 更新提交历史
* 71753cf 同步 README 第三方版本与日期列
* e7c56ff 自动更新第三方软件
* 29858d0 progress.md 更新提交历史
* 8de32d2 同步 README 第三方版本与日期列
* f86bf2b 自动更新第三方软件
* e7dde3e 记录 SwitchHosts 无法检测更新的根因与修复：本地 JSON 文件安装（无 bucket 关联、auto-generated）→ scoop update 只对比安装时清单、不回退 bucket；已卸载并从 myscoop bucket 重装 5.1.1（bucket: myscoop）
* b0c0f45 修正文档（上次脚本转义失败未写入）：README uuyc 类型列改为「NSIS 安装器安装（服务/驱动注册）」；progress 补充 portable 不可行的完整诊断与 installer 模式，并记录卸载实测结果（服务/程序目录/驱动设备/用户数据均无残留）
* 6d3f590 uuyc 改 installer 模式（便携版不可行）：7z 解包版缺 GameViewerService 服务、config/bin/plugins 与虚拟驱动 → 主程序 exit -1；改为 installer /S 真安装（服务/驱动/配置齐全，安装器固定装到 Program Files）+ post_uninstall 停服务并调官方 Uninstall.exe；实测 scoop 安装后服务 Running、程序窗口正常；README 类型列与 progress 同步
* f1562be 清理：删除 uuyc 旧自托管 release v4.30.1（远程桌面 UU远程 4.30.1，资产 uuyc-4.30.1.exe）及标签（本地+远端）；uuyc 已改走第三方官方源，不再需要该发布
* bf114ae 支持 checkver.script（工具新增 _update_by_script）+ uuyc 改用稳定源：工具可运行 PowerShell 取版本（stdout 即版本，可配 regex），版本变化按 autoupdate 下载重算 hash；uuyc 清单改为 checkver 读 dl-infos 的 Windows(key=1) 稳定版号 + 固定 CDN 直链 + autoupdate 走下载接口（规避灰度分流：302 曾随机返回 4.43.0/4.43.1）；dry-run 实测正确
* 42ddaa2 uuyc 改为可自动更新：url 指向官方下载 API（302 到最新稳定版）+ checkver.script 从 302 Location 解析版本；版本对齐 API 稳定版 4.43.0（页面 4.43.1 为灰度）；实测 Scoop 端 checkver 正常（不降级）；CI 工具暂不支持 checkver.script（--all 跳过，不影响用户端）；README/progress 同步
* e5e4f75 收录 uuyc 4.43.1（网易UU远程）：官方直链 NSIS 包 7z 解包并拍平 $_37_ 载荷，bin=GameViewer.exe（排除 aria2c 等组件）；旧版 4.30.1 从「本地维护」表移除，uuyc 提升为「第三方官方」（第三方 62→63、本地 87→86、总数 149 不变）；README/progress 同步；实测 scoop update 升级成功（shim gameviewer + 快捷方式）
* bc9bccf progress.md 更新提交历史
* 8e60fa0 同步 README 第三方版本与日期列
* 93c533a 自动更新第三方软件
* 95301ce 合并同步脚本为一键流程 + egolite 安装自动启动：sync-chrome-to-ego.bat 顺序执行 ①数据同步（备份+书签护栏）②扩展同步（复制+junction）③启动并加载全部扩展（Chrome 运行中自动跳过数据同步只做扩展）；删除旧 sync-chrome-extensions.*；egolite.json 增加 post_install 自动启动（实测重装后自动拉起）；bat 注释/输出改纯英文（修复 cmd 解析 UTF-8 中文注释报错）；README/progress 同步
* a461c73 bat 完全自动化并修复 cmd 解析报错：注释/输出改为纯英文（中文注释在 UTF-8 bat 中被 cmd 按 ANSI 解析，导致 'n' is not recognized / 乱码行被当命令）；扩展目录缺失或为空时自动调用 ps1 同步（复制+junction）后再启动；实测删除扩展目录后双击 bat → 自动重建 22 个并启动（location=8: 22）
* d5cfc45 扩展加载改为 bat 一键启动（修正先前误判）：sync-chrome-extensions.bat = 关闭旧 ego + 拼接全部扩展路径 --load-extension 启动（location=8 每次启动都加载）；ps1 只负责同步文件（复制/junction）并在完成后调用 bat；修正 README/progress 中「location=8 持久化」的错误结论（实际正常启动不加载）；开始菜单快捷方式也已写入参数
* d8d3ad3 新增 sync-chrome-extensions（Chrome 扩展 → ego 一键同步）：解析 Secure Preferences 取用户扩展 → 复制到持久目录（先清空防残留）→ mklink /J 建 ASCII 短路径 → 分批 --load-extension 加载（location=8 持久化）→ 校验并启动；实测 22 个扩展全部加载成功（3 批）；README 增章节、编码按约定（ps1 BOM+CRLF / bat 无 BOM+CRLF）
* 9a3a87a 实测打通 Chrome 扩展迁移到 ego：复制配置被 HMAC 丢弃；--load-extension 长路径批量只成 1 个；改用持久目录 + junction 纯 ASCII 短路径（ext01..22）+ 分批 --disable-extensions-except/--load-extension → 22 个扩展以 location=8 持久化，正常启动全部保留；IDM 外部扩展自动恢复；progress 记录完整方法
* 292a34b 实测：Chrome 扩展不能靠复制迁移 —— 复制 Extensions + 替换 Secure Preferences 后 ego 启动即把扩展 31→3 重置（HMAC 完整性校验不认跨浏览器配置，密钥绑定浏览器/机器）；已从 User Data.bak-ext-* 镜像回滚；结论记录：只能商店重装（附 22 个扩展链接）或开发者模式加载；可迁移的仅数据文件
* 43b0122 sync 脚本加书签护栏：Chrome 本地书签数为 0 时跳过 Bookmarks 并提示（账号书签场景下不再用空文件覆盖 ego 已导入的书签）；事故回放：用户导入 1054 个书签后被空文件覆盖 → 已从自动备份 User Data.bak-20261020144733 恢复；实测空/有书签两场景行为正确；README/progress 记录
* 0afc778 补充说明：Chrome 账号书签（登录同步）只存在 Sync Data、不写入本地 Bookmarks 文件 → sync 脚本复制不到，需在 Chrome 导出 HTML 再于 ego 导入；实测本机 Bookmarks 18 天未更新、Sync Data 仍活跃 + gaia_id 存在，确认是账号书签；README/progress 记录
* 057f19b 新增 sync-chrome-to-ego（Chrome → ego lite 单向数据同步）：便携版 Chrome 无安装注册 → ego 自带导入识别不到；symlink/硬链接不可行（Chromium 临时文件+rename 会断链、SQLite 运行时加锁）；脚本含进程检测（-Force 可跳过）/自动备份（保留最近 N 个）/逐项复制/多 profile；实测本机 Cookie 951 条、历史 12161 条迁移成功（integrity=ok）；README 与 progress 记录
* 0702c7c 新增 egolite（ego lite AI Agent 浏览器）自托管便携版：官方仅有 13MB Web 在线安装器（GitHub release 资产仅 226KB 更新包，无完整包）→ 从已安装 Application 目录打包 7z（610MB→191MB）上传 release vEgoLite（固定 tag）；清单为 7z 便携（顶层 ego.exe，bin=egolite），便携性已验证；无 checkver（无固定源），升级需重打包；README 本地维护表置顶重编号、progress 计数 148→149/86→87
* ead2ff4 progress.md 更新提交历史
* d9b86da 同步 README 第三方版本与日期列
* 5b5c3ba 自动更新第三方软件
* cdc373d progress.md 更新提交历史
* d1907e7 同步 README 第三方版本与日期列
* 03e4540 自动更新第三方软件
* b3f0a77 progress.md 更新提交历史
* cf5f2f1 progress.md 更新提交历史
* ec5d35a 同步 README 第三方版本与日期列
* 7ec932d 自动更新第三方软件
* af17285 progress.md 更新提交历史
* 8dc325c 同步 README 第三方版本与日期列
* 9e87521 自动更新第三方软件
* 1a3e07e myps推送
* 3f8866f progress.md 更新提交历史
* 41043cb 同步 README 第三方版本与日期列
* b072033 自动更新第三方软件
* 49bb1a4 progress.md 更新提交历史
* 17ebab3 同步 README 第三方版本与日期列
* 5dd3a2d 自动更新第三方软件
* 5f384d3 mypsh推送
* 3c28c3b progress.md 更新提交历史
* 7b52bea 同步 README 第三方版本与日期列
* a1b179a 自动更新第三方软件
* c600303 myscoop-update.py 镜像提示与 download.ps1 对齐：使用提示改为「[镜像] 使用 <域名> 加速下载（测速 N MB/s）」（原为完整 URL 形式）、新增「无可用镜像，改用直链下载」；未配置镜像时不打印任何镜像行；实测三场景（坏+好 / 全坏兜底直链 / 无配置）均正确；SKILL 与 progress 同步
* e18ce54 下载时在进度条上方提示所用镜像：Get-GitHubMirrorUrl 选中后打印「[镜像] 使用 <域名> 加速下载（测速 N MB/s）」（位于 Start-Download/aria2 之前，正好在进度条上方），无可用镜像时提示「改用直链下载」；跳过提示统一为域名格式；SKILL/progress 同步
* f2e2dff 坏镜像改为「提示 + 换下一个」而非删除：download.ps1 与 myscoop-update.py（新增 _mirror_probe_head）在测速前查 HEAD —— 不可达/非 2xx 或无 Content-Length 时打印 [镜像] <域名> … → 换下一个 并 continue；git.yylx.win 保留在 aria2-mirrors（镜像可能自愈，提示让用户知道当下谁不行）；实测两侧判据均正确；SKILL/progress 同步
* deffb2b 修镜像残缺导致的 hash 校验失败 + 无进度条：移除 git.yylx.win（其缓存的 anclicker 1.6.7 仅 537MB/正确 636MB，且不给 Content-Length → scoop 无进度条且必然 hash 失败）；download.ps1 加护栏——HEAD 无 Content-Length（或非 2xx）的镜像直接跳过；config.json 镜像 24→23 并同步 scoop 侧；SKILL/progress 记录取证过程（清单 hash 与上游 digest 一致，问题在镜像）
* 7ae68ad mypsh推送
* 0a923a2 download.ps1（Scoop 端）同步镜像测速换源：Get-GitHubMirrorUrl 改为逐个候选实测速度（curl -r 最多 4MB + --max-time 窗口 + %{speed_download}，状态码+速度双判定），3 秒内 <1MB/s 即换下一个、全部不达标兜底直链；环境变量与脚本侧同名；两个调用点（默认下载器/aria2）自动受益；SKILL 规则与 progress 同步（并注明 PS 侧测速与下载为两次请求、最多重下 4MB）
* 363e652 镜像按速度换源 + 修多架构 zip 重复下载 + 收录 evanocr：download_to 逐个候选测速（3 秒窗口 <1MB/s 即换下一个，全部不达标兜底直链，达标续写不浪费）；finalize_direct_manifest 新增 assume_digest（复用 fill_bin 实测值/缓存包，多架构 zip 清单不再下两遍，默认参数不影响其余调用路径）；evanocr 1.2.0 收录（上游仅 x64 主程序，插件包曾被兜底进 32bit/arm64 已改单架构）；README 置顶重编号、SKILL 规则与 progress 同步
* e6435f7 progress.md 更新提交历史
* cdb7f61 同步 README 第三方版本与日期列
* 9373f27 自动更新第三方软件
* bd5d6fb 修输入法卸载卡死：清理钩子从 post_uninstall 移到 pre_uninstall（scoop 在删目录前才执行它）——停 ctfmon → 杀进程 → 卸载器三级回退 → 删自己 tag → 删目录失败则 Move 到 persist busy（TSM DLL 文件锁只能靠同卷改名绕过）；qingjian/zhiyuime 各 16 条 pre_uninstall，与 --ime-hooks 输出逐字一致；post_uninstall 只留重启 ctfmon；SKILL 规则 23 与 progress 记录 scoop 卸载顺序与实测事故
* 2e007ad myscoop-update.py 自动写入输入法登记钩子：--add --dl 判定 IME 类时自动生成 post_install/post_uninstall（tag 来自 Inno 探测安装回滚前的注册表抓取，或按 app 名匹配本机已注册项；都拿不到则提示跑 --ime-hooks）；非 IME 清单不受影响；SKILL 规则 23 与 progress 同步
* 4744c37 输入法清单共存保证 + 脚本工具：qingjian/zhiyuime 的 post_uninstall 补齐（停 ctfmon 释放占用 → 定向删自己的 tag → 卸载 → 重启 ctfmon；登记用增量 API、清理只删自己 ⇒ 安装/升级/卸载任意组合互不干扰）；myscoop-update.py 新增 --ime-hooks（扫描本机 TSF 输入法并输出可粘贴钩子，实测与两清单逐字一致）；SKILL 规则 23 与 progress 补充共存保证与工具说明
* 58a6210 知语输入法装完/升级后不再消失：zhiyuime.json 补 post_install（InstallLayoutOrTip 登记 TSF tag + 重启 ctfmon）；更正 SKILL 规则 23/progress——恢复被删输入法必须走 TSF 登记，手工改 Preload 会被系统按 User Profile 覆盖（实测重启 ctfmon 即失效）
* 707bcdd 修 qingjian post_install：改用 input.dll 的 InstallLayoutOrTip 增量登记（Set-WinUserLanguageList 是全量覆盖，会清掉不在 WinRT 列表里的其他输入法——曾误删 zhiyuime 的 IMM32 登记 E0200804，已恢复）；SKILL 新增规则 23（输入法登记/刷新/取证）；progress 记录事故与恢复法
* 55f129e qingjian 装完即可用：manifest 加 post_install —— 写入当前用户输入法列表（Set-WinUserLanguageList -Force）+ 重启 ctfmon 强制重新枚举，免系统重启；notes 同步；progress 记录 TSF 输入法每用户列表机制
* 31ebd5c 修 anclicker 1.6.3 shim 失败：上游弃 Squirrel 壳改为 AnClicker\AnClicker.exe 直装目录，同步 bin/shortcuts（实测卸载重装 shim 成功）；SKILL/progress 记录「更新后包内布局漂移」教训
* 9c1fd1d mypsh推送
* 8c87183 知语输入法 1.7.60
* f540d5b 知语输入法 1.7.59
* 39355d4 mypsh推送
* 9d3ea64 知语输入法 1.7.58
* e0f256e progress.md 更新提交历史
* 696b108 同步 README 第三方版本与日期列
* 6d7f021 自动更新第三方软件
* da5bca9 移除 msime（水杉输入法）：删除 bucket/msime.json，README 第三方表删行并重编号（62→61），总数 148→147，progress 计数与提交历史同步
* 4db1e71 progress.md 更新提交历史
* 14164ea 同步 README 第三方版本与日期列
* ee6ac4a 自动更新第三方软件
* fa32b0d zhiyuime 1.7.57
* 47385e7 zhiyuime 1.7.56 test build (local only)
* 780c667 progress.md 更新提交历史
* e4983b1 同步 README 第三方版本与日期列
* 6e247a4 自动更新第三方软件
* 4600be9 progress.md 更新提交历史
* 213a39d zhiyuime 1.7.56 test build (local only)
* e49afc3 zhiyuime 1.7.55 test build (local only)
* 8aee2f8 zhiyuime 1.7.32 test build (local only)
* 47eebe6 zhiyuime 1.7.31 test build (local only)
* 8f712d8 zhiyuime 1.7.31 test build (local only)
* 6c9477c zhiyuime 1.7.30 test build (local only)
* f97500c zhiyuime 1.7.29 test build (local only)
* 4d8a150 zhiyuime 1.7.28 test build (local only)
* f1d38b5 zhiyuime 1.7.27 test build (local only)
* 8e6de36 progress.md 更新提交历史
* 65eb187 同步 README 第三方版本与日期列
* 9c3107b 自动更新第三方软件
* 21c84b2 progress.md 更新提交历史
* ffe22b8 README 更新第58条 cc-haha 描述：改为本地优先的跨平台 Claude Code / AI Agent 桌面工作台（去敏感表述）
* b59ec58 progress.md 更新提交历史
* d601b6c 新增第四重资产匹配「后缀骨架重选」（repick_by_suffix）：上游调整产品前缀段（如 cherry 2.1.6 去 -CN）时按公共后缀最长重选（护栏：同扩展名家族 + 后缀 ≥15 且首字符为分隔符 + 唯一最优 + 架构一致）；refresh_filename_in_template 增强「版本段→\」配对形态（模板保活）；实测 cherry 坏状态自动修回与人工修正逐字一致；回归 test_guards 6c 段
* 38bf54c progress.md 更新提交历史
* ba5f3a0 修 cherry 更新失败：上游 2.1.6 起资产名去掉 -CN 段，autoupdate 模板同步去 -CN 并升到 2.1.6（hash 取 API digest）——dry-run 验证匹配成功；repick 前缀重选因'唯一最优'护栏正确拒绝（portable/setup 平手，命名结构变化属人工确认场景）
* e2f87dc mypsh推送
* ae226c6 progress.md 更新提交历史
* a5e5cfb 修注册型 installer 模式误建 bin：Inno+注册型自动采用 installer 模式时置 skip_bin（安装后安装器自删、应用本体不在 \，写 bin 导致 Can't shim）；新增收录 水杉输入法 msime 0.10.1（README 置顶补行并重编号 61→62，progress 计数 147→148）；重跑 --add --dl 验证产出无 bin/shortcuts
* 3f543a6 zhiyuime 1.7.26 test build (local only)
* 858e111 progress.md 更新提交历史
* b564509 myscoop-update.py 顶部用法：补全「六、可选参数速查」（新增模式入口/--dl/--allow-archived/--probe-exe 等，29 个参数全覆盖，脚本核对无缺失）；修正示例笔误 --prllama → --name prllama
* 7142899 progress.md 更新提交历史
* fd4c750 myscoop-update.py 顶部用法补 --check 一致性速查（README ↔ bucket ↔ progress；不一致非零退出）；镜像项编号顺延为 11
* 7eaacec progress.md 更新提交历史
* 6723b4b progress.md 更新提交历史
* f2490fb 修 --dl 探测丢子目录路径：probe_installer_exes / probe_nsis_exes 改用相对路径（str(p.relative_to(root))）——原用 p.name 只取文件名，Inno/NSIS 子目录入口（如 sunpack 的 bin\\sunpack.exe）被写成顶级 bin=sunpack.exe → 建 shim 失败；实跑 --add --dl 验证重新生成的清单与手改逐字一致
* 941c002 progress.md 更新提交历史
* 74ca969 文档：记录解包类清单 bin 入口路径教训（sunpack 真实入口在 bin\\sunpack.exe；写 bin 前先列解包目录含子目录）
* 2fe479e 修 sunpack 清单：bin/shortcuts 指向 bin\\sunpack.exe——实际入口在 bin/ 子目录（根目录 sunpack-runtime.exe 是嵌入式 Python 运行时，非入口），修 shim 创建失败（Can't shim 'sunpack.exe': File doesn't exist）
* 2f99e25 progress.md 更新提交历史
* d47aec9 新增收录 Sunpack 1.1.8（Windows 全自动压缩包处理工具：后台监控/解压/递归/崩溃恢复，多架构 Inno Setup 解包）：README 第三方表置顶补行并重编号（60→61），progress 计数 146→147；顺带同步 README 版本列（zhiyuime 1.7.25）
* 9bc59c9 zhiyuime 1.7.25 test build (local only)
* 630881a zhiyuime: the manifest without a BOM
* 0ef39b1 zhiyuime 1.7.24 test build (local only)
* a66fa87 progress.md 更新提交历史
* faff223 同步 README 第三方版本与日期列
* 88446ca 自动更新第三方软件
* 6763aed progress.md 更新提交历史
* 738d686 progress.md 更新提交历史
* 868b869 CI 给更新脚本注入 GITHUB_TOKEN（Actions 自带临时令牌，配额 5000/h）——消除 --all 查 140+ 清单时的 403 rate limit；无新增 secret、仅本仓库运行期权限
* d51b07d progress.md 更新提交历史
* 66c3c4e progress.md 更新提交历史
* b02ce8a 文档：记录清单 BOM 防线（bucket/*.json 必须 UTF-8 无 BOM；工具读取端 utf-8-sig 容错 11 处）
* 4240ca4 progress.md 更新提交历史
* c7b7c49 同步 README 第三方版本与日期列
* db28d6c 修 zhiyuime.json 带 UTF-8 BOM 导致 CI 每晚报异常（Unexpected UTF-8 BOM）：① 去 BOM ② myscoop-update.py 读取端统一 utf-8-sig 容错（11 处读；写入仍 utf-8、不写 BOM）——实测带 BOM 文件不再报错
* 8ee61ed progress.md 更新提交历史
* 0afa7ca mypsh推送
* dc8cb26 zhiyuime 1.7.23 test build (local only)
* 9af5723 mypsh推送
* fbe6532 zhiyuime 1.7.22 test build (local only)
* c536986 zhiyuime 1.7.21 test build (local only)
* 7f2dd35 zhiyuime 1.7.20 test build (local only)
* 8b60215 zhiyuime 1.7.18 test build (local only)
* e8dfe2f zhiyuime 1.7.17 test build (local only)
* 85e00ac zhiyuime 1.7.16 test build (local only)
* f0e9476 zhiyuime 1.7.15 test build (local only)
* 5f8ad11 zhiyuime 1.7.14 test build (local only)
* 84d937f zhiyuime 1.7.12 test build (local only)
* f8016d9 zhiyuime 1.7.11 test build (local only)
* 746f962 zhiyuime 1.7.10 test build (local only)
* 12dbde3 zhiyuime 1.7.9 test build (local only)
* a253e3f zhiyuime 1.7.8 test build (local only)
* ab43791 progress.md 更新提交历史
* a1a012a 自管理式安装器升级为「停服务」形态（参考 zhiyuime.json）：装前 ① 旧版 *-installer-helper force-stop-server ② 按路径杀掉 persist 内进程 ③ sleep 800ms——停服务后可直接删（rename 仅兜底）；post_uninstall 同样先停服务 + 注册表搜索补 HKCU；装后校验 InstallLocation；zhiyiime.json 与生成器同步
* 9e1be96 zhiyuime manifest: UTF-8 with a BOM
* 3c7f798 zhiyuime 1.7.7 test build (local only)
* a3d6817 zhiyuime 1.7.6 test build (local only)
* a85be0d zhiyuime: smarter upgrade (stop the old service first, verify it took)
* aebed92 zhiyuime 1.7.5 test build (local only)
* 4913042 zhiyuime 1.7.4 test build (local only)
* 674e456 zhiyuime 1.7.3 test build (local only)
* be581ba zhiyuime 1.7.2 test build (local only)
* ad15eb7 zhiyuime 1.7.1 test build (local only)
* cb77183 zhiyuime 1.7.0 test build 2 (local only)
* 9311e2e zhiyuime 1.7.0 (local test build; do not push until the release is published)
* d42d1eb mypsh推送
* 38b5dbd progress.md 更新提交历史
* 6a67021 新增收录 SVCode 0.3.2（轻量的编辑优先文本与代码编辑器，Tauri 解包）：README 第三方表置顶补行并重编号（59→60），progress 计数 145→146
* 249a9e8 zhiyuime 1.6.6
* a132fcb zhiyuime 1.6.5
* 52d6a92 zhiyuime 1.6.4
* 9145f86 mypsh推送
* 5ce07c0 progress.md 更新提交历史
* af20294 新增收录 知语输入法 zhiyuime 1.6.3（zhiyi_ime 的自研进阶版：语音输入 / 划词翻译，与知意输入法共存；自管理式安装器 script 形态 + 装前清 /D 目标）：README 第三方表置顶补行并重编号（58→59），progress 计数 144→145
* c235790 zhiyuime 1.6.3
* fe1fcf7 zhiyuime 1.6.2
* a998dc8 bucket: zhiyuime 1.6.1; zhiyiime also looks under HKCU for the uninstaller
* 3fd737c progress.md 更新提交历史
* 6f2673c 同步 README 第三方版本与日期列
* ffee9cf 自动更新第三方软件
* 9723b84 mypsh推送
* 3e974e5 progress.md 更新提交历史
* b902bc5 新增收录 StarPie 1.8.0-beta.7（现代化 Windows 鼠标轮盘手势系统，Lightweight 便携 zip 官方 release）：README 第三方表置顶补行并重编号（57→58），progress 计数 143→144
* be7c272 progress.md 更新提交历史
* 3cdff3b 新增收录 Ludusavi 0.31.0（PC 游戏存档备份与恢复工具，多架构 zip 官方 release）：README 第三方表置顶补行并重编号（56→57），progress 计数 142→143
* c66ec38 progress.md 更新提交历史（含用户更新的 filee 1.10.2）
* 774ad41 修 zhiyiime 更新失败（DLL 占用场景）：/D 清理改「先删，删不掉则 Rename-Item 改名绕过」——残留 TSF/资源 DLL 被 explorer 等加载时 Remove-Item 报 Access denied（管理员亦然，属文件锁非权限），重命名目录实测可行；生成器同步 + SKILL/progress 记录
* 793ce61 progress.md 更新提交历史
* 0173e74 同步 README 第三方版本与日期列
* c32121a 自动更新第三方软件
* e812d1c progress.md 更新提交历史
* 9b947c1 progress.md 更新提交历史
* c5ebbeb 同步 README 第三方版本与日期列
* af8ffe8 自动更新第三方软件
* 25bc0cf progress.md 更新提交历史
* e3a82fb 修 zhiyiime 更新必失败：自管理式安装器 /D 目标装前清空（更新/重装时 persist 残留目录 → 安装器 exit 1）——清单加 Remove-Item，self_managing_installer_fields 生成器同步（以后收录自动带此步）；SKILL/progress 记录教训
* 64c3d51 myps推送
* ee11d8b mypsh推送
* edbbf9c progress.md 更新提交历史
* 6f54195 更新第三方软件：anclicker 1.5.2 / filee 1.10.1 / freellmapi 0.13.10 / taskbarpopup 1.1.1 / zhiyiime 1.4.4（--all 更新，README 版本列由内置同步自动跟随）
* a80bd48 资产打分新增源码包（拼音标记）降级：score_asset 对独立段 daima/yuanma 记 -20（与 CLI 档同级、只降级不排除）——修 anclicker 的 -win-DaiMa.zip 与 -win.zip 同分被顺序选中；README 打分表 / SKILL 规则 20 / progress 同步，test_guards 加 6b 回归
* 046891e progress.md 更新提交历史
* 242e33a 同步遗留改动：anclicker 1.4.9（上游资产再改名 -win.zip）/ bongocat 2.3.0
* 6a025f6 myscoop-update 更新后自动同步 README（内置 sync_readme_after_update：版本列 + 创建/更新日期列，本次变更清单取当天，本地 --all 一步到位；与 CI 内联步骤逻辑等价、CI 行为不变）；顺带同步 4 处 README 落后项，zhiyiime 1.4.2
* f8c1eb8 progress.md 更新提交历史
* 3312f4c 新增收录 Filee 1.10.0（免费开源文件转换器：拖拽即转 180+ 格式，全程离线无需上传）：README 第三方表置顶补行并重编号（55→56），progress 计数 141→142
* 194467a progress.md 更新提交历史
* ab10d9c README 知意输入法行描述同步：自管理式安装器 script 形态（装到 persist），非'固定装 Program Files'
* b63e9a8 修复 CI 两个'无法匹配'：anclicker 资产改名适配 + kvllama→kvninfer（上游双产品线拆分）；新增前缀重选第三重匹配 + tag_regex 资产守卫
* 3338e0c progress.md 更新提交历史
* 9a9d9ff 同步 README 第三方版本与日期列
* 48eef51 自动更新第三方软件
* c3bd99d progress.md 更新提交历史
* 585c8ae CI 提交历史重建对齐铁律 13：log 命令加 --decorate-refs-exclude=refs/tags/*
* 2a93c0c progress.md 更新提交历史
* 1619fbc 自管理式安装器自动判定：installer-helper 标记 → script 形态（RunAs + persist /D）；zhiyiime 清单修复为 script 形态
* 8ad73d1 progress.md 更新提交历史
* 6b94699 同步 README 第三方版本与日期列
* c1dcf59 自动更新第三方软件
* a5e97ad progress.md 更新提交历史
* fb7e96a installer 模式适配：卸载脚本三级回退 + 探针 0 跳过 bin（自管理式安装器）；收录知意输入法 zhiyiime
* ce0aaa6 progress.md 更新提交历史
* 7bf4fd1 铁律清理：修订 8 处与现状不符的条目（规则 1/6/7/13/14/20/21）
* 332e86b progress.md 更新提交历史
* ba20693 铁律新增第 22 条：README 第三方表跳转链接必须指向'引用项目地址'（清单 checkver.github 仓库）
* 5c594d9 progress.md 更新提交历史
* e4e9a1f README 第三方表跳转链接修正：14 行改为清单引用的项目地址（GitHub 仓库）
* 0776562 progress.md 更新提交历史
* 84ca7ef 同步 README 第三方版本与日期列
* 667b4ee progress.md 更新提交历史
* 8794903 progress.md 更新提交历史
* d5d6bbf SwitchHosts 改归第三方官方：迁移到自建构建仓库 w3c0929/SwitchHosts
* c154302 progress.md 更新提交历史
* 333f642 同步 README 第三方版本与日期列
* 0eec077 自动更新第三方软件
* 3429767 progress.md 更新提交历史
* 50eeea4 新增收录 TaskbarPopup 1.1.0（Windows 11 任务栏增强：最大化隐藏任务栏 + 长按 Win 迷你任务栏）：README 第三方表置顶补行并重编号（52→53），progress 计数 139→140
* f13ab3b progress.md 更新提交历史
* d0562bd Windows 资产判断修复：排除'隐身'的 macOS/Linux 资产（平台清单 + 同名 .dmg 成对）；收录 freellmapi
* 349fb1e progress.md 更新提交历史
* 2aa401e 智能模式Scoop(3).ps1 桶名匹配修复：兼容 Scoop v0.6.0 的 scoop-install.json 改名
* ec09b75 progress.md 更新提交历史
* ee372ca symlink.bat 版本分发改为数据驱动：git describe 取版本 + baseline.txt 比对，Scoop 新版本零改动
* b180775 progress.md 更新提交历史
* 9d796a9 symlink.bat 精简注释：移除版本分发说明（README 已有完整说明）
* 8f0ff71 progress.md 更新提交历史
* e391d1a symlink.bat 改造：config.json 改用镜像拷贝（真实文件），避免 Scoop 重写配置破坏软链接
* 361558d progress.md 更新提交历史
* 608bb88 补丁双基线分发：根补丁升级 v0.6.0 基线，新增 patches/v0.5.3，symlink.bat 按版本自动分发
* 30ed684 progress.md 更新提交历史
* f74797e 同步 README 第三方版本与日期列
* e22de33 自动更新第三方软件
* 4af5f36 progress.md 更新提交历史
* 748f7d2 新增收录 CC Switch 4.0.7（多 AI 编程助手桌面配置切换器，多架构 portable zip 官方 release）：README 第三方表置顶补行并重编号（50→51），progress 计数 137→138
* e4b02ec progress.md 更新提交历史
* 7202d10 镜像列表去重并按实测速度重排：31 项 → 24 项
* dacf399 myscoop 快照：137 款 Windows 软件 Scoop 清单（历史重写为单 commit）
```

## 新会话启动指南

1. 告诉 AI：`/skills-myscoop` 加载收录技能
2. 当前项目路径：`E:\09.同步\06.配置\myscoop`
3. 上传新软件：把文件放到该目录下，告诉 AI 文件名和类型
4. 阅读 `SKILL.md` 了解完整制作流程
5. 阅读 `README.md` 查看已收录软件列表
