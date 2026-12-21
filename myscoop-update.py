#!/usr/bin/env python3
"""
myscoop 管理脚本
通过 GitHub / Gitee API 免下载获取版本和哈希。

用法（按分类整理）:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  一、新增收录
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  # 1) GitHub / Gitee 仓库链接（自动解析仓库与 release，生成完整 manifest）
  python3 myscoop-update.py --add https://github.com/NanmiCoder/cc-haha.git
  python3 myscoop-update.py --add https://gitee.com/fasterthanlight/automatic_clicker_2.git
  python3 myscoop-update.py --add https://github.com/owner/repo --name my-app-name
  #    · 已存在清单默认【合并更新】：保留 bin/shortcuts/extract_dir/notes/pre_install 等人工字段，
  #      仅覆盖 version/url/hash/architecture；--force-new 强制全新重建（不保留旧字段）
  #    · 资产选择：本地终端会列出 Windows 资产并支持 ★ 勾选（选 1 个=单选，多个=多选），
  #      回车确认后继续（未勾选直接回车=默认第 1 项）；--no-pick 跳过交互直接用默认优先级
  #      （CI/管道环境自动跳过）
  #    · zip/7z + --exe-name 直接写 bin/shortcuts；拍平见「三、zip 拍平」

  # 2) 安装包直链（自动下载实测 SHA256、Inno Setup 检测、生成 autoupdate；
  #    GitHub 直链自动补全 description/homepage/license/checkver）
  python3 myscoop-update.py --add "https://down.pixpin.cn/PixPin_win_3.5.5.1.exe" --name pixpin --version 3.5.5.1
  python3 myscoop-update.py --add "https://github.com/SAOG0721/Magpie/releases/download/v0.6.8-experimental.1/Magpie-Experimental-x64.zip" --name magpie --version 0.6.8 --exe-name Magpie.exe
  #    可选参数：--exe-name 主程序名  --shortcut-name 快捷方式名  --version 版本号
  #              --checkver-url / --checkver-regex 网页版本检查  --homepage / --description / --license
  #              --force-download 强制重下  --no-keep 不保留 zip 到 staging/.dl_cache/
  #    安装器自动探测：Inno（静默安装）与 NSIS/Tauri（7z 解包）内置检测，唯一主程序自动写 bin，
  #    多个 exe 交互式选择（加 --select 编号|名称 免交互）；NSIS 自动补 pre_install

  # 3) 官网下载页（自动提取安装包链接与版本号，生成 checkver/autoupdate；href 抓不到时回退 JS 裸 URL）
  python3 myscoop-update.py --add "https://pixpin.cn/download/" --name pixpin

  # 4) manifest 模板补全（模板已含 hash 时自动跳过下载，秒级完成；--force-download 强制重算）
  python3 myscoop-update.py --from ./pixpin.template.json --name pixpin
  python3 myscoop-update.py --from staging/magpie.json --name magpie --out-dir bucket/
  python3 myscoop-update.py --from staging/magpie.json --name magpie --out-dir bucket/ --force-download

  # 5) zip 补全 / 生成 --fill-bin（接受本地清单或 zip 下载 URL）
  #    清单模式：下载 zip 探测 exe → 用户指定主程序 → 写 bin/shortcuts（自动 extract_dir 与模板）；
  #    优先复用 staging/.dl_cache/ 缓存免二次下载（--force-download 强制重下）
  python3 myscoop-update.py --fill-bin staging/magpie.json --name magpie --out-dir bucket/            # 交互选择
  python3 myscoop-update.py --fill-bin staging/magpie.json --name magpie --select 1 --out-dir bucket/ # 非交互
  python3 myscoop-update.py --fill-bin staging/magpie.json --name magpie --select Magpie.exe --out-dir bucket/
  #    URL 模式：直接由链接生成清单（复用缓存、GitHub 补全仓库信息），额外支持
  #    --version / --exe-name / --unzip / --flatten（双候选 exe 名自动匹配 zip 内全路径）：
  #    python3 myscoop-update.py --fill-bin "https://...kvmem-v0.16.0-rc3-windows-x86_64-cuda13.zip" \
  #        --name kvllama --version 0.16.0-rc3 --unzip --exe-name llama-kvmem-server.exe --out-dir bucket/

  # 6) 探测安装器真实 exe 名（Inno 静默安装→列名→自动回滚；便携 exe 直接提示；也支持本地路径）
  python3 myscoop-update.py --exe-name "https://github.com/.../xxx-Setup.exe" --name xxx
  python3 myscoop-update.py --exe-name "D:/scoop/cache/xxx#1.0.0#hash.exe" --name xxx

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  二、更新维护
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  # 7) 更新单个 manifest（免下载，GitHub API digest 实测；--dry-run 只检查不写盘）
  python3 myscoop-update.py bucket/contextmenumgr-plus.json
  python3 myscoop-update.py bucket/contextmenumgr-plus.json --dry-run

  # 8) 更新全部含 checkver 的 manifest（CI 每晚 1 点自动执行同款）
  python3 myscoop-update.py --all
  python3 myscoop-update.py --all --dry-run

  # 9) 注册型软件（输入法/驱动/右键菜单/Shell 扩展）存量清单迁移为 installer 模式
  #    （--add 新增时自动采用；ting 解包不执行注册脚本导致输入法/右键菜单缺失的场景）
  python3 myscoop-update.py --installer-mode bucket/qingjian.json   # 多个文件或 --all

  # 10) 一致性速查（改动/提交前跑一下）：README 两张表 ↔ bucket 清单 ↔ progress 计数
  #     校验行数之和、表格结构（数据行紧随分隔行 + 序号 1..N 连续）与逐条一一对应；
  #     不一致时非零退出（CI 已挂）
  python3 myscoop-update.py --check

  # 11) 输入法类清单的登记钩子：扫描本机已注册的 TSF 输入法（HKLM\\SOFTWARE\\Microsoft\\CTF\\TIP），
  #     打印可直接粘进清单的 post_install / post_uninstall 片段——安装器只做系统级注册、
  #     不登记到当前用户输入法列表 → 装完语言栏里没它、必须重启；
  #     登记用 input.dll 的 InstallLayoutOrTip（增量），绝不能用 Set-WinUserLanguageList（全量覆盖）
  python3 myscoop-update.py --ime-hooks          # 列出全部
  python3 myscoop-update.py --ime-hooks 青简      # 按描述过滤

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  三、zip 拍平三态与配对（--unzip / --flatten / --no-flatten / --more）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  # 默认（无参数）自动探测：唯一顶层目录且无散文件 → 加「带 exe 守卫」拍平 pre_install
  #     --unzip      无条件解压拍平一层（不检测 exe，内部层级保留）：
  #                  kvmem-*/bin/xxx.exe → $dir/bin/xxx.exe，bin 自动补全子路径
  #                  （直链 / --fill-bin URL 模式自动补；仓库模式需自己写 bin\\xxx.exe）
  #     --flatten    带 exe 守卫拍平（顶层目录内须有 exe，防误拍资源目录；仓库模式显式指定）
  #     --no-flatten 禁用拍平（zip 保持原生结构）      --unzip 优先于 --flatten
  #     --more 主程序 + cudart 运行时配对合并收录（如 llama.cpp Prism fork 拆包发行）：
  #     同架构、同 CUDA 版本的主程序 zip 与 cudart zip 成对生成 url/hash 数组
  #     （Scoop 依次解压合并到同一目录，等效 cudart 内容复制进主程序目录）；
  #     同架构多 CUDA 版本配对取最高（13.3 优先于 12.4）；无配对时回退常规流程
  #     --dl 生成 json 后必须下载探测：清空 API digest 强制实测下载重算 hash，自动补全
  #     bin/shortcuts/extract_dir —— zip/7z 复用 --fill-bin 引擎（列 exe 交互选择，
  #     --select 编号|exe名 免交互，含扁平化 pre_install 判定）；exe（portable/setup 统一）
  #     Inno/NSIS 检测 + 解包探测内部主程序并补 pre_install；msi 实测下载回填 hash；
  #     多架构自动下载 64bit 主架构；压缩包留 staging/.dl_cache/ 复用
  python3 myscoop-update.py --add https://github.com/PrismML-Eng/llama.cpp.git --more --name prllama
  python3 myscoop-update.py --add https://github.com/CherryHQ/cherry-studio.git --name cherry --dl

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  四、GitHub 下载镜像加速
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  # 11) 实际下载路径（直链/下载页/补全/hash 实测）对 GitHub release 文件优先走加速镜像：
  #     依次探测列表取第一个可达镜像，全部不可达自动回退原始 URL（与 Scoop download.ps1 补丁同机制）。
  #     镜像列表：环境变量 MYSCOOP_GH_MIRRORS（逗号分隔，完整 URL 或裸域名）优先，
  #     否则读 Scoop config.json 的 aria2-mirrors 数组（本机零配置复用）；均不设置则不走镜像
  $env:MYSCOOP_GH_MIRRORS = "https://hk.gh-proxy.org,https://gh-proxy.com"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  五、环境变量
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  GH_TOKEN（或 GITHUB_TOKEN）  提升 GitHub API 配额（仅对 api.github.com 生效）
  $env:GH_TOKEN = "ghp_xxx"    # PowerShell；Linux/macOS: export GH_TOKEN=ghp_xxx

  MYSCOOP_GH_MIRRORS           GitHub 镜像列表（见「四」，逗号分隔）
  MYSCOOP_INSECURE=1           等价 --insecure（跳过 SSL 证书校验；默认失败时已自动降级重试一次，
                               内容完整性由 sha256 清单比对兜底）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  六、可选参数速查
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  · 模式入口（用法详见「一」「二」）：
      --add <仓库链接|直链|下载页>        --from <模板.json>       --fill-bin <清单|zip URL>
      --exe-name <URL|本地 exe>           --all                    --check
      --installer-mode <清单...|--all>
  · 命名/输出：--name 应用名  --out-dir 输出目录（默认 staging/）
  · 版本与信息：--version 版本号（应与 tag 完全一致，含 -rc3 等后缀）
                 --homepage  --description  --license  --checkver-url  --checkver-regex
  · 主程序：--exe-name 主程序名（zip 可带子路径如 bin/xxx.exe）  --shortcut-name 快捷方式名
                 （--probe-exe 是 --exe-name 的旧名，兼容保留）
  · zip 拍平：--unzip / --flatten / --no-flatten（见「三」，仅 zip 类生效）
  · 收录/下载：--dl 生成后强制下载探测（清 API digest 实测重算 hash，补 bin/shortcuts/pre_install）
                 --more 主程序+cudart 配对合并（见「三」）  --force-download 强制重下
                 --no-keep 不保留 zip 缓存（默认留到 staging/.dl_cache/ 供复用）
  · 清单合并/覆盖：--force-new 覆盖重建（默认合并，保留 bin/shortcuts/extract_dir/notes 等人工字段）
  · 宽松/校验：--allow-archived 静音 archived/fork 仓库警告（默认提示）  --insecure 跳过 SSL 校验
                 （等价环境变量 MYSCOOP_INSECURE=1，见「五」）
  · 交互：--select 编号|名称 免交互选择 exe（配合 --add --dl / --fill-bin）
  · 全局：--dry-run 只检查不写盘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  七、输出约定
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  · 模式 2/3/4/5 生成的清单默认输出到仓库内 staging/（FALLBACK_OUT_DIR，已被 .gitignore 忽略），
    确认无误后用 --out-dir 指定正式目录（如 bucket/）
  · 仓库模式（--add <仓库>）直接输出 bucket/；zip/7z 下载后默认保留到 staging/.dl_cache/
    供 --fill-bin 等复用（--no-keep 可关闭）

"""

import json
import re
import sys
import os
import time
import urllib.request
import urllib.error
from urllib.parse import unquote
from pathlib import Path

BUCKET_DIR = Path(__file__).parent / "bucket"
# 直链/模板/页面新增模式的默认输出目录（staging/ 草稿区，已被 .gitignore 忽略）：
# 未经 --out-dir 指定时，清单落在 staging/，避免误写仓库 bucket；
# 确认无误后再用 --out-dir 指向 bucket 目录落实
FALLBACK_OUT_DIR = Path(__file__).resolve().parent / "staging"


def parse_repo_url(url):
    """解析仓库 URL，返回 (platform, owner, repo)"""
    url = url.rstrip("/")
    if url.endswith(".git"):
        url = url[:-4]
    for platform, host in [("github", r"github\.com"), ("gitee", r"gitee\.com")]:
        m = re.match(rf"https?://{host}/([^/]+)/([^/]+?)$", url)
        if m:
            return platform, m.group(1), m.group(2)
    return None, None, None


def api_base(platform):
    """获取 API 基地址"""
    if platform == "gitee":
        return "https://gitee.com/api/v5/repos"
    return "https://api.github.com/repos"


def download_base(platform, owner, repo):
    """获取下载基地址"""
    if platform == "gitee":
        return f"https://gitee.com/{owner}/{repo}/releases/download"
    return f"https://github.com/{owner}/{repo}/releases/download"


def fetch_json(url):
    """获取 JSON 数据

    可选认证：设置环境变量 GH_TOKEN 或 GITHUB_TOKEN 后，仅对 GitHub
    官方 API（https://api.github.com/*）附加 Authorization 头，配额从
    60 次/时提升到 5000 次/时；未设置时自动退回匿名请求。
    绝不把 token 发给其他域名（Gitee / 镜像 / 代理 / 自定义 checkver.url），
    防止公开仓库场景下 token 外泄。
    """
    headers = {"User-Agent": "myscoop-updater"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    # 限流/瞬时故障退避重试（429/5xx 与网络错误），最多 3 次
    last = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers=headers)
        try:
            with _open(req, 30) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            if (e.code == 429 or 500 <= e.code < 600) and attempt < 2:
                last = e
                time.sleep(2 ** attempt)
                continue
            raise
        except urllib.error.URLError as e:
            if attempt < 2:
                last = e
                time.sleep(2 ** attempt)
                continue
            raise
    raise last


def get_latest_release(owner, repo, platform="github"):
    """获取最新 release 信息。
    兼容"只发布 prerelease"的仓库（/releases/latest 会 404，如 SAOG0721/Magpie）：
    404 时回退到 releases 列表，取最新一个非 draft、非 untagged 的 release。"""
    base = api_base(platform)
    url = f"{base}/{owner}/{repo}/releases/latest"
    try:
        return fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        rels = fetch_json(f"{base}/{owner}/{repo}/releases?per_page=20")
        for r in rels:
            if r.get("draft"):
                continue
            if str(r.get("tag_name", "")).startswith("untagged-"):
                continue
            return r
        raise urllib.error.HTTPError(url, 404, "no usable release", None, None)


def get_repo_info(owner, repo, platform="github"):
    """获取仓库信息"""
    base = api_base(platform)
    url = f"{base}/{owner}/{repo}"
    return fetch_json(url)


def resolve_autoupdate_url(autoupdate_url, version):
    """替换 autoupdate URL 模板中的版本占位符（对齐 Scoop `Get-VersionSubstitution`）：
    $version / $majorVersion / $minorVersion / $patchVersion / $underscoreVersion /
    $dotVersion / $dashVersion / $cleanVersion / $preReleaseVersion / $matchHead / $matchTail"""
    return substitute_version(autoupdate_url, version)


ARCHIVE_EXTS = {"zip", "7z", "rar", "gz", "xz", "bz2", "tgz", "txz"}
INSTALLER_EXTS = {"exe", "msi"}


def _ext_family(name):
    """扩展名家族：archive（压缩包，zip/7z/tar.gz 等内部互通）/ installer（exe/msi）/ other。
    压缩包家族内部互认——zip 被发布方换成 7z 是同一份资产换了容器，不应阻断更新；
    archive 与 installer 之间严格隔离（zip↔exe 是两种形态，拒绝误配）。"""
    low = name.lower().rstrip(".")
    for ext in ("tar.gz", "tar.xz", "tar.bz2", "tgz", "txz"):
        if low.endswith("." + ext):
            return "archive"
    tail = low.rsplit(".", 1)[-1] if "." in low else ""
    if tail in ARCHIVE_EXTS:
        return "archive"
    if tail in INSTALLER_EXTS:
        return "installer"
    return "other"


def _norm_base(name):
    """基础名（去扩展名，含 tar.gz 复合扩展）数字段归一化：只比较文件身份，扩展名不参与。"""
    low = name.lower().rstrip(".")
    for ext in ("tar.gz", "tar.xz", "tar.bz2"):
        if low.endswith("." + ext):
            base = low[: -len(ext) - 1]
            break
    else:
        base = low.rsplit(".", 1)[0] if "." in low else low
    return re.sub(r"[\d.]+", "VER", base)


def _with_fragment(real, source):
    """回写真实下载 URL 时保留清单模板里的 #/rename 片段（如 #/dl.7z）。"""
    if isinstance(real, str) and isinstance(source, str) and "#" in source and "#" not in real:
        return real + "#" + source.split("#", 1)[1]
    return real


def url_filename_clean(url):
    """URL 文件名：去掉 #fragment / ?query，再做 %2B 等解码（与 release asset 名可比）。"""
    return unquote(url.split("#", 1)[0].split("?", 1)[0].split("/")[-1])


def match_asset(resolved_url, assets):
    """根据解析后的 URL 匹配对应的 release asset。优先级：
    精确同名 → 忽略大小写 → 基础名数字归一化相等（同扩展名优先，其次同家族互通）。"""
    filename = url_filename_clean(resolved_url)  # 去掉 #/rename 片段；%2B 等编码还原后再匹配
    for a in assets:
        if a["name"] == filename:
            return a
    for a in assets:
        if a["name"].lower() == filename.lower():
            return a
    f_base = _norm_base(filename)
    cand = [a for a in assets if _norm_base(a["name"]) == f_base]
    if not cand:
        return None
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    for a in cand:
        if a["name"].lower().endswith("." + ext):
            return a
    f_fam = _ext_family(filename)
    for a in cand:
        if _ext_family(a["name"]) == f_fam:
            return a
    return None  # 基础名同但家族不同（zip↔exe）：不匹配，防形态误配


def repick_by_prefix(current_name, assets):
    """第三重匹配：前缀重选。资产名含**每版变化的非数字标记**（如构建 sha：
    `…-ui-938c2f1.zip` → `…-ui-ae48ec0.zip`）时数字归一化无法命中——按"公共前缀最长"重选。
    护栏（全部满足才采用）：① 仅同扩展名家族的 Windows 资产；② 前缀 ≥12 字符且止于分隔符
    `-_./`（不截断在词中）；③ **唯一最优**（严格大于次优，防歧义如 `-windows-x64` vs
    `-linux-x64` 平手）；④ 架构判定与当前资产一致（防 x64→arm64 误切）。"""
    if not current_name:
        return None
    cur = str(current_name).lower()
    fam = _ext_family(cur)
    cur_arch = detect_arch(cur)
    cands = [a for a in assets
             if is_windows_asset(a.get("name", ""))
             and _ext_family(a.get("name", "")) == fam
             and detect_arch(str(a.get("name", "")).lower()) == cur_arch]
    best, best_len, second = None, 0, 0
    for a in cands:
        n = str(a.get("name", "")).lower()
        m = 0
        for x, y in zip(cur, n):
            if x != y:
                break
            m += 1
        if m > best_len:
            best, second, best_len = a, best_len, m
        elif m > second:
            second = m
    if not best or best_len < 12 or best_len <= second:
        return None
    if best_len < len(best["name"]) and best["name"][best_len - 1] not in "-_./":
        return None
    return best


def repick_by_suffix(current_name, assets):
    """第四重匹配：后缀骨架重选。上游**调整产品前缀段**（增删非版本标记，如 cherry 2.1.6 起
    去掉 `-CN`：`Cherry-Studio-CN-2.1.4-win-x64-portable.exe` → `Cherry-Studio-2.1.6-win-x64-portable.exe`）
    时，模板匹配、旧 URL 回退、前缀重选都会失败（公共前缀只到产品名，portable/setup 等形态段平手）
    ——按"与旧名的**公共后缀**最长"重选。护栏（全部满足才采用）：① 仅同扩展名家族的 Windows 资产；
    ② 公共后缀 ≥15 字符且起点止于分隔符 `-_./`（不截断在词中，如 `-win-x64-portable.exe`=21）；
    ③ **唯一最优**（严格大于次优）；④ 架构判定与当前资产一致。命中后由调用方
    refresh_filename_in_template 刷新 autoupdate 模板（模板保活，下次继续命中）。"""
    if not current_name:
        return None
    cur = str(current_name).lower()
    fam = _ext_family(cur)
    cur_arch = detect_arch(cur)
    cands = [a for a in assets
             if is_windows_asset(a.get("name", ""))
             and _ext_family(a.get("name", "")) == fam
             and detect_arch(str(a.get("name", "")).lower()) == cur_arch]
    best, best_len, second = None, 0, 0
    for a in cands:
        n = str(a.get("name", "")).lower()
        m = 0
        for x, y in zip(reversed(cur), reversed(n)):
            if x != y:
                break
            m += 1
        if m > best_len:
            best, second, best_len = a, best_len, m
        elif m > second:
            second = m
    if not best or best_len < 15 or best_len <= second:
        return None
    n = str(best["name"]).lower()
    cut = len(n) - best_len          # 公共后缀在新名中的起点
    # 后缀须从段边界开始（首字符是分隔符），不截断在词中（如公共后缀 x64-portable.exe 的
    # "x64" 可能是更长词段的尾巴）；cut==0 表示整个名字即后缀
    if cut > 0 and n[cut] not in "-_./":
        return None
    return best


def refresh_filename_in_template(manifest, old_name, new_name):
    """前缀/后缀重选后：把 autoupdate 模板（含架构）与顶层 extract_dir 里的旧资产文件名/目录名
    替换为新名——模板保活（下次更新继续命中），Scoop 客户端自更新不 404。
    模板里的文件名通常已模板化（版本段写成 `$version`）——除原样替换外，再尝试
    "版本段 → `$version`"的配对形态（如 `Cherry-Studio-CN-$version-…` → `Cherry-Studio-$version-…`），
    否则含具体版本的旧名在模板里根本找不到。"""
    if not old_name or not new_name or old_name == new_name:
        return False
    changed = False
    old_stem, new_stem = old_name.rsplit(".", 1)[0], new_name.rsplit(".", 1)[0]
    pairs = [(old_stem, new_stem)]
    mo = re.search(r"\d+(?:\.\d+)+", old_stem)
    mn = re.search(r"\d+(?:\.\d+)+", new_stem)
    if mo and mn:
        pairs.append((old_stem.replace(mo.group(0), "$version", 1),
                      new_stem.replace(mn.group(0), "$version", 1)))

    def _sub(v):
        nonlocal changed
        for o, n in pairs:
            if isinstance(v, str) and o in v:
                changed = True
                return v.replace(o, n)
        return v

    au = manifest.get("autoupdate") or {}
    for key in ("url", "extract_dir"):
        if key in au:
            au[key] = _sub(au[key])
    for blk in (au.get("architecture") or {}).values():
        if isinstance(blk, dict):
            for key in ("url", "extract_dir"):
                if key in blk:
                    blk[key] = _sub(blk[key])
    if "extract_dir" in manifest:
        manifest["extract_dir"] = _sub(manifest["extract_dir"])
    return changed


def refresh_build_in_template(manifest, asset, current_url):
    """方案A：模板构建号随资产刷新。资产名含 {版本}+{build} 段且清单有 autoupdate 模板时，
    把模板（url/extract_dir，含架构）与精确 extract_dir 中的旧 build 替换为新 build——
    模板保活，scoop 客户端自更新不再 404。构建号无法反推时返回 False（调用方回退去模板）。"""
    cur = url_filename_clean(current_url or "")
    om = re.search(r"\+(\d+)[^+]*$", cur)
    new_m = re.search(r"\+(\d+)[^+]*$", asset.get("name", ""))
    if not om or not new_m:
        return False
    old_b, new_b = om.group(1), new_m.group(1)
    if old_b == new_b:
        return True
    au = manifest.get("autoupdate")
    if not isinstance(au, dict):
        return False
    changed = False
    targets = []
    if isinstance(au.get("url"), str):
        targets.append((au, "url"))
    if isinstance(au.get("extract_dir"), str):
        targets.append((au, "extract_dir"))
    arch = au.get("architecture")
    if isinstance(arch, dict):
        for blk in arch.values():
            if isinstance(blk, dict) and isinstance(blk.get("url"), str):
                targets.append((blk, "url"))
    for obj, key in targets:
        nv = obj[key].replace(f"+{old_b}", f"+{new_b}")
        if nv != obj[key]:
            obj[key] = nv
            changed = True
    # 精确 extract_dir 一并同步（附带行为，不参与"模板可推导"判定）
    ed = manifest.get("extract_dir")
    if isinstance(ed, str) and f"+{old_b}" in ed:
        manifest["extract_dir"] = ed.replace(f"+{old_b}", f"+{new_b}")
    return changed


KEEP_FIELDS = ("bin", "shortcuts", "extract_dir", "notes", "pre_install", "post_install",
               "installer", "post_uninstall", "pre_uninstall", "env_add_path")


def merge_existing_manifest(out_path, template, drop=()):
    """--add 目标已存在时合并保留人工字段（bin/shortcuts/extract_dir/notes 等），
    由新模板覆盖 version/url/hash/checkver/autoupdate。返回保留字段列表。
    drop：显式丢弃的字段——如 `--select 0`（不建 bin/shortcuts）时防止旧占位 bin 被合并带回。"""
    out_path = Path(out_path)
    if not out_path.exists():
        return []
    try:
        old = json.loads(out_path.read_text(encoding="utf-8-sig"))
    except Exception:
        return []
    kept = []
    for k in KEEP_FIELDS:
        if k in drop:
            continue
        if k in old and k not in template:
            template[k] = old[k]
            kept.append(k)
    return kept


def handle_build_drift(manifest, asset, resolved_url, arch=None):
    """构建号漂移处理（C 组合策略）：优先刷新模板构建号（方案A，保留模板）；
    模板无法反推时去模板化+精确回写（方案B）。返回 'none' | 'refresh' | 'removed'。"""
    if asset["name"] == url_filename_clean(resolved_url):
        return "none"
    if refresh_build_in_template(manifest, asset, resolved_url):
        return "refresh"
    if sync_build_asset(manifest, asset, resolved_url, arch=arch):
        return "removed"
    return "none"


def sync_build_asset(manifest, asset, resolved_url, arch=None):
    """资产名与模板解析名不一致（构建号漂移，如 Cinetry_0.8.4+47→+48）时收尾：
    url 已由调用方回写真实资产；此函数移除 autoupdate 模板（防 scoop 客户端按旧模板 404），
    extract_dir 同步为资产 stem。返回 True 表示有漂移处理。"""
    fn = asset.get("name", "")
    if fn == url_filename_clean(resolved_url):
        return False
    au = manifest.get("autoupdate")
    if au is None:
        if isinstance(manifest.get("extract_dir"), str) and fn:
            manifest["extract_dir"] = fn.rsplit(".", 1)[0]
        return True
    if arch is None:
        # 弃用整个 autoupdate：无 url 模板时 extract_dir 等其他模板字段一并无用
        manifest.pop("autoupdate", None)
    else:
        au_arch = au.get("architecture") or {}
        au_arch.pop(arch, None)
        if au_arch:
            au["architecture"] = au_arch
            manifest["autoupdate"] = au
        else:
            au.pop("architecture", None)
            if not au:
                manifest.pop("autoupdate", None)
            else:
                manifest["autoupdate"] = au
    if isinstance(manifest.get("extract_dir"), str) and fn:
        manifest["extract_dir"] = fn.rsplit(".", 1)[0]
    return True


def heal_url_drift(manifest, assets):
    """版本未变但资产名漂移（构建号 +N 变化，如 Cinetry_0.8.4+47→+48）时自愈：
    回写真实 url/hash/extract_dir 并移除 autoupdate 模板。返回 True 表示有修复。"""
    if "architecture" in manifest:
        fixed = False
        for arch, blk in manifest["architecture"].items():
            cur = blk.get("url", "")
            if isinstance(cur, list):
                # 配对资产（--more）：逐项回写 url/hash；构建号内嵌 tag，无 +N 漂移处理
                hs = blk.get("hash") if isinstance(blk.get("hash"), list) else [""] * len(cur)
                changed = False
                for i, u in enumerate(cur):
                    a = match_asset(u, assets)
                    if a and a["name"] != url_filename_clean(u):
                        cur[i] = _with_fragment(a.get("browser_download_url") or u, u)
                        if a.get("digest") and i < len(hs):
                            hs[i] = a["digest"]
                        changed = True
                if changed:
                    blk["hash"] = hs
                    fixed = True
                continue
            a = match_asset(cur, assets)
            if a and a["name"] != url_filename_clean(cur):
                blk["url"] = _with_fragment(a.get("browser_download_url") or cur, cur)
                if a.get("digest"):
                    blk["hash"] = a["digest"]
                fixed |= handle_build_drift(manifest, a, cur, arch=arch) in ("refresh", "removed")
        return fixed
    cur = manifest.get("url", "")
    if isinstance(cur, list):
        # 配对资产（--more，单架构）：顶层 url/hash 数组逐项回写
        hs = manifest.get("hash") if isinstance(manifest.get("hash"), list) else [""] * len(cur)
        changed = False
        for i, u in enumerate(cur):
            a = match_asset(u, assets)
            if a and a["name"] != url_filename_clean(u):
                cur[i] = _with_fragment(a.get("browser_download_url") or u, u)
                if a.get("digest") and i < len(hs):
                    hs[i] = a["digest"]
                changed = True
        if changed:
            manifest["hash"] = hs
        return changed
    a = match_asset(cur, assets)
    # URL 中 %2B 等编码与资产名原字符（+）等价：解码后再比，避免误判漂移
    cur_name = url_filename_clean(cur)
    if not a or a["name"] == cur_name:
        return False
    manifest["url"] = _with_fragment(a.get("browser_download_url") or cur, cur)
    if a.get("digest"):
        manifest["hash"] = a["digest"]
    return handle_build_drift(manifest, a, cur) in ("refresh", "removed")


def heal_hash_drift(manifest, assets):
    """版本未变但上游重传了同版本资产时，用 API digest 自愈清单 hash（finch 回归）。

    背景：GitHub release 资产可在发布后重新上传，digest 随之变化而 tag/version 不变；
    CI 此前只在版本变化时写 hash，用户 `scoop update` 就会 hash 校验失败
    （finch 1.8.2：清单 f7ef35c3… vs 实际 ef0abda8…）。API digest 是权威值。
    仅处理字符串 url（数组型 --more 配对跳过）且有 digest 的资产；
    多架构逐架构按文件名匹配，缺失资产/无 digest 的架构保持原值。
    返回更新的字段名列表（如 ['64bit.hash']）。"""
    by_name = {a.get("name"): a for a in assets if a.get("digest")}
    if not by_name:
        return []
    changed = []

    def fix(block, label):
        url = block.get("url")
        if not isinstance(url, str) or not url:
            return
        asset = by_name.get(url_filename_clean(url))
        if not asset:
            return
        new = str(asset["digest"]).lower()
        if not new.startswith("sha256:"):
            new = "sha256:" + new
        if str(block.get("hash") or "").lower() != new:
            block["hash"] = new
            changed.append(label + "hash")

    if isinstance(manifest.get("architecture"), dict):
        for arch, blk in manifest["architecture"].items():
            if isinstance(blk, dict):
                fix(blk, arch + ".")
    else:
        fix(manifest, "")
    return changed


def is_windows_asset(name):
    """判断是否为 Windows 平台资产"""
    lower = name.lower()
    base = lower.rsplit("/", 1)[-1]
    # 明确排除非 Windows 格式
    if any(m in lower for m in [".dmg", ".appimage", ".rpm", ".deb", ".apk", ".bundle"]):
        return False
    # 非 Windows 平台安装包 / 磁盘镜像 / 扩展 / 元数据（用 endswith，避免 ".pkg" 这类子串误伤）：
    # - macOS：pkg/mpkg（教训：ElyOffice 的 .pkg 无 mac 标识，0/-5 分压过 windows setup.exe 的 -10 分）、
    #   xip（macOS 安装包）、app（应用包）、dsym/icns/plist/entitlements/mobileprovision（符号与签名配置）
    # - Linux：run（安装器）、ipk/opk/xbps/eopkg/pet（发行版包；deb/rpm/AppImage/snap/flatpak 已在上方）
    # - 其他平台：aab/xapk/apks（Android）、hap（HarmonyOS）、vsix（VS Code 扩展）、jar/wasm（非原生应用）
    # - 磁盘镜像/种子：iso/img/vhd/vhdx/vmdk/qcow2/torrent
    # - 哈希/签名/证书：md5/sha1/sha224/sha384/sha512/p7s/p7b/cer/der/p12/pfx/jks/keystore
    # - 文档/配置/补丁/日志/构建产物：ini/cfg/conf/toml/xml/nuspec/patch/diff/log/spec/lib/obj/so/dylib/exp/ilk/sym
    # - Windows 安装器附属：msm（合并模块）/wixpdb（WiX 调试库）
    if lower.endswith((
        ".pkg", ".mpkg", ".xip", ".app", ".app.zip", ".dsym", ".dsym.zip",
        ".icns", ".plist",
        ".entitlements", ".mobileprovision", ".provisionprofile", ".ds_store",
        ".run", ".ipk", ".opk", ".xbps", ".eopkg", ".pet",
        ".aab", ".xapk", ".apks", ".hap", ".vsix", ".jar", ".wasm",
        ".iso", ".img", ".vhd", ".vhdx", ".vmdk", ".qcow2", ".torrent",
        ".md5", ".sha1", ".sha224", ".sha384", ".sha512",
        ".p7s", ".p7b", ".cer", ".der", ".p12", ".pfx", ".jks", ".keystore",
        ".ini", ".cfg", ".conf", ".toml", ".xml", ".nuspec",
        ".patch", ".diff", ".log", ".spec",
        ".lib", ".obj", ".so", ".dylib", ".exp", ".ilk", ".sym",
        ".lz", ".lzma", ".msm", ".wixpdb",
    )):
        return False
    # 排除源码包/校验与元数据文件
    # .minisig 要单独列出：它以 ".minisig" 结尾，不匹配下面的 ".sig"
    # （教训：quiet-md 的 *-setup.exe.minisig 含 x64 拿到 +2 分，把真正的 setup.exe（-8 分）挤掉）
    # .pdb 是 Windows 调试符号（常与 setup.exe 同名），.zsync/.nupkg/.snupkg 等是更新与包管理元数据，
    # 都不是可安装的 Windows 包。
    if name.lower().endswith((".tar", ".tar.gz", ".tar.xz", ".tar.zst", ".txz",
                             ".txt", ".json", ".md", ".sum", ".sha256", ".asc", ".list", ".html",
                             ".yml", ".blockmap", ".sig", ".minisig", ".sbom",
                             ".pem", ".crt", ".attestation", ".intoto",
                             ".pdb", ".zsync", ".nupkg", ".snupkg", ".snap", ".flatpak",
                             ".ipa", ".debug", ".dwarf", ".map",
                             ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".webp", ".bmp",
                             ".bin", ".xz", ".zst", ".gz", ".bz2", ".dat", ".db", ".sqlite",
                             ".xpi", ".crx")):
        return False
    # 调试符号包（PDB 集合，不含可执行文件）与浏览器扩展包：都不是桌面应用本体
    # （教训：MisterDownloadManager 的 *-symbols-windows-x64.zip 与 *-x64.zip 同为 7 分，
    #   按列表顺序选中符号包 → --dl 探测「zip 内未发现 exe」）
    if re.search(r'(?i)(?:^|[-_.])symbols?(?:[-_.]|$)', base):
        return False
    if re.search(r'(?i)(?:^|[-_.])(?:extension|ext)(?:[-_.]|$)', base) or 'chrome-web-store' in base:
        return False
    # 校验和文件的其他写法：*.SHA256SUMS / *.sha512sums / *.md5sums / *.checksums / *.digest
    # （上面的 endswith 只覆盖 ".sum"/".sha256"；"…x64.SHA256SUMS" 这类写法会漏，且带 x64 时
    #   还能拿 +2 分——若 release 只发校验文件和 mac/linux 包，就会被当成主资产选走。
    #   教训：vtracer 的 VTracer_1.0.0-alpha.4_x64.SHA256SUMS）
    if re.search(r"(?i)\.(?:sha\d{0,3}sums?|md5sums?|checksums?|digests?|sums?)$", base):
        return False
    # 排除源码包（-source / -src 独立段）与脚本/网页源码文件——都不是可安装的 Windows 包
    # （教训：kvmem-llama.cpp 的 -source.zip 曾被当 Windows 资产兜底进 32bit/arm64；
    #   教训：MameKeyNote 的 release 附带 main.js / styles.css（0 分），曾把真正的
    #   MameKeyNote_0.2.7_x64-setup.exe（-8 分）挤到后面）
    if re.search(r"(?:^|[-_.])(?:src|source)(?:[-_.]|$)", base):
        return False
    if base.endswith((".ps1", ".psm1", ".sh", ".bash", ".bat", ".cmd", ".py", ".rb", ".pl",
                      ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".css", ".scss", ".sass",
                      ".less", ".vue", ".svelte", ".htm", ".php")):
        return False
    # 跨平台编译的裸二进制后缀（Go/Rust 等无 .exe 平台产物，如 ttyd.arm / ttyd.x86_64 / ttyd.i686）
    if base.endswith((".arm", ".armhf", ".i686", ".i386", ".i586", ".x86_64", ".amd64",
                      ".aarch64", ".s390x", ".mips", ".mips64", ".mips64el", ".mipsel",
                      ".ppc64", ".ppc64le", ".riscv64", ".loongarch64")):
        return False
    # 无扩展名且无 win 标记 → 非 Windows（裸校验文件/脚本，如 SHA256SUMS）
    if "." not in base and not re.search(r"win|windows", lower):
        return False
    # 明确排除非 Windows 平台标识
    if re.search(r'[-.]mac(?:os)?[-.]', lower) or re.search(r'[-.]mac$', lower.rsplit('.', 1)[0] if '.' in lower else ''):
        return False
    if "darwin" in lower or "macos" in lower:
        return False
    if any(d in lower for d in ["linux", "ubuntu", "debian", "fedora", "centos",
                                "freebsd", "openbsd", "netbsd", "archlinux",
                                "manjaro", "gentoo", "rhel", "suse", "alpine"]):
        return False
    # Linux 专属标识（libc 变体/树莓派）与 HarmonyOS：作为独立段出现时视为非 Windows
    if re.search(r"(?i)(?:^|[-_.])(?:musl|glibc|raspberrypi?|rpi|harmonyos?)(?:[-_.]|$)", lower):
        return False
    if "android" in lower or "ios" in lower:
        return False
    return True


def foreign_platform_assets(assets):
    """识别 release 中属于 macOS/Linux 的资产名（供 Windows 候选排除）。两条规则叠加：
    ① 权威：electron-builder 平台清单 latest-mac.yml / latest-linux.yml 里列出的文件；
    ② 启发式：与同名 .dmg 成对的 .zip（去扩展名后相同）视为 macOS。
    教训：freellmapi 的 -x64.zip/-arm64.zip 实为 macOS 包（名字里没有 mac 标记），
    被当 Windows 资产选走 → --dl 探测"未发现 exe"（里面是 .app 包），真正的
    Windows 包 -win.zip 反被通用兜底塞进 32bit 槽位。"""
    names = [a.get("name", "") for a in assets]
    out = set()
    by_name = {a.get("name", ""): a for a in assets}
    # 规则①：平台清单（只对存在的清单文件发请求，非 electron 项目零开销）
    for y in ("latest-mac.yml", "latest-linux.yml"):
        if y in by_name:
            u = by_name[y].get("browser_download_url", "")
            try:
                txt = fetch_text(probe_mirror_url(u))
            except Exception:
                continue
            out |= set(re.findall(r"(?m)^\s*-\s*url:\s*(\S+)", txt))
            out |= set(re.findall(r"(?m)^\s*path:\s*(\S+)", txt))
    # 规则②：与 .dmg 同名成对的 .zip（启发式，无需请求）
    stems = {n[:-4].lower() for n in names if n.lower().endswith(".dmg")}
    for n in names:
        if n.lower().endswith(".zip") and n[:-4].lower() in stems:
            out.add(n)
    return out


def _release_has_windows_asset(release):
    """release 是否含可下载的 Windows 资产。无资产（monorepo/changesets 子包噪音 tag）
    或仅含非 Windows 资产（含实为 macOS/Linux 的资产，见 foreign_platform_assets）时返回
    False，供更新流程预检跳过/回退。"""
    assets = release.get("assets") or []
    foreign = foreign_platform_assets(assets)
    return any(is_windows_asset(a.get("name", "")) and a.get("name", "") not in foreign
               for a in assets)


# 预发布版本串特征（要求是独立段，避免 premium / arch 之类误判）
_PRERELEASE_TAG_RE = re.compile(
    r"(?i)(?:^|[-._])(?:rc|beta|alpha|preview|pre|dev|nightly|canary)\d*(?:$|[-._])")


def _version_looks_prerelease(version):
    """版本串是否像预发布（如 0.16.0-rc3 / 2.0-beta.1）。
    仅凭 GitHub 的 prerelease 标志不够——作者常把 rc 标成正式版，故按版本串判定。"""
    return bool(_PRERELEASE_TAG_RE.search(str(version or "")))


def _warn_if_prerelease(version, where="", name=""):
    """直链/模板类入口（无 release 列表可选）的预发布提示——不阻断，用户已显式给出源。"""
    if _version_looks_prerelease(version):
        print(f"[提示] {name + ': ' if name else ''}版本 {version} 像预发布版（rc/beta/…）{where}；如非本意请改用稳定版链接。")


def _ver_of_tag(tag):
    """release tag → 与清单一致的 version（剥离平台前缀与 v）。"""
    v = re.sub(r"^(windows|win64|win32|macos|darwin|linux|ubuntu)[-_]v", "", str(tag or ""), flags=re.I)
    return v.lstrip("v")


def pick_effective_release(owner, repo, platform="github", want_platform=None, rels=None):
    """挑一个"有效" release（--add 收录与更新路径回退共用）。
    候选 = releases 列表去掉 draft / untagged-，要求：含可下载的 Windows 资产；
    平台 tag 匹配 want_platform（若给定）。取列表中最新的一个；找不到返回 None。

    只按"资产"判定，不看 prerelease/rc——上游常把发布标成预发布但资产完整，且最新
    版本可能恰好是零资产的空 release（如 kvmem-llama.cpp 的 v0.17.0），需往下探到
    最近一个真正带 Windows 资产的 release。"""
    if rels is None:
        try:
            rels = fetch_json(f"{api_base(platform)}/{owner}/{repo}/releases?per_page=30")
        except Exception as e:
            print(f"  [错误] 获取 {owner}/{repo} releases 失败: {e}")
            return None
    for r in rels:
        if r.get("draft") or str(r.get("tag_name", "")).startswith("untagged-"):
            continue
        if not _release_has_windows_asset(r):
            continue
        if want_platform and not _platform_tag_passes(r.get("tag_name", ""), want_platform):
            continue
        return r
    return None


def describe_release_candidates(owner, repo, platform="github", rels=None):
    """--add 找不到有效 release 时，打印候选（tag / 预发布? / Windows 资产数）供人工判断。"""
    if rels is None:
        try:
            rels = fetch_json(f"{api_base(platform)}/{owner}/{repo}/releases?per_page=20")
        except Exception as e:
            print(f"  获取候选 release 失败: {e}")
            return
    rels = [r for r in (rels or []) if not r.get("draft")]
    if not rels:
        print("  该仓库没有任何 release。")
        return
    print("  可用 release（tag | 预发布? | Windows 资产数）:")
    for r in rels:
        tag = str(r.get("tag_name", ""))
        pre = bool(r.get("prerelease")) or _version_looks_prerelease(_ver_of_tag(tag))
        nwin = sum(1 for a in (r.get("assets") or []) if is_windows_asset(a.get("name", "")))
        print(f"    {tag:30s} 预发布={str(pre):5s} win资产={nwin}")


def detect_arch(name):
    """从文件名检测架构"""
    lower = name.lower()
    if "arm64" in lower or "aarch64" in lower:
        return "arm64"
    # x86_64 必须优先于 x86 检查（x86_64 含 x86 子串，旧逻辑误判 32bit）
    if "x86_64" in lower or "x64" in lower or "64bit" in lower or "amd64" in lower or "win64" in lower:
        return "64bit"
    if "x86" in lower or "i686" in lower or "i386" in lower or "i586" in lower or "32bit" in lower or "ia32" in lower:
        return "32bit"
    return None


def score_asset(name):
    """给 Windows asset 打分，分数越高越好"""
    lower = name.lower()
    score = 0
    # 优先便携版
    if "portable" in lower:
        score += 10
    # zip/7z 优先于 exe（zip 可解压）
    if name.endswith(".zip") or name.endswith(".7z"):
        score += 5
    elif name.endswith(".exe"):
        # 有 setup/install 字样的是安装包，降到最低档（与 MSI 同档），
        # 免安装直用版（如 floral-notepaper_1.2.0.exe）优先
        if "setup" in lower or "install" in lower:
            score -= 10
    # MSI 保留但降低优先级，避免 Scoop 自动解包执行完整安装到系统
    # 如需恢复 MSI 正常优先级，删除下面两行即可
    elif name.endswith(".msi"):
        score -= 10
    # 中文版优先（_zh、-zh、chs、cn）
    if re.search(r'[._\-]zh[._\-]|_zh$|-zh$|[._\-]chs[._\-]|[._\-]cn[._\-]', lower):
        score += 3
    # GPU 优先级：NVIDIA 通用(+8) > 指定 CUDA(+6) > 通用包(0) > 非 N 卡专用(-4)
    has_nvidia = re.search(r'[._\-]nvidia|nvidia', lower)
    has_cuda_ver = re.search(r'[._\-]cu\d{2,3}|cuda[._\-]?\d', lower)  # 兼容 cuda13 / cuda-13.3 / cu12 写法
    has_amd = re.search(r'[._\-]amd[._\-]|rocm|radeon', lower)
    has_hip = re.search(r'[._\-]hip[._\-]|hip$', lower)  # AMD HIP（非 N 卡）专用构建
    has_intel = re.search(r'[._\-]intel[._\-]|intel', lower)
    if has_nvidia and not has_cuda_ver:
        score += 8  # NVIDIA 通用版最高优先
    elif has_cuda_ver:
        score += 6  # NVIDIA 指定 CUDA 版本
    elif has_intel:
        score += 0  # Intel（不额外加分）
    # 非 N 卡专用（AMD HIP / ROCm / Radeon）降一级：通用 x64 包应优先。
    # 教训：Strata 的 strata-windows-x64-hip.zip 与通用包同为 7 分（hip 不含任何 GPU 关键词），
    # 平手后按列表顺序被选中 → 非 N 卡包反而优先。
    if has_amd or has_hip:
        score -= 4
    # CLI / 裸二进制（工具链命名）降级：GUI 应用常同时发 CLI 包（bdl-cli-0.8.4-windows-x64.zip）
    # 或裸二进制（vtracer-x86_64-pc-windows-msvc.zip）与安装器（setup/msi）；这类包不是桌面应用的
    # 替代品 → 排到安装器之后（-20 低于 installer 档的 -10）。
    # 教训：bdl 曾选中 bdl-cli-…zip、vtracer 曾选中 -msvc.zip，把 GUI 应用装成了命令行工具。
    if re.search(r'(?i)(?:^|[-_.])(?:cli|msvc|gnu)(?:[-_.]|$)', lower):
        score -= 20
    # 源码包（拼音标记）降级：中文项目常用 DaiMa / YuanMa 命名源码包（= -source/-src 同义，
    # 只是用拼音），不是可安装的 Windows 包。这里只降级、不排除（与 is_windows_asset 的
    # src/source 排除不同）：上游仅发源码包时仍可兜底选中。降幅同 CLI 档（-20）。
    # 教训：AnClicker 的 AnClicker-v1.5.2-win-DaiMa.zip 与 AnClicker-v1.5.2-win.zip 同为 5 分，
    # 平手后按列表顺序被选走（源码包反被优先）。
    if re.search(r'(?i)(?:^|[-_.])(?:daima|yuanma)(?:[-_.]|$)', lower):
        score -= 20
    # x64 优先
    if "x64" in lower or "64bit" in lower or "amd64" in lower:
        score += 2
    # arm64 降级：通用版（无架构标记）应优先于 arm64 专版
    if "arm64" in lower or "aarch64" in lower:
        score -= 5
    # 防御性兜底：签名 / 校验 / SBOM / 调试符号 / 浏览器扩展等元数据一律沉底。
    # is_windows_asset 已排除这些后缀，此处防止规则漏网时靠 "x64" 加分反超真正的安装包。
    if re.search(r'(?i)\.(?:minisig|sig|asc|sha\d*|sums?|sbom|pem|crt|attestation|intoto|'
                 r'pdb|zsync|nupkg|snupkg|snap|flatpak|ipa|debug|dwarf|map|'
                 r'png|jpg|jpeg|gif|ico|svg|webp|bmp|bin|xz|zst|gz|bz2|dat|db|sqlite|xpi|crx|'
                 r'js|mjs|cjs|jsx|ts|tsx|css|scss|sass|less|vue|svelte|htm|html|php)$', lower):
        score -= 100
    if re.search(r'(?i)(?:^|[-_.])symbols?(?:[-_.]|$)', lower) or 'chrome-web-store' in lower:
        score -= 100
    if re.search(r'(?i)(?:^|[-_.])(?:extension|ext)(?:[-_.]|$)', lower):
        score -= 100
    return score


def max_num(name):
    """文件名中最大的版本号（用于同分 tie-breaker：最新=数字最大）。
    只取点号版本（如 13.3、1.2.11），忽略 x64/32 这类架构数字。"""
    nums = re.findall(r"\d+\.\d+(?:\.\d+)*", name)
    if nums:
        return max(tuple(int(x) for x in n.split(".")) for n in nums)
    runs = [int(x) for x in re.findall(r"\d+", name)]
    return (max(runs),) if runs else (0,)


def pick_asset(group):
    """组内择优：score_asset 最高；同分取文件名版本号最大（规则①）"""
    best = None
    bscore, bnum = -1 << 30, None
    for a in group:
        sc = score_asset(a["name"])
        nm = max_num(a["name"])
        if sc > bscore or (sc == bscore and (bnum is None or nm > bnum)):
            best, bscore, bnum = a, sc, nm
    return best


# --more 模式：主程序 + CUDA 运行时（cudart）配对合并收录。
# 运行时包以这些前缀命名（如 cudart-llama-bin-win-cuda-13.3-x64.zip），
# 与同名架构、同 CUDA 版本的主程序包（如 llama-prism-…-bin-win-cuda-13.3-x64.zip）
# 组成一对：两个 zip 都要下载，Scoop url 数组会把两者解压合并到同一目录。
CUDA_RUNTIME_PREFIXES = ("cudart-",)


def parse_cuda_asset(name):
    """解析 CUDA 资产 → (arch, cuda_ver, kind) 或 None。
    kind: 'main'（主程序）/ 'runtime'（cudart 运行时）。
    仅识别含 cuda{ver} 标记、可检测架构的 Windows 包；
    无架构标记（如 xcframework）或无 CUDA 版本号（cpu/vulkan/hip）返回 None。"""
    arch = detect_arch(name)
    if not arch:
        return None
    lower = name.lower()
    m = re.search(r"cuda[._-]?(\d+(?:\.\d+)*)", lower)
    if not m:
        return None
    cuda_ver = tuple(int(x) for x in m.group(1).split("."))
    kind = "runtime" if lower.startswith(CUDA_RUNTIME_PREFIXES) else "main"
    return (arch, cuda_ver, kind)


def build_runtime_pairs(win_assets):
    """--more 模式：识别「主程序 + cudart 运行时」配对（同架构、同 CUDA 版本）。
    同一架构存在多组 CUDA 版本配对时，取版本最高者（13.3 优先于 12.4）。
    返回 {arch: {"main": asset, "runtime": asset, "cuda_ver": (…), "cuda_str": "13.3"}}；
    无任何配对时返回空 dict（调用方回退常规流程）。
    参数 win_assets 与 add_manifest 同形：[(asset, score), …]"""
    by_arch = {}
    for a, _s in win_assets:
        info = parse_cuda_asset(a["name"])
        if info:
            arch, cver, kind = info
            d = by_arch.setdefault(arch, {})
            d.setdefault(kind, {})[cver] = a
    pairs = {}
    for arch, kinds in sorted(by_arch.items()):
        mains = kinds.get("main", {})
        runtimes = kinds.get("runtime", {})
        common = sorted(set(mains) & set(runtimes), reverse=True)
        if not common:
            continue
        best_ver = common[0]
        pairs[arch] = {
            "main": mains[best_ver],
            "runtime": runtimes[best_ver],
            "cuda_ver": best_ver,
            "cuda_str": ".".join(str(x) for x in best_ver),
        }
    return pairs


def generate_autoupdate_url(asset_name, tag, has_v_prefix, platform="github", owner=None, repo=None,
                            replace_in_name=True):
    """根据 asset 文件名和 tag 生成 autoupdate URL 模板。
    文件名模板化优先级（replace_in_name=True 时）：
    1. tag 子串（如非语义 tag prism-b10709-9a9394a 出现在文件名中）→ $version
       （tag 去 v 后长度 ≥4 才启用，防短 tag 误替换文件名其他位置；
       与 tag 解耦的 CUDA 版本段保持写死，实测：一个 tag 下同时挂多套 CUDA 资产）
    2. 点号版本段（如 1.2.3 / 13.3）→ $version（原有行为）
    replace_in_name=False：文件名完全保持原样（--more 配对的 cudart 运行时——
    文件名无 tag 段、只有与 tag 解耦的 CUDA 版本，模板化反而会在下版 404）。"""
    new_name = asset_name
    if replace_in_name:
        tag_clean = tag.lstrip("v")
        if len(tag_clean) >= 4 and tag_clean in asset_name:
            new_name = asset_name.replace(tag_clean, "$version")
        else:
            ver_match = re.search(r"[\d]+(?:\.[\d]+)+", asset_name)
            if ver_match:
                new_name = asset_name.replace(ver_match.group(0), "$version")

    v_prefix = "v" if re.match(r"^v", tag) else ""
    if platform == "gitee" and owner and repo:
        return f"{download_base(platform, owner, repo)}/{v_prefix}$version/{new_name}"
    return f"https://github.com/{{owner}}/{{repo}}/releases/download/{v_prefix}$version/{new_name}"


def find_duplicate_source(owner, repo, exclude_app=None):
    """在既有 bucket 清单里找 checkver 指向同一 owner/repo 的清单（防重复收录 / 上游改名）。

    覆盖三种写法：checkver.github（https://github.com/o/r）、checkver.url 的 API 形式
    （https://api.github.com/repos/o/r/…，如 updist 的文本正则 checkver）、homepage 含仓库地址。"""
    target = f"github.com/{owner}/{repo}".lower()
    hits = []
    for p in sorted(BUCKET_DIR.glob("*.json")):
        if exclude_app and p.stem == exclude_app:
            continue
        try:
            m = json.load(open(p, encoding="utf-8-sig"))
        except Exception:
            continue
        cv = m.get("checkver") or {}
        blob = " ".join(str(x) for x in (cv.get("github", ""), cv.get("url", ""),
                                         m.get("homepage", ""))).lower()
        # 统一去掉 API 形式的 /repos/ 段，使 api.github.com/repos/o/r 也能被 github.com/o/r 命中
        blob = blob.replace("github.com/repos/", "github.com/")
        if target in blob:
            hits.append(p.stem)
    return hits


_PORTABLE_VER_RE = re.compile(r"(?:^|[-_.])v?\d+(?:\.\d+)+(?=$|[-_.])")
_PORTABLE_RENAME_MARK = "Rename-Item -Path $e.FullName"


def _portable_rename_fields(asset_name, app_name):
    """单 exe 便携资产名含版本号时，返回 (固定文件名, 安装时重命名 pre_install 脚本)。

    例：arke-0.9.1.exe → arke.exe（bin/shortcuts 用固定名，pre_install 每次安装重命名）。
    背景：autoupdate 只更新 version/url/hash，改不了 bin/shortcuts；资产名带版本号时
    升版后文件变成 arke-0.10.0.exe，写死的 bin 会让 shim/快捷方式指向不存在的文件
    （sync_bin_version 只能修补 CI 已更新的清单，`scoop install app@版本` 仍会坏）。
    文件名不含版本号时返回 None（对现有清单零影响）。
    """
    name = str(asset_name or "")
    if not name.lower().endswith(".exe"):
        return None
    m = _PORTABLE_VER_RE.search(name)
    if not m:
        return None
    prefix, suffix = name[:m.start()], name[m.end():]
    stem = re.sub(r"[-_.]+$", "", prefix) or str(app_name or "app")
    fixed = stem + suffix
    if fixed.lower() == name.lower():
        return None
    # 通配：版本段位置换成 *（升版后仍能匹配），如 arke*.exe / App*-x64.exe；
    # 版本在文件名开头（prefix 为空）时退化为 *.exe（$dir 内该清单只有这一个 exe）
    glob = (prefix.rstrip("-_.") + "*" + suffix) if prefix else ("*" + suffix)
    fixed_ps = fixed.replace("'", "''")
    script = ('$e = Get-ChildItem "$dir\\%s" | Select-Object -First 1; '
              "if ($e -and $e.Name -ne '%s') { Rename-Item -Path $e.FullName -NewName '%s' -Force }"
              % (glob, fixed_ps, fixed_ps))
    return fixed, script


def _is_portable_rename_script(value):
    """pre_install 是否为 _portable_rename_fields 生成的脚本（--add --dl 重跑清理旧值用）。"""
    items = [value] if isinstance(value, str) else (value if isinstance(value, list) else [])
    return any(_PORTABLE_RENAME_MARK in str(x) and 'Get-ChildItem "$dir\\' in str(x) for x in items)


def _write_placeholder_manifest(manifest_path, description, homepage, license_val, platform, owner, repo):
    """无 Release 的仓库：写一个占位 manifest 供人工补充 url/hash。"""
    manifest = {
        "version": "1.0",
        "description": description,
        "homepage": homepage,
        "license": license_val,
        "url": f"https://{platform}.com/{owner}/{repo}/releases",
        "hash": "sha256:" + "0" * 64,
        "notes": "需要手动设置下载地址和 hash，该项目无 Release。"
    }
    s = str(manifest_path)
    with open(s, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4, ensure_ascii=False)
        f.write("\n")
    print(f"\n[占位] manifest 已创建: {s}")
    print("  请手动补充 url 和 hash 后替换。")
    return s


def _enable_ansi():
    """Windows 控制台启用 VT 转义序列（光标/清屏/反显）。"""
    if os.name != "nt":
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def _read_pick_key():
    """读取一个按键：up/down/home/end/pgup/pgdn/space/enter/esc/其他字符。"""
    if os.name == "nt":
        import msvcrt
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            ch2 = msvcrt.getwch()
            return {"H": "up", "P": "down", "G": "home", "O": "end",
                    "I": "pgup", "Q": "pgdn"}.get(ch2, "")
        if ch == "\r":
            return "enter"
        if ch == " ":
            return "space"
        if ch == "\x1b":
            return "esc"
        if ch == "\x03":
            raise KeyboardInterrupt
        return ch
    import select
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        ch = os.read(fd, 1)
        if ch == b"\x1b":
            seq = b""
            while True:
                ready = select.select([fd], [], [], 0.02)[0]
                if not ready:
                    break
                seq += os.read(fd, 1)
            return {b"[A": "up", b"[B": "down", b"[H": "home", b"[F": "end",
                    b"[5~": "pgup", b"[6~": "pgdn"}.get(seq, "esc")
        if ch in (b"\r", b"\n"):
            return "enter"
        if ch == b" ":
            return "space"
        return ch.decode("utf-8", "ignore")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def _can_pick_interactively():
    try:
        return sys.stdin.isatty() and sys.stdout.isatty()
    except Exception:
        return False


def pick_assets_interactive(win_assets):
    """资产优先级列表的交互选择：★ 勾选，选 1 个=单选、选多个=多选；回车确认。
    什么都不勾直接回车 = 默认第 1 项（最高优先级）；Esc/Ctrl+C 返回 None（回退自动选择）。"""
    if not win_assets or not _can_pick_interactively():
        return None
    _enable_ansi()
    pairs = list(win_assets)
    marked = [False] * len(pairs)
    cursor = 0
    esc = "\x1b"
    try:
        import shutil
        rows = shutil.get_terminal_size((80, 30)).lines
    except Exception:
        rows = 30
    try:
        sys.stdout.write(f"{esc}[?1049h{esc}[?25l")
        sys.stdout.flush()
        while True:
            view = max(1, min(len(pairs), max(3, rows - 4)))
            top = max(0, min(cursor - view // 2, len(pairs) - view))
            out = [f"{esc}[H{esc}[J",
                   "选择要收录的 Windows 资产（空格 勾选，1 个=单选，多个=多选；回车 确认；Esc 取消）\n"]
            for i in range(top, top + view):
                asset, score = pairs[i]
                box = "[⭐]" if marked[i] else "[  ]"
                line = f"{box} [{score}] {asset['name']}"
                if i == cursor:
                    line = f"{esc}[7m{line}{esc}[0m"
                out.append(line + "\n")
            if len(pairs) > view:
                out.append(f"{esc}[90m{top + 1}-{top + view}/{len(pairs)}｜↑/↓ 移动｜PgUp/PgDn 翻页｜a 全选/清空{esc}[0m\n")
            out.append(f"{esc}[90m已选 {sum(marked)} 项｜↑/↓ 移动　空格 勾选　回车 确认（未勾选=第 1 项）　Esc 取消（自动选择）{esc}[0m")
            sys.stdout.write("".join(out))
            sys.stdout.flush()
            key = _read_pick_key()
            if key == "up":
                cursor = (cursor - 1) % len(pairs)
            elif key == "down":
                cursor = (cursor + 1) % len(pairs)
            elif key == "pgup":
                cursor = max(0, cursor - view)
            elif key == "pgdn":
                cursor = min(len(pairs) - 1, cursor + view)
            elif key == "home":
                cursor = 0
            elif key == "end":
                cursor = len(pairs) - 1
            elif key == "space":
                marked[cursor] = not marked[cursor]
                cursor = (cursor + 1) % len(pairs)
            elif key in ("a", "A"):
                all_on = all(marked)
                marked = [not all_on] * len(pairs)
            elif key == "enter":
                picked = [a for (a, _), m in zip(pairs, marked) if m]
                return picked or [pairs[0][0]]
            elif key == "esc":
                return None
    except KeyboardInterrupt:
        return None
    finally:
        try:
            sys.stdout.write(f"{esc}[?25h{esc}[?1049l")
            sys.stdout.flush()
        except Exception:
            pass


def selection_to_arch_sel(picked):
    """把交互选择映射为 (arch_sel, generic_best)；同架构重复取先选者（列表本身按优先级排序）。"""
    arch_sel = {}
    generic = None
    for asset in picked:
        arch = detect_arch(asset["name"]) or "generic"
        if arch == "generic":
            generic = asset
            continue
        if arch in arch_sel:
            print(f"  [提示] 同架构 {arch} 已选 {arch_sel[arch]['name']}，忽略 {asset['name']}")
            continue
        arch_sel[arch] = asset
    if generic and arch_sel:
        for arch in ("64bit", "32bit", "arm64"):
            if arch not in arch_sel:
                arch_sel[arch] = generic
    return arch_sel, generic


def add_manifest(repo_url, app_name=None, more=False):
    """从 GitHub / Gitee 链接添加新 manifest。
    more=True（--more）：启用「主程序 + cudart 运行时」配对合并收录——
    配对架构生成 url/hash 数组（两个 zip 依次解压合并到同一目录）；
    同架构多 CUDA 版本配对取最高（13.3 > 12.4）。无配对时回退常规流程。"""
    platform, owner, repo = parse_repo_url(repo_url)
    if not platform:
        print(f"[错误] 无法解析仓库 URL: {repo_url}")
        return None

    if not app_name:
        app_name = repo.lower()
    manifest_path = BUCKET_DIR / f"{app_name}.json"
    if manifest_path.exists() and "--force-new" not in sys.argv[1:]:
        # 默认合并更新：仓库模式写盘前 merge_existing_manifest 会保留既有
        # bin/shortcuts/extract_dir/notes 等人工字段，仅覆盖 version/url/hash/architecture
        print(f"[提示] manifest 已存在: {manifest_path.name}（将合并更新，人工字段保留；--force-new 可强制全新）")
    elif manifest_path.exists():
        print(f"[提示] --force-new：将覆盖重建 {manifest_path.name}（旧字段不保留）")

    print(f"平台: {platform}")
    print(f"仓库: {owner}/{repo}")
    print(f"应用名: {app_name}")

    dups = find_duplicate_source(owner, repo, exclude_app=app_name)
    if dups:
        print(f"[警告] 同一来源已存在于既有清单: {', '.join(dups)}（可能重复收录或上游改名，请确认）")

    # 获取仓库信息
    try:
        info = get_repo_info(owner, repo, platform)
    except Exception as e:
        print(f"[错误] 获取仓库信息失败: {e}")
        return None

    description = info.get("description") or f"{repo} - from {platform}"
    homepage = info.get("homepage", "") or f"https://{platform}.com/{owner}/{repo}"
    license_info = info.get("license", {})
    if isinstance(license_info, dict):
        license_val = license_info.get("spdx_id", license_info.get("name", "unknown"))
    else:
        license_val = license_info or "unknown"

    print(f"描述: {description}")
    print(f"License: {license_val}")

    # 仓库健康度（archived/fork）：默认警告，--allow-archived 静音
    if "--allow-archived" not in sys.argv[1:]:
        if info.get("archived"):
            print("[警告] 该仓库已归档（archived），上游可能不再维护；确认无碍可加 --allow-archived 静音")
        elif info.get("fork"):
            print("[警告] 该仓库是 fork，非上游主仓；确认无碍可加 --allow-archived 静音")

    # 获取 release（预检：跳过零资产/无 Windows 资产的 release，取最新带 Windows 资产的）
    try:
        rels = fetch_json(f"{api_base(platform)}/{owner}/{repo}/releases?per_page=30")
        # GitHub 已知索引问题：REST releases 列表偶尔漏掉 latest（/releases/latest 与 GraphQL
        # 都能看到，如 VMwareWorkstation 的 26H1）。合并 latest，避免 --add 选到旧版本。
        try:
            _latest = fetch_json(f"{api_base(platform)}/{owner}/{repo}/releases/latest")
            if _latest and _latest.get("id") and all(r.get("id") != _latest.get("id") for r in rels):
                rels = [_latest] + rels
                print(f"[提示] {manifest_path.name}: releases 列表缺少 latest（GitHub 索引问题），已合并 /releases/latest")
        except Exception:
            pass
    except urllib.error.HTTPError as e:
        print(f"[错误] 获取 release 失败 (HTTP {e.code})，将创建无 checkver 的占位 manifest")
        print("  该项目可能没有 Release，需要手动处理。")
        return _write_placeholder_manifest(manifest_path, description, homepage, license_val,
                                           platform, owner, repo)

    if not rels:
        print(f"[提示] {manifest_path.name}: 该项目没有任何 Release，将创建占位 manifest 供手动补充。")
        return _write_placeholder_manifest(manifest_path, description, homepage, license_val,
                                           platform, owner, repo)

    release = pick_effective_release(owner, repo, platform, rels=rels)
    if not release:
        print("\n[跳过] 未找到带 Windows 资产的有效 release：")
        describe_release_candidates(owner, repo, platform, rels=rels)
        return None

    tag = release["tag_name"]
    version = tag.lstrip("v")
    has_v_prefix = tag.startswith("v")
    assets = release.get("assets", [])

    print(f"Tag: {tag} → version: {version}")
    print(f"Assets 数量: {len(assets)}")

    # 筛选 Windows 资产并排序（排除实为 macOS/Linux 的资产：平台清单 + 同名 .dmg 成对）
    foreign = foreign_platform_assets(assets)
    if foreign:
        print(f"[排除] {len(foreign)} 个 macOS/Linux 资产: {', '.join(sorted(foreign))}")
    win_assets = [(a, score_asset(a["name"])) for a in assets
                  if is_windows_asset(a["name"]) and a["name"] not in foreign]
    win_assets.sort(key=lambda x: -x[1])

    if not win_assets:
        print("\n[警告] 未找到 Windows 平台资产。可用资产:")
        for a in assets:
            print(f"  {a['name']}")
        print("\n  请手动处理或等待项目提供 Windows 版本。")
        return None

    print("\nWindows 资产（按优先级）:")
    for a, score in win_assets:
        digest = a.get("digest", "N/A")
        print(f"  [{score}] {a['name']}")
        print(f"       digest: {digest}")
        print(f"       url: {a['browser_download_url']}")

    # 交互选择（★）：本地终端默认开启；CI/管道、--select、--no-pick 时保持自动
    picked_assets = None
    if ("--no-pick" not in sys.argv[1:] and not arg_value("--select")
            and _can_pick_interactively()):
        picked_assets = pick_assets_interactive(win_assets)
        if picked_assets:
            print("  [选择] " + "、".join(a["name"] for a in picked_assets))
        else:
            print("  [取消] 使用默认自动选择（各架构各自最优）")

    # 按架构分组（64bit/32bit/arm64/通用），组内择优（规则①同分取数字最大）
    arch_groups = {"64bit": [], "32bit": [], "arm64": [], "generic": []}
    for a, s in win_assets:
        arch_groups[detect_arch(a["name"]) or "generic"].append(a)

    # 检查是否有提取目录
    # 无法下载检查，先提示
    needs_extract_dir = False  # 默认不设置

    print()

    # 构建 manifest
    manifest = {
        "version": version,
        "description": description,
        "homepage": homepage,
        "license": license_val,
    }

    # 根据平台设置 checkver
    if platform == "gitee":
        manifest["checkver"] = {
            "url": f"https://gitee.com/api/v5/repos/{owner}/{repo}/releases/latest",
            "jsonpath": "$.tag_name",
            "regex": "v([\\d.]+)"
        }
    else:
        manifest["checkver"] = {"github": f"https://github.com/{owner}/{repo}"}

    # 候选架构：专用组优先；缺专用组时用通用组最优兜底（规则②；纯通用项目不做兜底）
    generic_best = pick_asset(arch_groups["generic"]) if arch_groups["generic"] else None
    # 通用组兜底仅限"可安装包"（防把脚本/元数据等兜底进缺失架构）
    if generic_best and _ext_family(generic_best["name"]) not in ("archive", "installer"):
        generic_best = None
    has_special = any(arch_groups[g] for g in ("64bit", "32bit", "arm64"))
    arch_sel = {}
    for arch in ("64bit", "32bit", "arm64"):
        if arch_groups[arch]:
            arch_sel[arch] = pick_asset(arch_groups[arch])
        elif generic_best and has_special:
            arch_sel[arch] = generic_best

    # 交互选择优先：按选中的资产重建 arch_sel（同架构取优先级最高者）
    if picked_assets:
        arch_sel, generic_best = selection_to_arch_sel(picked_assets)
        for arch, a in sorted(arch_sel.items()):
            print(f"  [选择] {arch}: {a['name']}")
    # 未交互选择时才走自动逻辑：通用包得分高于某架构专用包时，通用包优先。
    # 教训：MisterDownloadManager 的 portable.zip（15 分，通用）本应覆盖全部架构，
    # 却因存在 7 分的 -x64.zip 而让 64bit 用了专用包，最终清单把非便携包混进多架构。
    elif generic_best:
        gscore = score_asset(generic_best["name"])
        for arch in list(arch_sel):
            if score_asset(arch_sel[arch]["name"]) < gscore:
                arch_sel[arch] = generic_best

    # 所有架构都指向同一个包时，退化为单架构顶层 url（避免生成三个相同条目的 architecture 块）
    _distinct = {a["browser_download_url"] for a in arch_sel.values()}
    if len(arch_sel) >= 2 and len(_distinct) == 1:
        arch_sel = {"64bit": next(iter(arch_sel.values()))}

    # --more：主程序 + cudart 运行时配对（两个 zip 合并安装；同架构取 CUDA 版本最高）
    runtime_pairs = {}
    if more:
        runtime_pairs = build_runtime_pairs(win_assets)
        if runtime_pairs:
            print("[--more] 检测到 主程序+运行时 配对（两包合并安装）:")
            for arch, p in sorted(runtime_pairs.items()):
                print(f"  {arch}: {p['main']['name']}")
                print(f"         + {p['runtime']['name']}（CUDA {p['cuda_str']}）")
        else:
            print("[--more] 未检测到 主程序+运行时 配对，按常规流程收录")

    if len(arch_sel) >= 2:
        print(f"检测到多架构: {list(arch_sel.keys())}")
        manifest["architecture"] = {}
        au_arch = {}
        for arch, a in sorted(arch_sel.items()):
            pair = runtime_pairs.get(arch)
            if pair:
                main_a, rt_a = pair["main"], pair["runtime"]
                url = [main_a["browser_download_url"], rt_a["browser_download_url"]]
                digest = [main_a.get("digest", ""), rt_a.get("digest", "")]
                print(f"  {arch}: {main_a['name']} + {rt_a['name']}（--more 配对合并）")
            else:
                url = a["browser_download_url"]
                digest = a.get("digest", "")
                print(f"  {arch}: {a['name']}")
            manifest["architecture"][arch] = {"url": url, "hash": digest}
            if pair:
                au_url = [
                    generate_autoupdate_url(pair["main"]["name"], tag, has_v_prefix, platform, owner, repo),
                    # cudart 文件名只含与 tag 解耦的 CUDA 版本：不模板化，保持写死
                    generate_autoupdate_url(pair["runtime"]["name"], tag, has_v_prefix, platform, owner, repo,
                                            replace_in_name=False),
                ]
            else:
                au_url = generate_autoupdate_url(a["name"], tag, has_v_prefix, platform, owner, repo)
            if platform != "gitee":
                au_url = [u.format(owner=owner, repo=repo) for u in au_url] if isinstance(au_url, list) else au_url.format(owner=owner, repo=repo)
            au_arch[arch] = {"url": au_url}

        manifest["autoupdate"] = {"architecture": au_arch}
    else:
        if arch_sel:
            best = list(arch_sel.values())[0]
        elif generic_best:
            best = generic_best
        else:
            best, _ = win_assets[0]
        pair = runtime_pairs.get(list(arch_sel.keys())[0]) if arch_sel else None
        if pair:
            main_a, rt_a = pair["main"], pair["runtime"]
            url = [main_a["browser_download_url"], rt_a["browser_download_url"]]
            digest = [main_a.get("digest", ""), rt_a.get("digest", "")]
            print(f"使用: {main_a['name']} + {rt_a['name']}（--more 配对合并）")
        else:
            url = best["browser_download_url"]
            digest = best.get("digest", "")

        manifest["url"] = url
        manifest["hash"] = digest

        if pair:
            au_url = [
                generate_autoupdate_url(pair["main"]["name"], tag, has_v_prefix, platform, owner, repo),
                # cudart 文件名只含与 tag 解耦的 CUDA 版本：不模板化，保持写死
                generate_autoupdate_url(pair["runtime"]["name"], tag, has_v_prefix, platform, owner, repo,
                                        replace_in_name=False),
            ]
        else:
            au_url = generate_autoupdate_url(best["name"], tag, has_v_prefix, platform, owner, repo)
        if platform != "gitee":
            au_url = [u.format(owner=owner, repo=repo) for u in au_url] if isinstance(au_url, list) else au_url.format(owner=owner, repo=repo)

        manifest["autoupdate"] = {"url": au_url}

        if not pair:
            print(f"使用: {best['name']}")

    # 添加 bin 和 shortcuts（与架构选择保持一致：多架构用 64bit 选定项）
    portable_rename = None
    if arch_sel:
        first_arch = list(arch_sel.keys())[0]
        first_pair = runtime_pairs.get(first_arch)
        best_asset = first_pair["main"] if first_pair else arch_sel[first_arch]
    elif generic_best:
        best_asset = generic_best
    else:
        best_asset, _ = win_assets[0]
    best_name = best_asset["name"]

    if best_name.endswith(".msi"):
        # MSI 手动安装：Scoop 对 .msi 始终先执行 extract_archive（msiexec /a），
        # installer 字段在解包之后才执行，无法阻止。
        # 因此用 pre_install 在解包前从缓存复制 MSI 到 $dir 保存，再 post_install 启动
        # 不设 bin/shortcuts/checkver/autoupdate
        # 注意：Scoop 缓存文件名格式为 {appname}#{version}#{hash}.msi，不是原始文件名
        # 如需恢复 Scoop 默认 MSI 自动解包行为，删除此分支即可
        print("[MSI] 检测到 MSI 安装包，将使用 pre_install 保存 + post_install 启动")
        manifest["pre_install"] = [
            "$appname = Split-Path (Split-Path $dir -Parent) -Leaf",
            "$cachedir = $dir -replace '\\\\apps\\\\.*$', '\\cache'",
            "$msi = Get-ChildItem $cachedir -Filter \"$appname#*.msi\" | Sort-Object LastWriteTime -Descending | Select-Object -First 1",
            "if ($msi) { Copy-Item $msi.FullName \"$dir\\setup.msi\" }"
        ]
        manifest["post_install"] = "Start-Process \"$dir\\setup.msi\""
        if "checkver" in manifest:
            del manifest["checkver"]
        if "autoupdate" in manifest:
            del manifest["autoupdate"]
        manifest["notes"] = "MSI 手动安装包，scoop install 下载后自动启动，用户手动选择安装目录。"
    elif best_name.endswith(".exe"):
        exe_name = best_name
        # 资产名含版本号（如 arke-0.9.1.exe）→ bin/shortcuts 用固定名 + 安装时重命名，
        # 否则 autoupdate 升版后 bin 失配。多架构各自不同资产名时不适用（文件名随架构变化）
        arch_names = {a["name"] for a in arch_sel.values()} if arch_sel else set()
        rename = (_portable_rename_fields(best_name, app_name)
                  if len(arch_names) <= 1 else None)
        if rename:
            portable_rename = rename
            manifest["bin"] = rename[0]
            manifest["shortcuts"] = [[rename[0], repo]]
            print(f"bin: {rename[0]}（{best_name} 含版本号 → 安装时重命名为固定名）")
        else:
            manifest["bin"] = exe_name
            manifest["shortcuts"] = [[exe_name, repo]]
            print(f"bin: {exe_name}")
    elif best_name.endswith(".qlplugin"):
        # .qlplugin 插件：下载后自启动，用户手动确认安装
        manifest["post_install"] = f"Start-Process \"$dir\\{best_name}\""
        print(f"[qlplugin] 将添加 post_install 自启动: {best_name}")
    elif best_name.endswith((".zip", ".7z")):
        exe_name = arg_value("--exe-name")
        if exe_name:
            manifest["bin"] = exe_name
            manifest["shortcuts"] = [[exe_name, arg_value("--shortcut-name") or app_name]]
            # 仓库模式免下载，看不到 zip 结构——扁平化不自动判定（会误伤 src+exe 并列结构），
            # 仅显式 --flatten（带 exe 守卫）或 --unzip（无条件解压拍平）才附加；
            # --unzip 优先：不检测 exe，内部层级保留（kvmem-*/bin/xxx.exe → $dir/bin/xxx.exe）
            if "--unzip" in sys.argv[1:] and "pre_install" not in manifest:
                manifest["pre_install"] = [UNZIP_PRE_INSTALL]
                print(f"[提示] {manifest_path.name}: --exe-name {exe_name}：已写入 bin/shortcuts，并（--unzip）附加无条件解压拍平 "
                      f"pre_install（不检测 exe，内部层级保留；bin 需子路径时写 bin\\{exe_name}）")
            elif "--flatten" in sys.argv[1:] and "pre_install" not in manifest:
                manifest["pre_install"] = [FLATTEN_PRE_INSTALL]
                print(f"[提示] {manifest_path.name}: --exe-name {exe_name}：已写入 bin/shortcuts，并（--flatten）附加扁平化 pre_install")
            elif "pre_install" in manifest:
                print(f"[提示] {manifest_path.name}: --exe-name {exe_name}：已写入 bin/shortcuts（已有 pre_install，未追加扁平化）")
            else:
                print(f"[提示] {manifest_path.name}: --exe-name {exe_name}：已写入 bin/shortcuts。"
                      f"zip 结构未下载确认，未自动扁平化——确认是单层打包目录时可加 --flatten 重跑")
        else:
            manifest["notes"] = "请手动添加 bin 和 shortcuts，或运行脚本后补充。"
            print(f"[提示] {manifest_path.name}: zip/7z 格式无法自动推测 exe 名，请手动添加 bin/shortcuts 或加 --exe-name")

    # 写盘前合并保留既有人工字段（--add 重跑不冲掉 bin/shortcuts/pre_install 等；
    # --force-new 完全重建，不保留旧字段）
    if "--force-new" not in sys.argv[1:]:
        kept = merge_existing_manifest(manifest_path, manifest)
        if kept:
            print(f"[提示] 目标 {manifest_path.name} 已存在，已合并保留: {', '.join(kept)}")

    # 便携 exe 重命名脚本：非 --dl 直接写入；--dl 交给探测结束后的判定
    # （预先写入会命中 finalize 的 "pre_install 已存在" 分支，阻塞 NSIS 解包逻辑）
    if portable_rename:
        if "--dl" not in sys.argv[1:]:
            if ("pre_install" not in manifest
                    or _is_portable_rename_script(manifest.get("pre_install"))):
                manifest["pre_install"] = [portable_rename[1]]
        elif _is_portable_rename_script(manifest.get("pre_install")):
            manifest.pop("pre_install", None)  # 上次 --add 生成的旧脚本，清掉防干扰本次探测

    # 写入 manifest
    manifest_path_str = str(manifest_path)
    with open(manifest_path_str, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4, ensure_ascii=False)
        f.write("\n")

    print(f"\n[成功] manifest 已创建: {manifest_path_str}")
    print(f"  安装命令: scoop install {app_name}")
    print(f"\n  下一步：")
    if best_name.endswith((".zip", ".7z")):
        print(f"  1. 下载并查看 zip 内部结构: curl -L -o _temp.zip \"{best_asset['browser_download_url']}\" && 7z l _temp.zip | head -30")
        if "--more" in sys.argv[1:] and runtime_pairs:
            print(f"     （--more 配对包共 {len(runtime_pairs)} 个架构，各架构下载 2 个 zip 合并安装）")
        print(f"  2. 确认主 exe 名，添加到 manifest 的 bin 和 shortcuts 字段")
        print(f"  3. 如有顶层目录，添加 extract_dir 字段")
    print(f"  4. 验证: python3 -m json.tool {manifest_path_str}")
    print(f"  5. 安装测试: scoop install {app_name}")
    print(f"  6. git add . && git commit -m '添加 {app_name}' && git push")

    # --dl：生成后必须下载探测，自动补全 bin/shortcuts/extract_dir（复用 --fill-bin 引擎）。
    # 铁律：--dl 就是必须下载——清空既有 hash（GitHub API digest）强制实测下载重算；
    #  zip/7z → fill-bin 引擎（列 exe 选主程序）；
    #  exe（portable/setup 统一）→ finalize 引擎：Inno/NSIS 检测 + 解包探测内部主程序 + pre_install；
    #  msi → 实测下载回填 hash（安装行为由 MSI 分支 pre/post_install 承担）
    if "--dl" in sys.argv[1:]:
        if best_name.endswith((".zip", ".7z")):
            print("\n[--dl] 生成完毕，开始下载探测补全（zip 结构 → bin/shortcuts/extract_dir）…")
            fill_bin_manifest(manifest_path, BUCKET_DIR, app_name, select=arg_value("--select"))
        else:
            saved_bin, saved_sc = manifest.get("bin"), manifest.get("shortcuts")
            # 强制实测下载：清空 API digest，finalize 将真实下载并在探测后回填实测 hash
            manifest.pop("bin", None)
            manifest.pop("shortcuts", None)
            manifest.pop("hash", None)
            for _blk in (manifest.get("architecture") or {}).values():
                if isinstance(_blk, dict):
                    _blk.pop("hash", None)
            print("\n[--dl] 强制下载并探测（Inno/NSIS 检测 → 内部主程序 bin/shortcuts + pre_install，hash 实测）…")
            try:
                finalize_direct_manifest(manifest, BUCKET_DIR, app_name)
            finally:
                changed = False
                if manifest.pop("_bin_skipped", None):
                    print("[跳过] 0：不建立 bin/shortcuts（不恢复原占位 bin）")
                elif portable_rename and manifest.get("bin") == portable_rename[0]:
                    # 便携 exe（Inno/NSIS 均未命中）：bin 已是固定名，补安装时重命名脚本
                    if "pre_install" not in manifest:
                        manifest["pre_install"] = [portable_rename[1]]
                        changed = True
                        print(f"[便携] bin 固定为 {portable_rename[0]}，已追加重命名 pre_install（升版后 bin 不失配）")
                elif not manifest.get("bin") and saved_bin:
                    manifest["bin"] = saved_bin
                    manifest["shortcuts"] = saved_sc
                    if portable_rename and "pre_install" not in manifest:
                        manifest["pre_install"] = [portable_rename[1]]
                    changed = True
                    print(f"[恢复] 解包探测未产出主程序，保留原 bin: {saved_bin}")
                if changed:
                    with open(manifest_path_str, "w", encoding="utf-8") as f:
                        json.dump(manifest, f, indent=4, ensure_ascii=False)
                        f.write("\n")

    return manifest_path_str


def _version_vars(version):
    """对齐 Scoop v0.6.0 `Get-VersionSubstitution`（lib/autoupdate.ps1）的变量集合。

    Scoop 原生支持这些模板变量，但安装时只做字面量读取——必须在 autoupdate
    写回清单前就替换掉，否则畸形 URL 会被写进清单并导致 hash 校验失败
    （教训：winsdk 的 `$majorVersion.$minorVersion` 未被替换，aka.ms 返回 HTML）。
    """
    first = version.split("-")[0]
    last = version.split("-")[-1]
    parts = first.split(".")

    def part(idx):
        return parts[idx] if idx < len(parts) else ""

    table = {
        "$version": version,
        "$dotVersion": re.sub(r"[._-]", ".", version),
        "$underscoreVersion": re.sub(r"[._-]", "_", version),
        "$dashVersion": re.sub(r"[._-]", "-", version),
        "$cleanVersion": re.sub(r"[._-]", "", version),
        "$majorVersion": part(0),
        "$minorVersion": part(1),
        "$patchVersion": part(2),
        "$buildVersion": part(3),
        "$preReleaseVersion": last,
    }
    m = re.match(r"(\d+\.\d+(?:\.\d+)?)(.*)", version)
    if m:
        table["$matchHead"] = m.group(1)
        table["$matchTail"] = m.group(2)
    return table


def substitute_version(value, version, extra=None):
    """递归替换结构中的 Scoop 版本变量（$version / $majorVersion / $underscoreVersion 等）。

    与 Scoop 一致：按变量名长度降序替换，避免短变量抢先匹配；值为空时替换为空串。
    `extra` 可传入 checkver 命名捕获组（如 {"$matchFoo": "..."}）。
    """
    if isinstance(value, str):
        table = _version_vars(version)
        if extra:
            table.update(extra)
        for key in sorted(table, key=len, reverse=True):
            rep = table[key]
            value = value.replace(key, "" if rep is None else str(rep))
        return value
    if isinstance(value, list):
        return [substitute_version(v, version, extra) for v in value]
    if isinstance(value, dict):
        return {k: substitute_version(v, version, extra) for k, v in value.items()}
    return value


def _looks_like_html(path, n=64):
    """下载内容是否为 HTML 错误页（aka.ms 等对无效/未展开的 URL 返回 <!doctype html>）。"""
    try:
        with open(path, "rb") as f:
            head = f.read(n).lstrip().lower()
    except OSError:
        return False
    return head.startswith(b"<!doctype") or head.startswith(b"<html")


def _update_pair_block(blk, tmpl, old_url, version, assets, label=""):
    """逐项更新"配对资产"（--more 生成）的数组型 url/hash，返回命中项数。

    数组顺序= [主程序, cudart 运行时]。逐项：$version 模板替换 → match_asset →
    回写同下标的 url/hash。cudart 名称不含版本号（CUDA 版本段写死），强制精确匹配，
    禁用 match_asset 的 _norm_base 归一，防止上游停发某个 CUDA 版本时跨版本误配。
    配对清单的构建号内嵌在 tag（=$version）里，同版本内无 +N 漂移，故不做 drift 处理。"""
    tlist = substitute_version(tmpl if isinstance(tmpl, list) else old_url, version)
    urls = list(blk["url"])
    hashes = list(blk["hash"]) if isinstance(blk.get("hash"), list) else [""] * len(urls)
    n = 0
    for i, t in enumerate(tlist):
        if i >= len(urls):
            break
        a = match_asset(t, assets)
        tmpl_i = tmpl[i] if isinstance(tmpl, list) and i < len(tmpl) else ""
        if a and "$version" not in (tmpl_i or "") and a["name"] != url_filename_clean(t):
            a = None  # cudart 项：只认精确同名
        if a:
            urls[i] = _with_fragment(a.get("browser_download_url") or t, t)
            hashes[i] = a.get("digest", "")
            n += 1
        else:
            print(f"      [警告] {label + ': ' if label else ''}配对项 {i} 未匹配，保留旧值")
    if n:
        blk["url"] = urls
        blk["hash"] = hashes
    return n


def sync_autoupdate_fields(au_block, target, version):
    """把 autoupdate 块内除 url/hash/architecture/note 外的模板字段
    （如 bin、shortcuts、extract_dir）替换 $version 后写回主清单对应位置，
    与 scoop 官方 autoupdate 行为保持一致：仅同步主清单中已存在的字段；
    note 在 scoop 中是特殊追加语义，不在此同步。"""
    changed = []
    for key in au_block:
        if key in ("url", "hash", "architecture", "note"):
            continue
        if key not in target:
            continue  # 与 scoop 一致：主清单没有该字段则不同步
        new_val = substitute_version(au_block[key], version)
        if target[key] != new_val:
            target[key] = new_val
            changed.append(key)
    return changed


def _url_platform(url):
    """从清单 url 推断目标平台（多平台仓库用）：优先 mac/linux 特征，其次 windows；无特征返回 None。"""
    if isinstance(url, list):
        url = " ".join(str(x) for x in url)
    u = str(url or "").lower()
    if any(k in u for k in ("macos", "darwin", "osx", "-mac", "mac-")) and "macbook" not in u:
        return "mac"
    if any(k in u for k in ("linux", "ubuntu", "debian")):
        return "linux"
    if any(k in u for k in ("windows", "win-x64", "win-x86", "win64", "win32", "-win")):
        return "windows"
    return None


def _platform_tag_passes(tag, platform):
    """release tag 是否属于 target 平台（排除明显的外平台词）。"""
    if platform is None:
        return True
    t = str(tag or "").lower()
    foreign = {
        "windows": ("macos", "darwin", "osx", "linux", "ubuntu"),
        "mac": ("windows", "win-x64", "win-x86", "win32", "win64", "linux", "ubuntu"),
        "linux": ("windows", "win-x64", "win-x86", "win32", "win64", "macos", "darwin", "osx"),
    }
    return not any(f in t for f in foreign[platform])


def sync_bin_version(manifest, old_version, new_version):
    """版本升级时，把 bin/shortcuts/pre_install 等字段中出现的旧版本号子串更正为新版本号。

    背景：安装包/主程序文件名常含版本号（如 Finch-1.6.3-setup-x64.exe），autoupdate
    只更新 version/url/hash，bin 若硬编码版本号会在升级后失配（启动器找不到文件）。
    这里做精确子串替换：old_version → new_version（固定名如 Finch.exe 无版本号则零影响）。
    """
    if not old_version or old_version == new_version:
        return []
    changed = []

    def walk(o):
        if isinstance(o, str):
            return o.replace(old_version, new_version)
        if isinstance(o, list):
            return [walk(x) for x in o]
        return o

    for key in ("bin", "shortcuts", "extract_dir", "installer", "pre_install", "post_install"):
        if key not in manifest:
            continue
        before = json.dumps(manifest[key], ensure_ascii=False)
        manifest[key] = walk(manifest[key])
        if json.dumps(manifest[key], ensure_ascii=False) != before:
            changed.append(key)
    return changed


def _update_by_regex(manifest, cv, manifest_path, dry_run):
    """"文本正则" checkver：抓页面/接口 → 正则取版本 → 下载（`$version` 模板或静态直链）→ 写回。

    适用于上游安装包不在 GitHub Release 的场景（Release 无资产/全 prerelease），
    仅用接口或页面取版本；静态直链（模板无 `$version`，如 .../dsh-latest-windows-x64.exe）
    时 URL 原样下载、重算 hash，内容未变则不提升版本（防"幽灵更新"）。"""
    try:
        page = fetch_text(cv["url"], headers=PAGE_UA)
        rm = re.search(cv["regex"], page)
    except Exception as e:
        print(f"  [错误] {manifest_path.name}: checkver 页面抓取失败: {e}")
        return None
    if not rm:
        print(f"  [跳过] {manifest_path.name}: checkver 正则 {cv['regex']} 未匹配")
        return None
    latest_version = rm.group(1) if rm.groups() else rm.group(0)
    current_version = manifest["version"]
    if latest_version == current_version:
        return None
    print(f"  {manifest_path.name}: {current_version} → {latest_version}")
    if dry_run:
        return {"manifest": manifest_path.name, "old": current_version, "new": latest_version}
    au = manifest.get("autoupdate", {})
    tpl = au.get("url", manifest.get("url", ""))
    if not isinstance(tpl, str) or not tpl:
        print(f"  [警告] {manifest_path.name}: autoupdate 模板缺失/异常，跳过")
        return None
    static = "$version" not in tpl
    new_url = tpl if static else substitute_version(tpl, latest_version)
    tmp = manifest_path.parent / f".{manifest_path.stem}_dl.tmp"
    try:
        print(f"  [下载] {new_url.split('#')[0]}" + ("（静态 latest 直链）" if static else ""))
        download_to(new_url, tmp)
        if _looks_like_html(tmp):
            raise RuntimeError("下载内容是 HTML 页面（URL 模板可能未展开或地址无效）")
        size = tmp.stat().st_size
        digest = sha256_hex(tmp)
        tmp.unlink(missing_ok=True)
        print(f"  [下载完成] {size / 1048576:.1f}MB  sha256:{digest[:16]}...")
    except Exception as e:
        tmp.unlink(missing_ok=True)
        print(f"  [错误] {manifest_path.name}: 下载失败 {e}")
        return None
    if static:
        old = str(manifest.get("hash", "")).lower()
        if old.startswith("sha256:"):
            old = old[7:]
        if digest.lower() == old:
            if (manifest.get("checkver") or {}).get("hash_unchanged_bump"):
                print(f"  [提示] {manifest_path.name}: 内容未变（sha256 相同），但按 hash_unchanged_bump 提升版本：{current_version} → {latest_version}")
            else:
                print(f"  [跳过] {manifest_path.name}: 内容未变（sha256 相同），版本不提升：{current_version} → {latest_version}")
                return None
    manifest["url"] = new_url
    manifest["hash"] = "sha256:" + digest
    chg = sync_autoupdate_fields(au, manifest, latest_version)
    if chg:
        print(f"    同步字段: {', '.join(chg)}")
    chg2 = sync_bin_version(manifest, current_version, latest_version)
    if chg2:
        print(f"    版本化字段更正: {', '.join(chg2)} ({current_version} → {latest_version})")
    manifest["version"] = latest_version
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4, ensure_ascii=False)
        f.write("\n")
    return {"manifest": manifest_path.name, "old": current_version, "new": latest_version}


def _update_by_script(manifest, cv, manifest_path, dry_run):
    """"脚本" checkver（Scoop 原生 `checkver.script` 语义）：运行脚本，stdout 即版本
    （提供 `regex` 时从输出中提取捕获组）。版本变化 → 用 autoupdate 模板下载重算 hash。

    典型用途：上游只给下载 API（302 到最新安装包），版本号需从 302 的 `Location` 解析
    （如 uuyc：`curl -sI <api>` 取 location 里的 `UURemote_Setup_<ver>....exe`）。"""
    import subprocess
    script = cv["script"]
    if isinstance(script, list):
        script = "\n".join(script)
    current_version = manifest["version"]
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            capture_output=True, text=True, timeout=120)
    except Exception as e:
        print(f"  [跳过] {manifest_path.name}: checkver.script 执行失败: {e}")
        return None
    out = (r.stdout or "").strip()
    if not out:
        err = (r.stderr or "").strip()
        print(f"  [跳过] {manifest_path.name}: checkver.script 无输出" + (f"（stderr: {err[:120]}）" if err else ""))
        return None
    rx = cv.get("regex")
    if rx:
        m = re.search(rx, out, re.M)
        if not m:
            print(f"  [跳过] {manifest_path.name}: checkver 正则 {rx} 未匹配脚本输出")
            return None
        latest_version = m.group(1) if m.groups() else m.group(0)
    else:
        latest_version = out.splitlines()[-1].strip()
    if latest_version == current_version:
        return None
    print(f"  {manifest_path.name}: {current_version} → {latest_version}")
    if dry_run:
        return {"manifest": manifest_path.name, "old": current_version, "new": latest_version}
    au = manifest.get("autoupdate", {})
    tpl = au.get("url", manifest.get("url", ""))
    if not isinstance(tpl, str) or not tpl:
        print(f"  [警告] {manifest_path.name}: autoupdate 模板缺失/异常，跳过")
        return None
    static = "$version" not in tpl
    new_url = tpl if static else substitute_version(tpl, latest_version)
    tmp = manifest_path.parent / f".{manifest_path.stem}_dl.tmp"
    try:
        print(f"  [下载] {new_url.split('#')[0]}" + ("（静态直链）" if static else ""))
        download_to(new_url, tmp)
        if _looks_like_html(tmp):
            raise RuntimeError("下载内容是 HTML 页面（URL 模板可能未展开或地址无效）")
        size = tmp.stat().st_size
        digest = sha256_hex(tmp)
        tmp.unlink(missing_ok=True)
        print(f"  [下载完成] {size / 1048576:.1f}MB  sha256:{digest[:16]}...")
    except Exception as e:
        tmp.unlink(missing_ok=True)
        print(f"  [错误] {manifest_path.name}: 下载失败 {e}")
        return None
    if static:
        old = str(manifest.get("hash", "")).lower()
        if old.startswith("sha256:"):
            old = old[7:]
        if digest.lower() == old:
            if (manifest.get("checkver") or {}).get("hash_unchanged_bump"):
                print(f"  [提示] {manifest_path.name}: 内容未变（sha256 相同），但按 hash_unchanged_bump 提升版本：{current_version} → {latest_version}")
            else:
                print(f"  [跳过] {manifest_path.name}: 内容未变（sha256 相同），版本不提升：{current_version} → {latest_version}")
                return None
    manifest["url"] = new_url
    manifest["hash"] = "sha256:" + digest
    chg = sync_autoupdate_fields(au, manifest, latest_version)
    if chg:
        print(f"    同步字段: {', '.join(chg)}")
    chg2 = sync_bin_version(manifest, current_version, latest_version)
    if chg2:
        print(f"    版本化字段更正: {', '.join(chg2)} ({current_version} → {latest_version})")
    manifest["version"] = latest_version
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4, ensure_ascii=False)
        f.write("\n")
    return {"manifest": manifest_path.name, "old": current_version, "new": latest_version}


def update_manifest(manifest_path, dry_run=False):
    """更新单个 manifest"""
    with open(manifest_path, "r", encoding="utf-8-sig") as f:
        manifest = json.load(f)

    if "checkver" not in manifest:
        return None

    cv = manifest["checkver"]
    github_url = cv.get("github")
    custom_url = cv.get("url", "")
    platform = "github"

    # checkver.script（Scoop 原生语义）：运行脚本取版本，例如从下载 API 的 302 Location 解析
    if cv.get("script"):
        return _update_by_script(manifest, cv, manifest_path, dry_run)

    # 显式 url+regex 的"文本正则 checkver"优先（含指向 GitHub API 的端点）：上游安装包常不在
    # GitHub Release（无资产/全 prerelease），只能用接口/页面取版本（如 dsh：包在
    # download.deepseek.com，版本取自 deepseek-harness 的 release tag）。
    if custom_url and cv.get("regex") and not github_url:
        return _update_by_regex(manifest, cv, manifest_path, dry_run)

    if github_url:
        m = re.match(r"https?://github\.com/([^/]+)/([^/]+)", github_url)
    elif "api.github.com/repos" in custom_url or "github.com" in custom_url:
        m = re.match(r"https?://(?:api\.)?github\.com/repos/([^/]+)/([^/]+)", custom_url)
    elif "gitee.com/api" in custom_url or "gitee.com" in custom_url:
        m = re.match(r"https?://gitee\.com/api/v5/repos/([^/]+)/([^/]+)", custom_url)
        if m:
            platform = "gitee"
    else:
        print(f"  [跳过] {manifest_path.name}: 无法识别的 checkver")
        return None

    if not m:
        print(f"  [跳过] {manifest_path.name}: 无法解析 repo 地址")
        return None
    owner, repo = m.group(1), m.group(2)

    current_version = manifest["version"]

    # 可选 tag_regex：按 tag 形态在 releases 列表里选 release（可含 prerelease；正则带捕获组时版本取该组）。
    # 用于"tag 命名特殊 / 要跟 beta / 多产品共仓"的清单——仍走 GitHub 分支，
    # 保留 API digest 免下载与资产匹配（不必退到"文本正则分支"去下载算 hash）。
    tag_rx = cv.get("tag_regex")
    if tag_rx:
        try:
            rels = fetch_json(f"{api_base(platform)}/{owner}/{repo}/releases?per_page=30")
        except Exception as e:
            print(f"  [错误] {manifest_path.name}: {e}")
            return None
        cands = [r for r in rels
                 if not r.get("draft")
                 and not str(r.get("tag_name", "")).startswith("untagged-")
                 and re.search(tag_rx, str(r.get("tag_name", "")))]
        if not cands:
            print(f"  [跳过] {manifest_path.name}: 近期没有匹配 tag_regex 的 release")
            return None
        release = cands[0]
        # 资产守卫（与 GitHub 常规分支一致）：最新匹配 tag 若无 Windows 资产（如空 release），
        # 回退到下一个"匹配 tag 且有 Windows 资产"的 release；仍无则跳过不更新。
        if not _release_has_windows_asset(release):
            print(f"  [资产] 最新 {release.get('tag_name')} 无可下载 Windows 资产，回退查找…")
            release = next((r for r in cands if _release_has_windows_asset(r)), None)
            if not release:
                print(f"  [跳过] {manifest_path.name}: 匹配 tag_regex 的 release 均无 Windows 资产")
                return None
    else:
        try:
            release = get_latest_release(owner, repo, platform)
        except urllib.error.HTTPError as e:
            print(f"  [HTTP {e.code}] {manifest_path.name}: {owner}/{repo}")
            return None
        except Exception as e:
            print(f"  [错误] {manifest_path.name}: {e}")
            return None

        # 多平台仓库过滤：最新 release 若与清单平台不符（如 qingjian 的 macos tag），
        # 遍历 releases 列表找一个平台匹配的（非 draft、非 untagged）
        want_platform = _url_platform(manifest.get("url", ""))
        if want_platform and not _platform_tag_passes(release.get("tag_name", ""), want_platform):
            print(f"  [平台] 最新 {release.get('tag_name')} 与清单平台({want_platform})不符，查找匹配 release…")
            try:
                rels = fetch_json(f"{api_base(platform)}/{owner}/{repo}/releases?per_page=20")
                release = next((r for r in rels
                                if not r.get("draft")
                                and not str(r.get("tag_name", "")).startswith("untagged-")
                                and _platform_tag_passes(r.get("tag_name", ""), want_platform)), None)
            except Exception as e:
                print(f"  [错误] {manifest_path.name}: {e}")
                return None
            if not release:
                print(f"  [跳过] {manifest_path.name}: 上游近期没有 {want_platform} 平台 release")
                return None

        # 加固：latest release 若无可用 Windows 资产（如零资产的空 release / monorepo 子包
        # 噪音 tag），回退到最近的带 Windows 资产的 release；仍无则跳过不更新。
        if not _release_has_windows_asset(release):
            print(f"  [资产] 最新 {release.get('tag_name')} 无可下载 Windows 资产，回退查找…")
            release = pick_effective_release(owner, repo, platform, want_platform=want_platform)
            if not release:
                print(f"  [跳过] {manifest_path.name}: 上游近期没有带 Windows 资产的 release")
                return None

    latest_tag = release["tag_name"]
    # 剥离平台前缀（windows-v0.1.0 / macos-v1.2 等），与清单 version 对齐；
    # tag_regex 带捕获组时以该组为版本（如 ^aivault-v([\d.]+)$ → 0.3.0）
    if tag_rx:
        _rm = re.search(tag_rx, latest_tag)
        latest_version = _rm.group(1) if _rm and _rm.groups() else _ver_of_tag(latest_tag)
    else:
        latest_version = _ver_of_tag(latest_tag)

    # 兼容"tag 带后缀而清单 version 只写主版本"的项目（如 v0.6.8-experimental.1 vs 0.6.8）：
    # 视为同一版本，不触发伪更新（仅当后缀不同时）
    if latest_version.startswith(current_version + "-"):
        return None
    if latest_version == current_version:
        # 版本未变：URL 构建号漂移（Cinetry_0.8.4+47 → +48）与资产重传（digest 变化）均自愈
        assets_now = release.get("assets", [])
        healed = False
        if assets_now and heal_url_drift(manifest, assets_now):
            _u = manifest.get("url") or ""
            _u = _u[0] if isinstance(_u, list) else _u
            print(f"  {manifest_path.name}: 版本未变，URL 构建号漂移已自愈 → {_u.split('/')[-1]}")
            healed = True
        hch = heal_hash_drift(manifest, assets_now) if assets_now else []
        if hch:
            print(f"  {manifest_path.name}: 版本未变，hash 已按 API digest 自愈（{', '.join(hch)}）")
            healed = True
        if healed:
            with open(manifest_path, "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=4, ensure_ascii=False)
                f.write("\n")
            return {"manifest": manifest_path.name, "old": current_version,
                    "new": latest_version, "drift": True}
        return None
    print(f"  {manifest_path.name}: {current_version} → {latest_version}")

    assets = release.get("assets", [])

    if dry_run:
        return {"manifest": manifest_path.name, "old": current_version, "new": latest_version}

    au = manifest.get("autoupdate", {})

    if "architecture" in manifest:
        to_del = []
        matched_any = False
        for arch in manifest["architecture"]:
            old_url = manifest["architecture"][arch]["url"]
            # 配对资产（--more）：url/hash 为数组，逐项更新后跳过下方标量逻辑
            if isinstance(old_url, list):
                blk = manifest["architecture"][arch]
                au_t = au.get("architecture", {}).get(arch, {}).get("url", old_url)
                if _update_pair_block(blk, au_t, old_url, latest_version, assets, manifest_path.name):
                    matched_any = True
                    print(f"    {arch}: 配对资产 {len(blk['url'])} 项已更新")
                else:
                    print(f"    [警告] {manifest_path.name}: 配对资产未匹配（架构 {arch}），标记待删")
                    to_del.append(arch)
                continue
            au_arch = au.get("architecture", {}).get(arch, {})
            au_url_template = au_arch.get("url", old_url)
            new_url = resolve_autoupdate_url(au_url_template, latest_version)
            asset = match_asset(new_url, assets)
            if asset:
                matched_any = True
                digest = asset.get("digest", "")
                real = _with_fragment(asset.get("browser_download_url") or new_url, old_url)
                manifest["architecture"][arch]["url"] = real
                manifest["architecture"][arch]["hash"] = digest
                drift = handle_build_drift(manifest, asset, new_url, arch=arch)
                if drift == "refresh":
                    print(f"    {arch}: {digest[:16]}... [+构建号: autoupdate 模板已刷新为新构建号，保留模板]")
                elif drift == "removed":
                    print(f"    {arch}: {digest[:16]}... [+构建号漂移: 已回写真实资产并移除该架构 autoupdate 模板]")
                else:
                    print(f"    {arch}: {digest[:16]}...")
            else:
                new_url2 = resolve_autoupdate_url(old_url, latest_version)
                asset2 = match_asset(new_url2, assets)
                if asset2:
                    matched_any = True
                    digest2 = asset2.get("digest", "")
                    real2 = _with_fragment(asset2.get("browser_download_url") or new_url2, old_url)
                    manifest["architecture"][arch]["url"] = real2
                    manifest["architecture"][arch]["hash"] = digest2
                    drift2 = handle_build_drift(manifest, asset2, new_url2, arch=arch)
                    if drift2 == "refresh":
                        print(f"    {arch}: {digest2[:16]}... (fallback, +构建号: autoupdate 模板已刷新，保留模板)")
                    elif drift2 == "removed":
                        print(f"    {arch}: {digest2[:16]}... (fallback, +构建号漂移: 已回写真实资产并移除该架构 autoupdate 模板)")
                    else:
                        print(f"    {arch}: {digest2[:16]}... (fallback)")
                else:
                    # 第三重：前缀重选（该架构，同单资产路径——资产名含每版变化的非数字标记）
                    cur_name = url_filename_clean(old_url)
                    asset3 = repick_by_prefix(cur_name, assets)
                    if asset3:
                        matched_any = True
                        digest3 = asset3.get("digest", "")
                        real3 = _with_fragment(asset3.get("browser_download_url") or new_url, old_url)
                        manifest["architecture"][arch]["url"] = real3
                        manifest["architecture"][arch]["hash"] = digest3
                        rf = refresh_filename_in_template(manifest, cur_name, asset3["name"])
                        print(f"    {arch}: {digest3[:16]}... [前缀重选: {asset3['name']}"
                              + ("，autoupdate 模板文件名已刷新]" if rf else "]"))
                    else:
                        # 第四重：后缀骨架重选（上游调整产品前缀段，如 cherry 2.1.6 去 -CN）
                        asset4 = repick_by_suffix(cur_name, assets)
                        if asset4:
                            matched_any = True
                            digest4 = asset4.get("digest", "")
                            real4 = _with_fragment(asset4.get("browser_download_url") or new_url, old_url)
                            manifest["architecture"][arch]["url"] = real4
                            manifest["architecture"][arch]["hash"] = digest4
                            rf4 = refresh_filename_in_template(manifest, cur_name, asset4["name"])
                            print(f"    {arch}: {digest4[:16]}... [后缀重选: {asset4['name']}"
                                  + ("，autoupdate 模板文件名已刷新]" if rf4 else "]"))
                        else:
                            print(f"    [警告] {manifest_path.name}: {arch} 架构无法匹配，标记待删")
                            to_del.append(arch)
        # 资产守卫：所有架构都未匹配到任何资产 → 视为无效更新，跳过不写入。
        # 防止上游噪音 tag（无资产）触发下方"规则③ 删架构"把整个清单改坏。
        if not matched_any:
            print(f"  [跳过] {manifest_path.name}: {latest_tag} 无任何架构可匹配的资产，跳过不写入（资产守卫）")
            return None
        # 规则③：上游缺失该架构资产 → 删除该架构块（该架构用户自动回退 64bit/通用包）
        for arch in to_del:
            print(f"    [删除架构] {arch}: 上游缺少该架构资产（规则③）")
            del manifest["architecture"][arch]
            if isinstance(au.get("architecture"), dict):
                au["architecture"].pop(arch, None)
        if not manifest["architecture"]:
            del manifest["architecture"]
            print(f"    [提示] {manifest_path.name}: architecture 块已清空，已整体移除")

        # 同步 autoupdate 模板字段（bin/shortcuts/extract_dir 等）到各架构块，
        # 与 scoop 官方 autoupdate 的 arch_specific 行为一致
        for arch in manifest.get("architecture", {}):
            au_arch_block = au.get("architecture", {}).get(arch, {})
            chg = sync_autoupdate_fields(au_arch_block, manifest["architecture"][arch], latest_version)
            if chg:
                print(f"    {arch} 同步: {', '.join(chg)}")
    else:
        old_url = manifest["url"]
        # 配对资产（--more，单架构）：顶层 url/hash 为数组，逐项更新后跳过标量逻辑
        if isinstance(old_url, list):
            au_t = au.get("url", old_url)
            if not _update_pair_block(manifest, au_t, old_url, latest_version, assets, manifest_path.name):
                print(f"    [警告] {manifest_path.name}: 配对资产未匹配")
                return None
            print(f"    配对资产 {len(manifest['url'])} 项已更新")
            chg = sync_autoupdate_fields(au, manifest, latest_version)
            if chg:
                print(f"    同步字段: {', '.join(chg)}")
        else:
            au_url_template = au.get("url", old_url)
            new_url = resolve_autoupdate_url(au_url_template, latest_version)
            asset = match_asset(new_url, assets)
            if asset:
                digest = asset.get("digest", "")
                real = _with_fragment(asset.get("browser_download_url") or new_url, old_url)
                manifest["url"] = real
                manifest["hash"] = digest
                drift = handle_build_drift(manifest, asset, new_url)
                if drift == "refresh":
                    print(f"    hash: {digest[:16]}... [+构建号: autoupdate 模板已刷新为新构建号，保留模板]")
                elif drift == "removed":
                    print(f"    hash: {digest[:16]}... [+构建号漂移: 已回写真实资产 {asset['name']} 并移除 autoupdate 模板]")
                else:
                    print(f"    hash: {digest[:16]}...")
            else:
                new_url2 = resolve_autoupdate_url(old_url, latest_version)
                asset2 = match_asset(new_url2, assets)
                if asset2:
                    digest2 = asset2.get("digest", "")
                    real2 = _with_fragment(asset2.get("browser_download_url") or new_url2, old_url)
                    manifest["url"] = real2
                    manifest["hash"] = digest2
                    drift2 = handle_build_drift(manifest, asset2, new_url2)
                    if drift2 == "refresh":
                        print(f"    hash: {digest2[:16]}... (fallback, +构建号: autoupdate 模板已刷新，保留模板)")
                    elif drift2 == "removed":
                        print(f"    hash: {digest2[:16]}... (fallback, +构建号漂移: 已回写真实资产 {asset2['name']} 并移除 autoupdate 模板)")
                    else:
                        print(f"    hash: {digest2[:16]}... (fallback)")
                else:
                    # 第三重：前缀重选（资产名含每版变化的非数字标记，如构建 sha：ui-938c2f1→ui-ae48ec0）
                    cur_name = url_filename_clean(old_url)
                    asset3 = repick_by_prefix(cur_name, assets)
                    if asset3:
                        digest3 = asset3.get("digest", "")
                        real3 = _with_fragment(asset3.get("browser_download_url") or new_url, old_url)
                        manifest["url"] = real3
                        manifest["hash"] = digest3
                        rf = refresh_filename_in_template(manifest, cur_name, asset3["name"])
                        print(f"    hash: {digest3[:16]}... [前缀重选: {asset3['name']}"
                              + ("，autoupdate 模板文件名已刷新]" if rf else "]"))
                    else:
                        # 第四重：后缀骨架重选（上游调整产品前缀段）
                        asset4 = repick_by_suffix(cur_name, assets)
                        if asset4:
                            digest4 = asset4.get("digest", "")
                            real4 = _with_fragment(asset4.get("browser_download_url") or new_url, old_url)
                            manifest["url"] = real4
                            manifest["hash"] = digest4
                            rf4 = refresh_filename_in_template(manifest, cur_name, asset4["name"])
                            print(f"    hash: {digest4[:16]}... [后缀重选: {asset4['name']}"
                                  + ("，autoupdate 模板文件名已刷新]" if rf4 else "]"))
                        else:
                            print(f"    [警告] {manifest_path.name}: 无法匹配（资产名与模板/旧名/前缀/后缀均不匹配）")
                            return None  # 资产匹配失败：不写入、不计入已更新

            # 同步顶层 autoupdate 模板字段（bin/shortcuts/extract_dir 等）
            chg = sync_autoupdate_fields(au, manifest, latest_version)
            if chg:
                print(f"    同步字段: {', '.join(chg)}")

    chg2 = sync_bin_version(manifest, current_version, latest_version)
    if chg2:
        print(f"    版本化字段更正: {', '.join(chg2)} ({current_version} → {latest_version})")

    manifest["version"] = latest_version

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4, ensure_ascii=False)
        f.write("\n")

    return {"manifest": manifest_path.name, "old": current_version, "new": latest_version}


def arg_value(flag, default=None):
    """从 sys.argv 取 --flag 的值"""
    argv = sys.argv[1:]
    if flag in argv:
        i = argv.index(flag)
        if i + 1 < len(argv):
            return argv[i + 1]
    return default


PAGE_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}

# ========== GitHub 镜像加速（与 Scoop download.ps1 补丁同一套机制） ==========
# GitHub Release 文件下载优先走加速镜像：依次探测可用镜像，全部不可达回退原始 URL。
# 镜像列表来源（优先级）：
#   1) 环境变量 MYSCOOP_GH_MIRRORS（逗号分隔，可写完整 URL 或裸域名，CI/跨机可用）
#   2) Scoop config.json 的 aria2-mirrors 数组（本机与 download.ps1 补丁共用同一列表）
# 无镜像配置时行为与原来完全一致。镜像地址自动补 https:// 前缀。
GH_DOWNLOAD_RE = re.compile(r"^https://github\.com/.+/releases/download/", re.I)


def gh_mirror_list(config_path=None):
    """返回镜像列表（去空）；环境变量优先，其次读 Scoop config.json 的 aria2-mirrors。
    兼容字符串形式（逗号/空格分隔）；读取失败或无配置返回 []。"""
    env = os.environ.get("MYSCOOP_GH_MIRRORS", "").strip()
    if env:
        return [m.strip() for m in env.replace(",", " ").split() if m.strip()]
    cfg_path = Path(config_path) if config_path else (Path.home() / ".config" / "scoop" / "config.json")
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        ms = cfg.get("aria2-mirrors", [])
        if isinstance(ms, str):
            ms = [x for x in ms.replace(",", " ").split() if x]
        return [str(m).strip() for m in ms if str(m).strip()]
    except Exception:
        return []


def mirror_candidates(url, mirrors):
    """GitHub release 下载 URL 的镜像候选列表（拼接 + 自动补协议）。
    非 GitHub release 链接或无镜像配置 → []。"""
    if not mirrors or not GH_DOWNLOAD_RE.match(url):
        return []
    out = []
    for m in mirrors:
        base = str(m).strip().rstrip("/")
        if not re.match(r"^https?://", base):
            base = "https://" + base
        out.append(f"{base}/{url}")
    return out


def probe_mirror_url(url, timeout=8):
    """返回第一个可达镜像 URL（range 1KB 探测，同 download.ps1）；
    全部不可达或非 GitHub release 链接返回原 URL。"""
    candidates = mirror_candidates(url, gh_mirror_list())
    if not candidates:
        return url
    for murl in candidates:
        try:
            req = urllib.request.Request(murl, headers={
                "User-Agent": "myscoop-updater", "Range": "bytes=0-1023"})
            with _open(req, timeout) as resp:
                if resp.status in (200, 206):
                    return murl
        except Exception:
            continue
    return url
# ========== GitHub 镜像加速结束 ==========


def _open(req, timeout):
    """urlopen 封装：SSL 证书校验失败时打印警告并降级为不校验证书重试一次。
    安全性说明：本脚本下载的任何文件都会与清单 sha256 比对，内容完整性由 hash 兜底；
    --insecure 或环境变量 MYSCOOP_INSECURE=1 可令首次请求即跳过证书校验。"""
    import ssl
    insecure = "--insecure" in sys.argv[1:] or os.environ.get("MYSCOOP_INSECURE") == "1"
    ctx = ssl._create_unverified_context() if insecure else ssl.create_default_context()
    try:
        return urllib.request.urlopen(req, timeout=timeout, context=ctx)
    except (ssl.SSLCertVerificationError, urllib.error.URLError) as e:
        reason = getattr(e, "reason", e)
        if not isinstance(reason, ssl.SSLCertVerificationError) and not isinstance(e, ssl.SSLCertVerificationError):
            raise
        if insecure:
            raise
        print(f"[安全] SSL 证书校验失败（{getattr(reason, 'reason', reason)}），"
              f"已降级为不校验证书重试；内容完整性由 sha256 清单比对兜底"
              f"（可加 --insecure 或设 MYSCOOP_INSECURE=1 跳过提示）")
        return urllib.request.urlopen(req, timeout=timeout,
                                      context=ssl._create_unverified_context())


def fetch_text(url, timeout=30, headers=None, retries=2):
    """抓取网页文本（用于 checkver 页面验证等）。
    与 fetch_json 同样：仅在 GitHub 官方 API 上附带 token，绝不发给其他域名。
    网络层错误（连接重置 / SSL 握手超时等）与 429/5xx 退避重试 retries 次：
    CI（境外）抓国内站点（如 pixpin.cn 的下载页）偶发 handshake timeout，重试即可自愈。"""
    hdrs = dict(headers or {"User-Agent": "myscoop-updater"})
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/") and "Authorization" not in hdrs:
        hdrs["Authorization"] = f"Bearer {token}"
    last = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=hdrs)
        try:
            with _open(req, timeout) as resp:
                return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if (e.code == 429 or 500 <= e.code < 600) and attempt < retries:
                last = e
                time.sleep(2 ** attempt)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
            if attempt < retries:
                print(f"[重试] {url} 抓取失败（{e}），{2 ** attempt}s 后重试（{attempt + 1}/{retries}）")
                time.sleep(2 ** attempt)
    raise last


# 镜像测速参数（可用环境变量覆盖）：probe_window 秒内实测速度 < min_speed 就换下一个镜像；
# 全部镜像都不达标（或不可达）→ **兜底直链**（原 URL，不测速）。
MIRROR_PROBE_WINDOW = float(os.environ.get("MYSCOOP_MIRROR_WINDOW", "6"))
MIRROR_MIN_SPEED = float(os.environ.get("MYSCOOP_MIRROR_MIN_SPEED_MB", "1")) * 1048576

# 镜像缓存：记录上次达标的镜像基址，下次优先尝试（文件自动生成；`MYSCOOP_MIRROR_CACHE_TTL` 控制有效期）
MIRROR_CACHE_PATH = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "myscoop" / "mirror-cache.json"
MIRROR_CACHE_TTL = float(os.environ.get("MYSCOOP_MIRROR_CACHE_TTL", "3600"))


def _load_mirror_cache():
    """返回上次达标镜像的基址（含协议）；过期/缺失/异常返回 None。"""
    import time
    try:
        d = json.loads(MIRROR_CACHE_PATH.read_text(encoding="utf-8"))
        if time.time() - float(d.get("ts") or 0) > MIRROR_CACHE_TTL:
            return None
        m = str(d.get("mirror") or "").strip().rstrip("/")
        return m or None
    except Exception:
        return None


def _save_mirror_cache(base, speed_mbps):
    """写入上次达标镜像（自动创建目录/文件）。"""
    import time
    try:
        MIRROR_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        MIRROR_CACHE_PATH.write_text(
            json.dumps({"mirror": str(base).rstrip("/"), "speed": round(speed_mbps, 2), "ts": time.time()},
                       ensure_ascii=False),
            encoding="utf-8")
    except Exception:
        pass


def _mirror_probe_head(url, timeout=8):
    """HEAD 探测候选镜像：返回 (是否 2xx, Content-Length 或 None)。
    用于"坏的（不规范的）镜像"护栏 —— 只提示并换下一个，**不删镜像**（镜像可能自己修好）。"""
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "myscoop-updater"})
        with _open(req, timeout) as resp:
            ok = 200 <= resp.status < 300
            raw = resp.headers.get("Content-Length")
            cl = None
            if raw:
                try:
                    cl = int(raw)
                except ValueError:
                    cl = None
            return ok, cl
    except Exception:
        return False, None


def download_to(url, dest, timeout=180, probe_window=None, min_speed=None):
    """下载文件到 dest（自动去除 #fragment）。
    GitHub release 下载优先走加速镜像，但**按速度选**：依次尝试候选镜像，在 probe_window 秒
    （默认 3s）内实测速度 ≥ min_speed（默认 1MB/s）即采用并继续写完；不达标/不可达则换下一个；
    **全部镜像都不达标时兜底直链**（原 URL，不测速）。测速与下载同一连接（达标后接着写剩余部分，
    不浪费已下载的字节）；换源时目标文件重写（从 0 开始）。
    镜像列表：MYSCOOP_GH_MIRRORS 环境变量或 Scoop config.json 的 aria2-mirrors（与 download.ps1 同一套）。
    无镜像配置时行为与原来一致（直链直接下载）。"""
    import time
    clean = url.split("#", 1)[0]
    window = MIRROR_PROBE_WINDOW if probe_window is None else probe_window
    floor = MIRROR_MIN_SPEED if min_speed is None else min_speed
    # (目标 URL, 镜像基址, 是否测速)：镜像要测速；直链兜底不测速
    mirrors = mirror_candidates(clean, gh_mirror_list())
    mirror_bases = [m[: -len(clean) - 1] if m.endswith("/" + clean) else m for m in mirrors]

    # 环形顺序：上次达标镜像优先；它测速不达标时，从**它的下一个**开始绕到列表末尾，
    # 再回到开头直到**它的前一个**（每个镜像恰好测一次），全部不达标才兜底直链。
    pairs = list(zip(mirrors, mirror_bases))
    cached = _load_mirror_cache()
    if cached and pairs:
        idx = next((i for i, (_, b) in enumerate(pairs) if b.lower() == cached.lower()), None)
        if idx is not None:
            ordered = [pairs[idx]] + [pairs[(idx + k) % len(pairs)] for k in range(1, len(pairs))]
            try:
                cs = json.loads(MIRROR_CACHE_PATH.read_text(encoding="utf-8")).get("speed")
            except Exception:
                cs = None
            print(f"[镜像] 沿用上次达标镜像 {cached}" + (f"（缓存 {cs} MB/s）" if cs else ""))
        else:
            ordered = pairs
    else:
        ordered = pairs

    plan = [(t, b, True) for t, b in ordered] + [(clean, None, False)]
    last_err = None
    for target, base, need_probe in plan:
        label = "直链" if target == clean else target.split("/")[2]
        if mirrors and not need_probe:
            print("[镜像] 无可用镜像，改用直链下载")
        # 护栏（只提示+跳过，不删镜像）：HEAD 不通过就换下一个 ——
        #  ① 不可达/非 2xx ② 无 Content-Length（下载界面拿不到总大小 → 无进度条；且可能是残缺文件，
        #  实测 git.yylx.win 缓存的 anclicker 1.6.7 只有 537MB/正确 636MB → hash 必然失败）
        if need_probe:
            ok, cl = _mirror_probe_head(target)
            if not ok:
                print(f"[镜像] {label} 不可达 → 换下一个")
                continue
            if not cl:
                print(f"[镜像] {label} 未提供 Content-Length（无进度条、且可能残缺）→ 换下一个")
                continue
        # 测速阶段的读超时收紧到「窗口+1s」：连接后卡住的镜像不该让我们等满 timeout
        read_timeout = (window + 1) if need_probe else timeout
        try:
            req = urllib.request.Request(target, headers={"User-Agent": "myscoop-updater"})
            with _open(req, read_timeout) as resp, open(dest, "wb") as f:
                if need_probe:
                    t0 = time.monotonic()
                    got = 0
                    fast = False
                    while True:
                        if time.monotonic() - t0 >= window:
                            break
                        chunk = resp.read(65536)
                        if not chunk:
                            fast = True      # 窗口内读完整个文件（小文件）→ 视为达标
                            break
                        f.write(chunk)
                        got += len(chunk)
                        if got / max(time.monotonic() - t0, 1e-3) >= floor:
                            fast = True
                            break
                    speed = got / max(time.monotonic() - t0, 1e-3)
                    if not fast:
                        print(f"[镜像] {label} 测速 {speed / 1048576:.2f}MB/s < "
                              f"{floor / 1048576:.0f}MB/s → 换下一个")
                        continue
                    print(f"[镜像] 使用 {label} 加速下载（测速 {speed / 1048576:.2f} MB/s）")
                    if base:
                        _save_mirror_cache(base, speed / 1048576)
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
            return
        except Exception as e:
            last_err = e
            if need_probe:
                print(f"[镜像] {label} 不可用（{e}）→ 换下一个")
            continue
    raise last_err or OSError(f"下载失败：{clean}")


def sha256_hex(path):
    """计算文件 sha256"""
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def is_nsis(path, max_scan=64 * 1024 * 1024):
    """检测 NSIS（Nullsoft）安装器特征串，流式扫描前 64MB（is_innosetup 同款骨架）"""
    sigs = (b"Nullsoft Inst", b"NullsoftInst")
    prev = b""
    read = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            read += len(chunk)
            buf = prev + chunk
            if any(s in buf for s in sigs):
                return True
            if read >= max_scan:
                break
            prev = chunk[-64:]
    return False


def find_7z():
    """定位 7-Zip 可执行（PATH / scoop shims / scoop 7zip 安装目录）"""
    import shutil
    p = shutil.which("7z")
    if p:
        return p
    for c in ("D:/scoop/shims/7z.exe", "D:/scoop/apps/7zip/current/7z.exe",
              "C:/Program Files/7-Zip/7z.exe"):
        if os.path.exists(c):
            return c
    return None


def list_archive_files(path):
    """列出压缩包内文件（相对路径，/ 分隔，不含目录）。zip 用 zipfile，7z 用 7z CLI（-slt -ba）。"""
    p = Path(path)
    if str(p).lower().endswith(".7z"):
        import subprocess
        z = find_7z()
        if not z:
            raise RuntimeError("未找到 7z（请先 scoop install 7zip，或把 7z 加入 PATH）")
        r = subprocess.run([z, "l", "-slt", "-ba", "-sccUTF-8", str(p)],
                           capture_output=True, timeout=180)
        if r.returncode != 0:
            msg = (r.stderr or r.stdout).decode("utf-8", "replace").strip().splitlines()
            raise RuntimeError("7z 列表失败: " + (msg[-1] if msg else f"exit {r.returncode}"))
        out = r.stdout.decode("utf-8", "replace")
        names = []
        for block in re.split(r"\r?\n\r?\n", out):
            fields = {}
            for line in block.splitlines():
                if " = " in line:
                    k, v = line.split(" = ", 1)
                    fields[k.strip()] = v.strip()
            nm = fields.get("Path")
            if not nm:
                continue
            attrs = fields.get("Attributes", "")
            if fields.get("Folder") == "+" or "D" in attrs:
                continue
            nm = nm.replace("\\", "/")
            if nm and not nm.endswith("/"):
                names.append(nm)
        return names
    import zipfile
    with zipfile.ZipFile(p) as zf:
        return [n for n in zf.namelist() if not n.endswith("/")]


NSIS_PRE_INSTALL = [
    "Expand-7zipArchive (Get-ChildItem \"$dir\\*.exe\" | Select-Object -First 1).FullName \"$dir\\_extract\"",
    "$__app7z = Get-ChildItem \"$dir\\_extract\" -Recurse -Filter 'app-*.7z' | Select-Object -First 1",
    "if ($__app7z) { Expand-7zipArchive $__app7z.FullName \"$dir\"; Remove-Item \"$dir\\_extract\" -Recurse -Force } else { Move-Item \"$dir\\_extract\\*\" \"$dir\" -Force; Remove-Item \"$dir\\_extract\" -Recurse -Force }",
]

# zip 单顶层目录扁平化：把唯一的顶层打包目录内容平铺到 $dir 根（版本无关通配）。
# 条件：该目录内必须含 .exe（真打包目录）才移动——资源目录（如 src/）不含 exe，
# 盲移会破坏程序目录语义（tubatools 事故）。必须用 pre_install（scoop 源码 install.ps1
# 先 create_shims 后 post_install，bin 布局操作在 post_install 里永远来不及）。
FLATTEN_PRE_INSTALL = (
    "$d = Get-ChildItem \"$dir\" -Directory | Select-Object -First 1; "
    "if ($d -and (Get-ChildItem \"$d\\*\" -Filter *.exe | Select-Object -First 1)) { "
    "Get-ChildItem $d.FullName | Move-Item -Destination \"$dir\" -Force; "
    "Remove-Item $d.FullName -Recurse -Force }"
)

# --unzip 显式解压拍平：无条件把唯一顶层目录内容上移一层（不检测 exe，cinetry 式）。
# 仅当用户显式加 --unzip 时使用（用户确认过是单层打包目录、内部层级保留
# ——如 kvmem-*/bin/llama-kvmem-server.exe 会变成 $dir/bin/llama-kvmem-server.exe，
# bin 字段需写子路径）。默认路径仍走 FLATTEN_PRE_INSTALL（带 exe 守卫）。
UNZIP_PRE_INSTALL = (
    "$d = Get-ChildItem \"$dir\" -Directory | Select-Object -First 1; "
    "if ($d) { "
    "Get-ChildItem $d.FullName | Move-Item -Destination \"$dir\" -Force; "
    "Remove-Item $d.FullName -Recurse -Force }"
)


# 助手/工具类 exe：不作为主程序候选（7z 自解包、卸载器、更新器、运行库等）
_HELPER_EXE_RE = re.compile(r"(?i)(uninstall|unins\d|^7z|7za|7z\.|updater|update-helper|"
                            r"vc_?redist|vcredist|crashpad|crashreport|-setup\.exe$|installer-helper)")


def _is_helper_exe(name):
    return bool(_HELPER_EXE_RE.search(name))


def probe_nsis_exes(tmp, app_name):
    """NSIS 安装器：用 7z 直接解包（无需真安装，无副作用）收集真实 exe 的**相对路径**，排除助手 exe。

    双层结构（`app-*.7z`，Electron/Tauri 常见）：**只要存在 `app-*.7z` 就二次解包，且只用内层
    exe 作候选**——因为配套的 pre_install 会把 `app-*.7z` 解到 `$dir` 并丢弃外层，外层 exe
    （如 dsh 的 7z 助手 `dsh-7za.exe`）在安装后并不存在于 `$dir`，误选会导致建 shim 失败。
    内层为空时返回空（宁可留空也不误用外层）；无 `app-*.7z` 时才用外层。
    返回 (exe 名列表, 是否自管理式安装器)——载荷含 `*installer-helper.exe`（如知意输入法的
    `zhiyi-installer-helper.exe`）即自管理式：安装器自带版本生命周期管理、/D 需指向全新目录。"""
    import subprocess
    import shutil
    z = find_7z()
    if not z:
        print("[警告] 未找到 7z，无法解包 NSIS（可先 scoop install 7zip）")
        return [], False
    work = FALLBACK_OUT_DIR / ".probe_tmp" / app_name
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run([z, "x", "-y", f"-o{work}", str(tmp)],
                           capture_output=True, timeout=600)
        if r.returncode != 0:
            print(f"[警告] 7z 解包退出码 {r.returncode}")

        def collect(root):
            all_exes = list(root.rglob("*.exe"))
            selfm = any("installer-helper" in p.name.lower() for p in all_exes)
            paths = {p for p in all_exes if not _is_helper_exe(p.name)}
            top = {p for p in paths if p.parent == root}
            if top:
                paths = top  # 主程序通常在应用根目录；有根级 exe 就只取根级（滤掉 resources 下的依赖）
            # 保留相对路径（子目录入口写成 bin\xxx.exe；顶层即文件名；根级优先）
            return sorted((str(p.relative_to(root)) for p in paths),
                          key=lambda s: (("\\" in s or "/" in s), s.lower())), selfm

        app7zs = sorted(work.rglob("app-*.7z"),
                        key=lambda p: (0 if "64" in p.name else 1, p.name.lower()))
        if app7zs:
            print(f"        检测到双层结构 {app7zs[0].name}，二次解包取内层 exe…")
            subprocess.run([z, "x", "-y", f"-o{work / 'app'}", str(app7zs[0])],
                           capture_output=True, timeout=900)
            exes, self_managing = collect(work / "app")
        else:
            exes, self_managing = collect(work)
        return list(exes), self_managing
    except subprocess.TimeoutExpired:
        print("[错误] 7z 解包超时")
        return [], False
    finally:
        shutil.rmtree(work, ignore_errors=True)


def pick_or_interactive(fexes, app_name, indent="        "):
    """探测出多个 exe 时选择主程序：--select 编号|关键词 优先，否则交互输入（回车默认第 1 个）。
    **输入 0 = 不建立 bin/shortcuts**（自管理式安装器：安装器自建快捷方式/自注册，无需 shim）。
    列表去重保序，交互前逐行打印编号（102 个候选时无编号无法对上号）。
    返回 (picked 名称或 None, 是否"跳过 bin"标记)；非交互环境（EOFError）自动取第 1 个。"""
    uniq = list(dict.fromkeys(fexes))  # 去重保序（NSIS 解包常现同名牌多份，如 git.exe×2）
    sel = arg_value("--select")
    if sel:
        if sel.strip() == "0":
            print(f"{indent}[跳过] --select 0：不建立 bin/shortcuts")
            return None, True
        if sel.isdigit() and 1 <= int(sel) <= len(uniq):
            return uniq[int(sel) - 1], False
        picked = next((e for e in uniq if sel.lower() in e.lower()), None)
        if not picked:
            print(f"{indent}[错误] 未找到匹配 '{sel}'，未写入（可选：{' / '.join(uniq)}）")
        return picked, False
    try:
        print(f"{indent}可用主程序候选（共 {len(uniq)} 个）:")
        for i, e in enumerate(uniq, 1):
            print(f"{indent}  {i:2d}: {e}")
        ans = input(f"{indent}请选择主程序编号或关键词（0=不建 bin/shortcuts，1-{len(uniq)}，回车默认 1）: ").strip()
    except EOFError:
        ans = ""
    if ans == "0":
        print(f"{indent}[跳过] 0：不建立 bin/shortcuts（安装器自管快捷方式/注册，或人工后补）")
        return None, True
    idx = 0
    if ans:
        if ans.isdigit() and 1 <= int(ans) <= len(uniq):
            idx = int(ans) - 1
        else:
            hit = next((i for i, e in enumerate(uniq) if ans.lower() in e.lower()), None)
            idx = hit if hit is not None else 0
    return uniq[idx], False


# ---------- 注册型软件（输入法/驱动/右键菜单/Shell 扩展）识别与 installer 模式 ----------
# 强信号词（弱信号词如 text service / shell extension 不入名单，避免误伤普通软件）
REG_NEED_KEYWORDS = (
    "ime", "input method", "input-method", "inputmethod", "输入法", "tsf",
    "driver", "驱动",
    "context menu", "右键", "registry", "注册表", "注册",
)
# 输入法专属子集：命中则用「TSF 按进程加载」激活指引
REG_IME_KEYWORDS = ("ime", "input method", "input-method", "inputmethod", "输入法", "tsf")

NOTE_IME_ACTIVATE = (
    "系统注册已完成；若输入法未即时生效：新打开的窗口通常直接可用（旧窗口需重开），"
    "任务栏等系统组件需重启 ctfmon（taskkill /f /im ctfmon.exe）或重新启动资源管理器，"
    "仍无效再注销或重启。"
)
NOTE_REG_ACTIVATE = (
    "系统注册由安装器完成；若功能未即时生效，先重开目标窗口或重启资源管理器，"
    "仍无效再注销或重启（驱动类设备可能需要重启后完成安装）。"
)


def needs_registration(template):
    """启发式：清单文本（name/description/homepage/url）命中注册型软件关键词。
    注册型软件不适合 7z 解包安装（解包不执行安装器的系统注册脚本，如 TSF/服务/右键菜单注册）。"""
    blob = " ".join(str(template.get(k, "")) for k in ("name", "description", "homepage", "url")).lower()
    return any(k in blob for k in REG_NEED_KEYWORDS)


def _is_portable_asset(name):
    """资产名是否明示"便携版"（如 Xtranslate-portable.exe）。

    便携包**不跑安装器**：即便描述命中"输入法/驱动"等注册型关键词，也应走 7z 解包（pre_install）
    而不是 installer 模式——否则 Scoop 会把便携 exe 当安装器执行（/S /D=$dir 不被识别），
    结果是程序被直接启动、而 $dir 里并没有 bin 指向的文件 → 建 shim 失败。
    （教训：xtranslate 的 Xtranslate-portable.exe；此前本地维护的 zip 版无 installer 块故正常）"""
    return bool(re.search(r"(?i)(?:^|[-_.])portable(?:[-_.]|$)", str(name or "")))


def _note_for_template(template):
    """按命中关键词分档：输入法类 → TSF 激活指引；其他注册型 → 通用激活指引。"""
    blob = " ".join(str(template.get(k, "")) for k in ("name", "description", "homepage", "url")).lower()
    if any(k in blob for k in REG_IME_KEYWORDS):
        return NOTE_IME_ACTIVATE
    return NOTE_REG_ACTIVATE


def _merge_notes(existing, note):
    """合并 notes：既有 str/list 保留，追加激活提示（去重）。"""
    if not existing:
        return [note]
    items = [existing] if isinstance(existing, str) else list(existing)
    if note not in items:
        items.append(note)
    return items


def _uninstall_script(app_name=None):
    """卸载脚本（installer 模式）三级回退——
    ① `$dir\\unins*.exe`（尊重 /D 的安装器，卸载器在 $dir）
    ② 注册表 Uninstall 键搜索（InstallLocation/InstallBaseLocation/DisplayIcon 含应用名）——
       自管理式安装器（忽略 /D、固定装 Program Files）用这条
    ③ 均未找到 → 打印提示（不再静默空转）。
    教训：zhiyi 安装器忽略 /D、卸载器在 C:\\Program Files\\ZhiyiIME\\<版本>.<哈希>\\uninstall.exe，
    旧逻辑只找 $dir\\unins*.exe → 卸载空转；实测其注册表键 InstallBaseLocation 命中应用名。"""
    lines = [
        # 先停掉从 persist 运行的进程（服务/常驻组件），否则卸载器可能删不动
        "Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Path -like \"$persist_dir\\*\" } | Stop-Process -Force -ErrorAction SilentlyContinue",
        "$u = Get-ChildItem \"$dir\\unins*.exe\" -ErrorAction SilentlyContinue | Select-Object -First 1",
        "if ($u) { Start-Process $u.FullName -Wait -ArgumentList '/S','/VERYSILENT','/NORESTART' } else {",
    ]
    if app_name:
        pat = str(app_name).replace("'", "''")
        lines += [
            "  $roots = 'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall','HKLM:\\SOFTWARE\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall','HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall'",
            "  $k = Get-ChildItem $roots -ErrorAction SilentlyContinue | Get-ItemProperty -ErrorAction SilentlyContinue |",
            f"       Where-Object {{ ($_.InstallLocation -like '*{pat}*') -or ($_.InstallBaseLocation -like '*{pat}*') -or ($_.DisplayIcon -like '*{pat}*') }} | Select-Object -First 1",
            "  $exe = if ($k -and $k.InstallLocation) { Get-ChildItem $k.InstallLocation -Filter 'unins*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1 | ForEach-Object { $_.FullName } }",
            "  if ($exe) { Start-Process $exe -Wait -ArgumentList '/S' -Verb RunAs }",
            "  else { Write-Host '[卸载] 未在 $dir 或注册表中找到卸载器，可能需手动清理（Program Files / 注册表）' }",
        ]
    else:
        lines += ["  Write-Host '[卸载] 未在 $dir 找到卸载器（unins*.exe）'"]
    lines += ["}"]
    return lines


# ---------- TSF 输入法登记钩子（--ime-hooks） ----------
# 背景：TSF 输入法安装器通常只做**系统级注册**（HKLM\\SOFTWARE\\Microsoft\\CTF\\TIP\\{CLSID}
# + HKLM\\SOFTWARE\\Classes\\CLSID\\{CLSID}\\InprocServer32），不把该输入法登记到**当前用户**的
# 输入法列表（HKCU\\Control Panel\\International\\User Profile\\<语言>）；ctfmon 只在登录时枚举
# 该列表 → 装完语言栏里没有它、打不出字，**必须重启**。
# 登记必须用 input.dll 的 `InstallLayoutOrTip`（**增量**，只添加自己、幂等）；
# **绝不能用 `Set-WinUserLanguageList`**——它是全量覆盖，会清掉不在 WinRT 列表里的其他输入法
# （2026-10-17 事故：为登记 qingjian 调用后，用户的 zhiyuime IMM32 登记被一并清除）。
# 卸载侧：input.dll **没有** UninstallLayoutOrTip，只能定向删除 User Profile 下自己那一项
# （枚举所有语言子键删该 tag），且要先停 ctfmon 释放 IME/DLL 占用（否则卸载器删文件失败）。
IME_INSTALL_API = (
    "Add-Type -Namespace W -Name Inp -MemberDefinition "
    "'[DllImport(\"input.dll\", CharSet=CharSet.Unicode, SetLastError=true)] "
    "public static extern bool InstallLayoutOrTip(string psz, uint dwFlags);' -ErrorAction SilentlyContinue"
)
IME_CTFMON_STOP = "Stop-Process -Name ctfmon -Force -ErrorAction SilentlyContinue"
IME_CTFMON_START = "Start-Process \"$env:SystemRoot\\System32\\ctfmon.exe\" -ErrorAction SilentlyContinue"
IME_TAG_REMOVE = (
    "Get-ChildItem 'HKCU:\\Control Panel\\International\\User Profile' -ErrorAction SilentlyContinue "
    "| ForEach-Object { Remove-ItemProperty $_.PSPath -Name '%s' -ErrorAction SilentlyContinue }"
)

# 探测安装期间抓到的 TSF tag（模块级：单进程工具；probe 开头清空、安装后回滚前填充）
_LAST_PROBE_IME_TAGS = []


def _capture_probe_ime_tags(work):
    """探测安装**回滚前**抓取本次注册的 TSF 输入法 tag：
    InprocServer32 指向本次临时安装目录（work）的即是本次安装的产物。
    （Inno 探测会真跑安装器 → 系统级 TSF 注册在回滚前可读到；NSIS 只解包 → 抓不到。）"""
    global _LAST_PROBE_IME_TAGS
    _LAST_PROBE_IME_TAGS = []
    prefix = str(work).lower().replace("/", "\\").rstrip("\\")
    for t in scan_tsf_tips():
        p = (t["inproc"] or "").lower().replace("/", "\\")
        if p and p.startswith(prefix):
            _LAST_PROBE_IME_TAGS.append(t["tag"])


def find_ime_tip_for_app(app_name):
    """按 app 名在本机**已注册**的 TSF 输入法里找（InprocServer32 路径或描述含 app_name）。
    用于 self-management/NSIS 等"探测不真装"的场景兜底（本机已装过该输入法时有效）。"""
    key = str(app_name or "").lower()
    if not key:
        return None
    for t in scan_tsf_tips():
        if key in (t["inproc"] or "").lower() or key in (t["description"] or "").lower():
            return t["tag"]
    return None


def _resolve_ime_tag(template, app_name=None):
    """IME 类清单的 TSF tag：优先用探测安装期间抓到的，其次按 app 名在本机已注册项里找。
    非 IME 类（关键词未命中）一律返回 None，不影响普通注册型软件。"""
    blob = " ".join(str(template.get(k, "")) for k in ("name", "description", "homepage", "url")).lower()
    if not any(k in blob for k in REG_IME_KEYWORDS):
        return None
    if _LAST_PROBE_IME_TAGS:
        return _LAST_PROBE_IME_TAGS[0]
    return find_ime_tip_for_app(app_name)


def scan_tsf_tips():
    """扫描 HKLM\\SOFTWARE\\Microsoft\\CTF\\TIP，列出本机已注册的 TSF 输入法。
    返回 [{'clsid','profile','tag','description','inproc'}]（按描述排序）。"""
    import winreg

    def _subkeys(key):
        out, i = [], 0
        while True:
            try:
                out.append(winreg.EnumKey(key, i))
            except OSError:
                return out
            i += 1

    found = []
    try:
        tip = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\CTF\TIP")
    except OSError:
        return found
    try:
        for clsid in _subkeys(tip):
            try:
                lp = winreg.OpenKey(tip, clsid + r"\LanguageProfile")
            except OSError:
                continue
            for langid in _subkeys(lp):
                try:
                    lpk = winreg.OpenKey(lp, langid)
                except OSError:
                    continue
                for profile in _subkeys(lpk):
                    desc = ""
                    try:
                        pk = winreg.OpenKey(lpk, profile)
                        desc = str(winreg.QueryValueEx(pk, "Description")[0])
                        winreg.CloseKey(pk)
                    except OSError:
                        pass
                    inproc = ""
                    try:
                        ck = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                            "SOFTWARE\\Classes\\CLSID\\%s\\InprocServer32" % clsid)
                        inproc = str(winreg.QueryValueEx(ck, "")[0])
                        winreg.CloseKey(ck)
                    except OSError:
                        pass
                    try:
                        lid = int(langid, 16)
                    except ValueError:
                        continue          # LanguageProfile 下不是 langid 层（非常规布局）→ 跳过
                    found.append({
                        "clsid": clsid,
                        "profile": profile,
                        "tag": "{:04x}:{{{}}}{{{}}}".format(
                            lid, clsid.strip("{}"), profile.strip("{}")),
                        "description": desc,
                        "inproc": inproc,
                    })
    finally:
        winreg.CloseKey(tip)
    return sorted(found, key=lambda d: d["description"])


def ime_hook_snippets(tag, app_name=None):
    """给定输入法 tag（`0804:{CLSID}{PROFILE}`），返回 (post_install, pre_uninstall, post_uninstall)。
    **`pre_uninstall` 是关键**：Scoop 在**进程检查 / 跑卸载器 / `Remove-Item $dir` 之前**执行它
    （`scoop-uninstall.ps1` 第64行），因此「停 ctfmon → 杀 `$dir` 进程 → 跑 Inno 卸载器（注销 TSF）
    → 删自己的用户登记 → 删不掉就 Move 到 persist busy」必须都放这里；放 `post_uninstall` 太晚
    （Scoop 已因 `Couldn't remove ...; it may be in use` 中止卸载，`post_uninstall` 根本不会跑）。
    实测教训（2026-10-17，qingjian）：TSF DLL 被 ctfmon/其他已加载它的进程锁住 → 目录删不掉 →
    卸载卡死、`scoop` 状态变 `Install failed`；`Remove-Item` 失败但**同卷 `Move-Item` 成功**
    （Windows 允许重命名被占用 DLL 所在目录）——故用 Move 作保险。"""
    post_install = [
        IME_INSTALL_API,
        "[W.Inp]::InstallLayoutOrTip('%s', 0) | Out-Null" % tag,
        IME_CTFMON_STOP,
        "Start-Sleep -Milliseconds 900",
        "Start-Process \"$env:SystemRoot\\System32\\ctfmon.exe\"",
    ]
    pre_uninstall = (
        [IME_CTFMON_STOP,
         "Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Path -like \"$dir\\*\" } | Stop-Process -Force -ErrorAction SilentlyContinue",
         "Start-Sleep -Milliseconds 900"]
        + list(_uninstall_script(app_name))          # 三级回退：$dir\unins*.exe → 注册表 InstallLocation → 提示
        + [IME_TAG_REMOVE % tag,
           "Start-Sleep -Milliseconds 500",
           ("if (Test-Path $dir) { try { Remove-Item $dir -Recurse -Force -ErrorAction Stop } catch {"
            " New-Item -ItemType Directory -Force $persist_dir | Out-Null;"
            " Move-Item -LiteralPath $dir -Destination \"$persist_dir\\$($app).busy-$(Get-Date -Format yyyyMMddHHmmss)\" -Force -ErrorAction SilentlyContinue } }")]
    )
    post_uninstall = [IME_CTFMON_START]
    return post_install, pre_uninstall, post_uninstall


def print_ime_hooks(keyword=None):
    """列出本机 TSF 输入法，并打印可直接粘进清单的登记/清理钩子。"""
    tips = scan_tsf_tips()
    if keyword:
        key = keyword.lower()
        tips = [t for t in tips if key in t["description"].lower() or key in t["clsid"].lower()]
    if not tips:
        print("未发现匹配的 TSF 输入法（HKLM\\SOFTWARE\\Microsoft\\CTF\\TIP 下无语言配置文件）")
        return False
    if not keyword:
        print("本机已注册的 TSF 输入法（共 %d 个；`--ime-hooks <关键词>` 查看某个的登记钩子）：\n" % len(tips))
        for i, t in enumerate(tips, 1):
            print("  [%d] %-42s %s" % (i, (t["description"] or "(无描述)")[:42], t["tag"]))
        return True
    for t in tips:
        print("[%s]" % (t["description"] or "(无描述)"))
        print("    TAG  %s" % t["tag"])
        if t["inproc"]:
            print("    DLL  %s" % t["inproc"])
        pi, pre_u, post_u = ime_hook_snippets(t["tag"], keyword)
        print("    post_install:")
        for c in pi:
            print("        %s," % json.dumps(c, ensure_ascii=False))
        print("    post_uninstall（前两条插到最前，最后一条追加到末尾）:")
        for c in pre_u + post_u:
            print("        %s," % json.dumps(c, ensure_ascii=False))
        print()
    return True


def installer_mode_fields(is_inno, template=None, app_name=None):
    """生成 installer 模式字段：真跑安装器（注册脚本随安装执行）+ 卸载器清理注册 + 激活提示。
    Inno: /VERYSILENT /NORESTART /DIR=$dir；NSIS: /S /D=$dir。
    卸载脚本三级回退见 `_uninstall_script`（app_name 用于注册表搜索，自管理式安装器必需）。"""
    fields = {
        "installer": ({"args": ["/VERYSILENT", "/NORESTART", "/DIR=$dir"]} if is_inno
                      else {"args": ["/S", "/D=$dir"]}),
        "post_uninstall": _uninstall_script(app_name),
    }
    if template is not None:
        fields["notes"] = _merge_notes(template.get("notes"), _note_for_template(template))
        # 输入法类：自动写入 TSF 登记/清理钩子（tag 来自探测安装期间抓取，或按 app 名匹配本机已注册项）
        tag = _resolve_ime_tag(template, app_name)
        if tag:
            post_i, pre_u, post_u = ime_hook_snippets(tag, app_name)
            fields["post_install"] = post_i
            fields["pre_uninstall"] = pre_u      # ★ 清理必须在 pre（Scoop 删目录前），否则文件锁导致卸载卡死
            fields["post_uninstall"] = post_u
            print(f"[输入法] 已自动写入登记/卸载钩子（tag {tag}）—— 装完即出现在语言栏；卸载走 pre_uninstall 防文件锁")
        elif _note_for_template(template) == NOTE_IME_ACTIVATE:
            print("[输入法] 未抓到 TSF tag（本机未装过该输入法）→ 装一次后跑 "
                  "`--ime-hooks <描述关键词>` 生成登记钩子并粘进清单")
    return fields


def self_managing_installer_fields(app_name=None, template=None):
    """自管理式安装器（载荷含 `*installer-helper.exe`）的 installer 形态：script 形态——
    RunAs 提权 + `/D` 指向 persist 下全新子目录（跨版本稳定，应用自管版本生命周期，
    且必须是**不存在**的目录——1.4.0 起安装器尊重 /D，指向已存在目录会直接 exit 1）
    + 退出码检查；卸载走 `_uninstall_script`（注册表回退，实测命中 persist 落点）。无 bin/shortcuts。
    教训：zhiyiime 1.4.0 起尊重 /D，Scoop args 形态的 `/D=$dir`（已存在且含安装器副本）
    → 安装器拒绝（exit 1、1.1s）；改 script 形态 + `/D=$persist_dir\\<app>` 实测通过。
    再教训（2026-10-12）：/D 目标**每次装前都要清空**——script 形态只解决首次安装，更新/重装时
    `$persist_dir\\<app>` 已存在（上次安装残留）→ 照样 exit 1（症状：scoop update 每次必失败）。
    三教训（2026-10-12）：残留目录里的 DLL 常被占用（TSF/资源 DLL 在 explorer 等进程里）→
    Remove-Item 报 Access denied（**管理员也删不掉**，是文件锁不是权限）→ 必须改名绕过
    （Windows 允许重命名正在使用的 DLL 所在目录，实测通过），装完再清残留。"""
    sub = str(app_name or "app")
    fields = {
        "installer": {"script": [
            "New-Item -ItemType Directory -Force $persist_dir | Out-Null",
            # 升级时先停掉从 persist 运行的进程（服务/常驻组件）释放文件占用：
            #   ① 注册表里旧版安装器自带的 *-installer-helper.exe（优雅停服务；不支持该子命令/不存在则跳过）
            #   ② 兜底：按路径杀掉所有从 $persist_dir 运行的进程
            "$ub = 'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall','HKLM:\\SOFTWARE\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall','HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall'",
            "$old = (Get-ChildItem $ub -ErrorAction SilentlyContinue | Get-ItemProperty -ErrorAction SilentlyContinue | Where-Object { $_.InstallLocation -like \"*$persist_dir*\" } | Select-Object -First 1).InstallLocation",
            "if ($old) { $h = Get-ChildItem \"$old\\*-installer-helper.exe\" -ErrorAction SilentlyContinue | Select-Object -First 1; if ($h) { & $h.FullName force-stop-server $old 2>$null | Out-Null } }",
            "Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Path -like \"$persist_dir\\*\" } | Stop-Process -Force -ErrorAction SilentlyContinue",
            "Start-Sleep -Milliseconds 800",
            f"Get-ChildItem $persist_dir -Directory -Filter '{sub}.busy-*' -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue",
            # /D 目标必须不存在（跨版本稳定目录，但安装器要求全新）：停服务后一般可直接删；仍有占用
            # （TSF/资源 DLL 在 explorer 等进程里，管理员也删不掉）则改名绕过（Windows 允许重命名
            # 正在使用的 DLL 所在目录），装完再清残留。persist 只装程序文件（用户配置在 %USERPROFILE%）。
            f"if (Test-Path \"$persist_dir\\{sub}\") {{ Remove-Item \"$persist_dir\\{sub}\" -Recurse -Force -ErrorAction SilentlyContinue }}",
            f"if (Test-Path \"$persist_dir\\{sub}\") {{ Rename-Item \"$persist_dir\\{sub}\" \"{sub}.busy-$(Get-Date -Format yyyyMMddHHmmss)\" -Force }}",
            f"$p = Start-Process \"$dir\\$fname\" -ArgumentList '/S',\"/D=$persist_dir\\{sub}\" -Verb RunAs -PassThru",
            "$p.WaitForExit()",
            f"if ($p.ExitCode -ne 0) {{ throw \"{sub} 安装失败（$($p.ExitCode)）\" }}",
            # 装后校验：注册表里的安装位置应指向 persist 下的目录（没变说明安装可能没生效）
            "$new = (Get-ChildItem $ub -ErrorAction SilentlyContinue | Get-ItemProperty -ErrorAction SilentlyContinue | Where-Object { $_.InstallLocation -like \"*$persist_dir*\" } | Select-Object -First 1).InstallLocation",
            "if (-not $new) { Write-Host '[警告] 安装可能没生效：注册表中未找到安装位置' -ForegroundColor Yellow } else { Write-Host \"[已安装] $new\" }",
            f"Get-ChildItem $persist_dir -Directory -Filter '{sub}.busy-*' -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue",
        ]},
        "post_uninstall": _uninstall_script(app_name),
    }
    if template is not None:
        fields["notes"] = _merge_notes(template.get("notes"), _note_for_template(template))
        # 输入法类：自管理式探测不真装（NSIS 解包）→ 走"本机已注册项按 app 名匹配"兜底
        tag = _resolve_ime_tag(template, app_name)
        if tag:
            post_i, pre_u, post_u = ime_hook_snippets(tag, app_name)
            fields["post_install"] = post_i
            fields["pre_uninstall"] = pre_u      # ★ 清理必须在 pre（Scoop 删目录前），否则文件锁导致卸载卡死
            fields["post_uninstall"] = post_u
            print(f"[输入法] 已自动写入登记/卸载钩子（tag {tag}）—— 装完即出现在语言栏；卸载走 pre_uninstall 防文件锁")
        elif _note_for_template(template) == NOTE_IME_ACTIVATE:
            print("[输入法] 未找到 TSF tag（本机未装过该输入法）→ 装一次后跑 "
                  "`--ime-hooks <描述关键词>` 生成登记钩子并粘进清单")
    return fields


def migrate_installer_mode(manifest_path, dry_run=False):
    """存量清单迁移：innosetup:true / pre_install 解包形态 → installer 模式（注册型软件修复形态）。
    有 innosetup:true → Inno 参数；有 pre_install → NSIS 参数。返回 True 表示有迁移。"""
    p = Path(manifest_path)
    m = json.loads(p.read_text(encoding="utf-8-sig"))
    is_inno = m.get("innosetup") is True
    has_pre = "pre_install" in m
    if not (is_inno or has_pre):
        print(f"  [跳过] {p.name}: 非解包形态清单（无需迁移）")
        return False
    kind = "Inno(innosetup)" if is_inno else "NSIS(pre_install 解包)"
    if dry_run:
        print(f"  [待迁移] {p.name}: {kind} → installer 模式")
        return True
    m.pop("innosetup", None)
    m.pop("pre_install", None)
    m.update(installer_mode_fields(is_inno, template=m, app_name=p.stem))
    p.write_text(json.dumps(m, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [迁移] {p.name}: {kind} → installer 模式（真安装自动注册）")
    return True


def is_innosetup(path, max_scan=64 * 1024 * 1024):
    """检测 Inno Setup 安装器特征串（可能出现在文件深处，流式扫描，最多前 64MB）"""
    sigs = (b"Inno Setup Setup Data", b"This installation was built with Inno Setup")
    prev = b""
    read = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            read += len(chunk)
            buf = prev + chunk
            if any(s in buf for s in sigs):
                return True
            if read >= max_scan:
                break
            prev = chunk[-64:]  # 防止特征串跨块
    return False


def make_url_template(url, version):
    """把下载 URL 中的版本号替换成 $version（query 参数值优先，其次路径段；
    路径段替换后若文件名中仍有版本号，同样替换——修复 cc-haha 类文件名版本固定的问题）。
    手动拼接 query 以免 urlencode 把 $version 编码成 %24version。"""
    clean, frag = url.split("#", 1)[0], ("#" + url.split("#", 1)[1]) if "#" in url else ""
    from urllib.parse import parse_qsl, urlsplit, urlunsplit
    parts = urlsplit(clean)
    q = parse_qsl(parts.query, keep_blank_values=True)
    if any(v == version for _, v in q):
        nq = [(k, "$version" if v == version else v) for k, v in q]
        return urlunsplit((parts.scheme, parts.netloc, parts.path,
                           "&".join(f"{k}={v}" for k, v in nq), "")) + frag
    if version in parts.path:
        tpl_path = parts.path.replace(version, "$version", 1)
        head, _, fname = tpl_path.rpartition("/")
        # 文件名段优先替换完整版本串（含 -rc3 等后缀，防 kvmem-v$version-rc3 残留），
        # 无完整串时回退点号版本段替换（原逻辑）
        if version in fname:
            new_fname = fname.replace(version, "$version", 1)
        else:
            new_fname = re.sub(r"\d+\.\d+(?:\.\d+)*", "$version", fname)
        if new_fname != fname:
            tpl_path = head + "/" + new_fname
        return urlunsplit((parts.scheme, parts.netloc,
                           tpl_path, parts.query, "")) + frag
    return None


def strip_top_dir(subpath, top):
    """--unzip 只拍平唯一顶层目录一层：bin 子路径 = exe 路径去掉该层前缀。
    如 ("kvmem-x/bin", "kvmem-x") → "bin"；前缀不匹配原样返回。"""
    if top and subpath and subpath.startswith(top + "/"):
        return subpath[len(top) + 1:]
    return subpath


def locate_exe_subpath(names, exe_name):
    """--unzip 模式：从 zip 条目中定位 exe 所在子路径（取最短/最浅层）。
    如 "bin/llama-kvmem-server.exe" → "bin"；多条同名校名路径取最浅的。
    已位于顶层、未找到或 exe_name 为空 → None。"""
    if not exe_name:
        return None
    target = exe_name.lower()
    best = None
    for n in names:
        parts = n.replace("\\", "/").split("/")
        if len(parts) > 1 and parts[-1].lower() == target:
            if best is None or len(parts) - 1 < len(best):
                best = parts[:-1]
    return "/".join(best) if best else None


def finalize_direct_manifest(template, out_dir, app_name, drop=(), assume_digest=None):
    """非 GitHub 直链模板补全：下载算 hash + Inno Setup 检测 + checkver/autoupdate 校验。
    多架构清单以 64bit 主架构 url 为准做探测与模板校验（不写顶层 hash/url）。
    drop：透传给 merge_existing_manifest 的丢弃字段（zip 路径 `--select 0` 跳过 bin 时用）。
    assume_digest：调用方（`--dl` / `--fill-bin` 的 zip 路径）**刚实测下载过**同一资产时的 sha256
    （不带 `sha256:` 前缀）。给出且 `.dl_cache` 缓存校验一致 → **复用缓存、不再二次下载**
    （此前多架构 zip 清单必然下两遍：fill_bin 下一遍，finalize 因"顶层无 hash"再下一遍）。
    默认 None → 行为与不带该参数完全一致。"""
    url, _tmpl_digest = arch_url_hash(template)
    if not url:
        print("[错误] 模板缺少 url（多架构清单需含 64bit 分支）")
        return None
    _warn_if_prerelease(template.get("version") or version_from_link(url), "（直链/模板模式）", app_name)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / f".{app_name}_dl.tmp"
    keep_cached = False
    skip_bin = False  # exe 探测选 0（不建 bin/shortcuts）时置位：阻止占位 bin 被合并/恢复带回
    existing_hash = template.get("hash")
    force_dl = "--force-download" in sys.argv[1:]
    downloaded = not (existing_hash and not force_dl)
    if existing_hash and not force_dl:
        # 模板已含 hash：跳过重复下载，直接信任既有值（--force-download 可强制重算）
        given = str(existing_hash).lower()
        digest = given[7:] if given.startswith("sha256:") else given
        size = 0
        print(f"[跳过下载] 模板已含 hash（{given[:24]}...），如需重算请加 --force-download")
    else:
        # zip/7z 下载后保留到 staging/.dl_cache/，供 --fill-bin 复用（--no-keep 可关闭保留）
        keep_cached = (url.lower().endswith((".zip", ".7z"))
                       and "--no-keep" not in sys.argv[1:])
        reuse_tmp = None
        if keep_cached:
            cache_dir = FALLBACK_OUT_DIR / ".dl_cache"
            cache_dir.mkdir(parents=True, exist_ok=True)
            ext = ".7z" if url.lower().endswith(".7z") else ".zip"
            tmp = cache_dir / f"{app_name}{ext}"
            # 调用方已实测下载同一资产 → 复用缓存包（缓存 hash 不符则回落原下载路径）
            if assume_digest and not force_dl and tmp.exists() and sha256_hex(tmp) == assume_digest:
                reuse_tmp = tmp
            else:
                print(f"[缓存] 压缩包将保留到 {tmp}")
        if reuse_tmp:
            tmp = reuse_tmp
            size = tmp.stat().st_size
            digest = assume_digest
            print(f"[复用] 使用已下载的缓存包 {tmp}（跳过重复下载）  sha256:{digest[:16]}...")
        else:
            print(f"[下载] {url.split('#')[0]}")
            try:
                download_to(url, tmp)
            except Exception as e:
                print(f"[错误] 下载失败: {e}")
                return None
            size = tmp.stat().st_size
            digest = sha256_hex(tmp)
            print(f"[下载完成] {size / 1048576:.1f}MB  sha256:{digest[:16]}...")
        # 压缩包探测（zip/7z）：顶层 exe 提示 + 单顶层目录自动扁平化（版本无关，--no-flatten 禁用）
        if url.lower().split("#")[0].endswith((".zip", ".7z")):
            try:
                names = list_archive_files(tmp)
                if not template.get("bin"):
                    exes = sorted({n for n in names if n.lower().endswith(".exe")
                                   and "/" not in n and "\\" not in n})
                    if exes:
                        print(f"[压缩包探测] 顶层 exe: {', '.join(exes[:6])}"
                              f"{'...' if len(exes) > 6 else ''}")
                        print(f"          如需补 bin/shortcuts，可用 --exe-name {exes[0]} 重新生成，或手动添加")
                if (template.get("bin") and "pre_install" not in template
                        and "--no-flatten" not in sys.argv[1:]):
                    files = [n for n in names if not n.endswith("/")]
                    tops = sorted({n.split("/")[0] for n in files if "/" in n})
                    has_top_files = any("/" not in n for n in files)  # 顶层散文件（文件夹+文件并列 → 不扁平）
                    # 判据：顶层恰好只有一个文件夹（无散文件）→ 真打包目录 → 扁平化；
                    # 文件夹+文件并列 / 多文件夹（如 src/ + exe 并列）→ 保持原生结构
                    if len(tops) == 1 and tops[0] and not has_top_files:
                        if "--unzip" in sys.argv[1:]:
                            # --unzip：无条件解压拍平（不检测 exe，内部层级保留），
                            # 自动从 zip 定位 exe 子路径补全 bin/shortcuts
                            template["pre_install"] = [UNZIP_PRE_INSTALL]
                            tip = (f"[压缩包探测] 单层打包目录「{tops[0]}」：已按 --unzip 添加无条件解压拍平 "
                                   f"pre_install（不检测 exe，内部层级保留）")
                            if "--flatten" in sys.argv[1:]:
                                tip += "；--flatten 被忽略（--unzip 优先）"
                            print(tip)
                            sub = locate_exe_subpath(names, template.get("bin"))
                            if sub:
                                # --unzip 去掉唯一顶层目录一层 → bin 子路径需剥离该层
                                sub = strip_top_dir(sub, tops[0])
                                newbin = f"{sub}/{template['bin']}"
                                print(f"          bin 已补全子路径: {template['bin']} → {newbin}")
                                template["bin"] = newbin
                                if isinstance(template.get("shortcuts"), list) and template["shortcuts"]:
                                    template["shortcuts"][0][0] = newbin
                        else:
                            template["pre_install"] = [FLATTEN_PRE_INSTALL]
                            print(f"[压缩包探测] 单层打包目录「{tops[0]}」：已自动添加扁平化 pre_install"
                                  f"（bin 直接落在 $dir 根，版本升级免维护；--no-flatten 可禁用）")
            except Exception:
                pass

    if template.get("architecture"):
        # 多架构：顶层无 hash；64bit 已实测（--dl/--fill-bin）→ 用实测值；否则校验既有
        arch64 = (template.get("architecture") or {}).setdefault("64bit", {})
        digest64 = arch64.get("hash", "")
        if digest64:
            g = str(digest64).lower()
            g = g[7:] if g.startswith("sha256:") else g
            if g == digest:
                print("[hash] 与 64bit 架构 hash 一致 (OK)")
            else:
                print(f"[hash] 实测与 64bit 架构 hash 不一致（清单 {g[:16]}... vs 实测 "
                      f"{digest[:16]}...），已在填充实测值")
        else:
            if not arch64.get("url"):
                print("[hash] 多架构清单 64bit 分支缺失，未处理")
            else:
                arch64["hash"] = "sha256:" + digest
                print(f"[hash] 64bit 分支无 hash（API 无 digest），已用实测值补全 "
                      f"sha256:{digest[:16]}...")
    elif template.get("hash"):
        given = str(template["hash"]).lower()
        given = given[7:] if given.startswith("sha256:") else given
        if given == digest:
            print("[hash] 与模板提供的 hash 一致 (OK)")
        else:
            print(f"[hash] 不一致！模板给出 {given[:16]}...，已改用实测值")
            template["hash"] = "sha256:" + digest
    else:
        template["hash"] = "sha256:" + digest
        print(f"[hash] 已自动填充 sha256:{digest[:16]}...")

    if downloaded:
        inno = is_innosetup(tmp)
        nsis = is_nsis(tmp) if not inno else False
        if inno:
            print("[InnoSetup] 检测到 Inno Setup 安装器特征")
            if needs_registration(template):
                template.update(installer_mode_fields(is_inno=True, template=template, app_name=app_name))
                # 注册型=真安装到系统：安装后安装器自删、应用本体不在 $dir，不能建 bin/shortcuts
                # （否则 shim 指向已不存在的文件）。教训：msime 的 bin 被写成安装器 exe 名 →
                # scoop install 报 Can't shim 'MetasequoiaIME_Setup_v0.10.1.exe': File doesn't exist。
                # 置位后 2524 会清模板 bin/shortcuts 并 drop 阻止 merge 从旧清单带回。
                skip_bin = True
                print("            已自动采用 installer 模式（检测到注册型软件：输入法/驱动/右键菜单类，需运行安装器完成系统注册）")
            elif template.get("innosetup") is not True:
                template["innosetup"] = True
                print("            已自动添加 \"innosetup\": true")
            # 方案B：Inno 命中且未指定 bin 时自动静默探测真实主程序（唯一则写入，多个则提示）
            if not template.get("bin") and url.lower().endswith(".exe"):
                print("[探测] 自动静默安装探测真实 exe 名…")
                fexes = probe_installer_exes(tmp, app_name)
                if len(fexes) == 1:
                    template["bin"] = fexes[0]
                    template["shortcuts"] = [[fexes[0], app_name]]
                    print(f"        唯一主程序 {fexes[0]}，已自动写入 bin/shortcuts")
                elif fexes:
                    print(f"        发现多个 exe（共 {len(fexes)} 个，含依赖工具）：")
                    picked, skipped = pick_or_interactive(fexes, app_name)
                    if skipped:
                        skip_bin = True
                    if picked:
                        template["bin"] = picked
                        template["shortcuts"] = [[picked, app_name]]
                        print(f"        已写入主程序 bin={picked}")
                else:
                    print("        未发现 exe（服务/驱动类？），请人工补充 bin")
                print("        （临时安装已回滚清理）")
        elif nsis:
            print("[NSIS] 检测到 NSIS 安装器特征（7z 解包方式，非 Inno，无需 innosetup）")
            self_managing = False
            if not template.get("bin") and url.lower().endswith(".exe"):
                print("[探测] 7z 解包探测真实 exe 名…")
                picked = None
                fexes, self_managing = probe_nsis_exes(tmp, app_name)
                if self_managing:
                    skip_bin = True
                    print("        检测到自管理式安装器标记（installer-helper）→ 不建立 bin/shortcuts（安装器自管快捷方式/注册）")
                elif len(fexes) == 1:
                    picked = fexes[0]
                elif fexes:
                    print(f"        发现多个 exe（共 {len(fexes)} 个，含依赖工具）：")
                    picked, skipped = pick_or_interactive(fexes, app_name)
                    if skipped:
                        skip_bin = True
                else:
                    picked = None
                    print("        未发现 exe，请人工补充 bin")
                if picked:
                    template["bin"] = picked
                    template["shortcuts"] = [[picked, app_name]]
                    print(f"        已写入主程序 bin={picked}")
                fname = url.split("/")[-1].split("#")[0].split("?")[0]
                portable = _is_portable_asset(fname)
                if (needs_registration(template) or self_managing) and not portable:
                    if self_managing:
                        template.update(self_managing_installer_fields(app_name=app_name, template=template))
                        print("            已自动采用 installer 模式（自管理式：script 形态，RunAs + /D=$persist_dir\\<app>，卸载走注册表回退）")
                    else:
                        template.update(installer_mode_fields(is_inno=False, template=template, app_name=app_name))
                        print("            已自动采用 installer 模式（检测到注册型软件：输入法/驱动/右键菜单类，需运行安装器完成系统注册）")
                elif "pre_install" not in template:
                    if needs_registration(template) and portable:
                        print(f"        [提示] {app_name}: {fname} 是便携版 → 不做 installer 模式，改用 7z 解包 pre_install")
                    template["pre_install"] = list(NSIS_PRE_INSTALL)
                    print(f"        已自动添加 pre_install（7z 动态解包 $dir\\*.exe，兼容 app-*.7z 双层结构，版本升级免改）")
        elif template.get("innosetup") is True:
            print("[警告] 模板声明 innosetup:true 但文件中未检测到 Inno Setup 特征，请人工确认")
    else:
        print("[InnoSetup] 跳过检测（未下载文件，模板已 hash 齐备）")
    if not keep_cached:
        tmp.unlink(missing_ok=True)

    cv = template.get("checkver") or {}
    if cv.get("github"):
        print(f"[checkver] 使用 GitHub 官方 API（{cv['github']}），--all 每晚自动更新")
    elif cv.get("url") and cv.get("regex"):
        try:
            page = fetch_text(cv["url"])
            m = re.search(cv["regex"], page)
            if m:
                got = m.group(1)
                ver = str(template.get("version", ""))
                if got == ver:
                    print(f"[checkver] {cv['url']} -> V{got} 与 version 一致 (OK)")
                else:
                    print(f"[checkver] 页面版本 V{got} 与清单 version={ver} 不一致，请确认")
            else:
                print(f"[checkver] 正则未匹配到内容: {cv['regex']}")
        except Exception as e:
            print(f"[checkver] 抓取失败: {e}")
    else:
        print("[checkver] 模板无 checkver（如需自动更新请补充 url+regex）")

    au = template.get("autoupdate") or {}
    ver = str(template.get("version", ""))
    if template.get("architecture"):
        # 多架构：autoupdate 逐架构模板由 --add/直链生成器负责，此处不改动
        au_ok = (au.get("architecture") or {}).get("64bit", {}).get("url", "")
        if au_ok:
            print(f"[autoupdate] 多架构模板已存在（64bit: {au_ok[:72]}…）")
        else:
            print("[autoupdate] 多架构清单缺 64bit 模板，请用 --add 生成")
    elif au.get("url"):
        tpl = au["url"]
        if "$version" in tpl:
            sub = tpl.replace("$version", ver)
            ok = sub.split("#", 1)[0] == url.split("#", 1)[0]
            print(f"[autoupdate] 替换后{'与 url 一致 (OK)' if ok else '与 url 不一致，请检查'}: {sub}")
        else:
            print("[autoupdate] 模板不含 $version，无法自动更新")
    elif ver:
        tpl = make_url_template(url, ver)
        if tpl:
            # 保留模板中已有的其他键（如 extract_dir 模板），只补充 url
            au_new = dict(template.get("autoupdate") or {})
            au_new["url"] = tpl
            template["autoupdate"] = au_new
            print(f"[autoupdate] 已自动生成模板: {tpl}")
        else:
            print("[autoupdate] URL 中未找到版本号，无法生成模板（可手动补充）")

    out_path = out_dir / f"{app_name}.json"
    if skip_bin:
        # 0 = 不建 bin/shortcuts：清掉模板内可能存在的占位，并禁止 merge 从旧清单带回
        template.pop("bin", None)
        template.pop("shortcuts", None)
        drop = tuple(set(drop) | {"bin", "shortcuts"})
    kept = merge_existing_manifest(out_path, template, drop=drop)
    if kept:
        print(f"[提示] 目标 {out_path.name} 已存在，已合并保留: {', '.join(kept)}")
    # 占位提示清理：bin/shortcuts 已由探测补全时，移除"请手动添加"占位 notes（防 merge 从旧文件带回）
    if template.get("notes") == "请手动添加 bin 和 shortcuts，或运行脚本后补充。":
        del template["notes"]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(template, f, indent=4, ensure_ascii=False)
        f.write("\n")
    if skip_bin:
        template["_bin_skipped"] = True  # 仅内存标记（文件已写盘）：供 --dl 的 finally 不恢复占位 bin
    print(f"\n[成功] 已写入: {out_path}")
    return out_path


def arch_url_hash(manifest):
    """从清单取探测用 url/hash：顶层 url 优先；多架构清单取 64bit（无 64bit 取 arm64/32bit 首个）。
    数组型 url/hash（--more 配对）取首项（主程序）。--dl/--fill-bin 多架构探测只下主架构资产。"""
    def first(u, h):
        if isinstance(u, list):
            u = u[0] if u else ""
            h = h[0] if isinstance(h, list) and h else ""
        return (u or ""), str(h or "").lower()

    url, digest = first(manifest.get("url", ""), manifest.get("hash", ""))
    if not url:
        arch = (manifest.get("architecture") or {}).get("64bit") or {}
        if arch.get("url"):
            url, digest = first(arch["url"], arch.get("hash", ""))
    if not url:
        for a in ("32bit", "arm64"):
            blk = (manifest.get("architecture") or {}).get(a) or {}
            if blk.get("url"):
                url, digest = first(blk["url"], blk.get("hash", ""))
                break
    return url, (digest[7:] if digest.startswith("sha256:") else digest)


def fill_bin_manifest(tpath, out_dir, app_name=None, select=None):
    """补全命令：接受 <manifest.json> 或 zip 下载 URL（URL 模式支持
    --version / --exe-name / --unzip / --flatten，优先复用 staging/.dl_cache/ 缓存免重复下载）。
    多架构清单自动取 64bit 主架构资产探测（bin/shortcuts/extract_dir 各架构通用）。
    用法: myscoop-update.py --fill-bin <manifest.json|zip URL> [--out-dir 目录] [--select 编号|exe名]
    不带 --select 时交互式提问（回车=第 1 个）。"""
    if str(tpath).startswith(("http://", "https://")):
        return _fill_bin_from_url(str(tpath), out_dir, app_name, select)
    template = json.loads(Path(tpath).read_text(encoding="utf-8-sig"))
    multi_arch = bool(template.get("architecture"))
    url, tmpl_digest = arch_url_hash(template)
    if not url:
        print("[错误] 清单缺少 url（多架构清单需含 64bit 分支）")
        return None
    _warn_if_prerelease(template.get("version") or version_from_link(url), "（--fill-bin）", arg_value("--name") or Path(tpath).stem)
    if multi_arch:
        print(f"[探测] 多架构清单：下载 64bit 主架构资产探测（bin/extract_dir 各架构通用）")
    if not url.lower().split("#")[0].endswith((".zip", ".7z")):
        print("[错误] --fill-bin 仅支持 zip/7z 类清单（exe 直链请用 --exe-name 重新 --add）")
        return None
    if not app_name:
        app_name = arg_value("--name") or Path(tpath).stem
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    # 优先使用 --add/--from 下载时保留的缓存包（staging/.dl_cache/{app}.zip），避免二次下载；
    # hash 能对上就用缓存；对不上或无--force-download 时重新下载并覆盖缓存
    cache_dir = FALLBACK_OUT_DIR / ".dl_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    ext = ".7z" if url.lower().endswith(".7z") else ".zip"
    tmp = cache_dir / f"{app_name}{ext}"
    use_cache = tmp.exists() and "--force-download" not in sys.argv[1:]
    if use_cache and tmpl_digest:
        use_cache = sha256_hex(tmp) == tmpl_digest
    if use_cache:
        print(f"[缓存] 使用已有压缩包 {tmp}（跳过下载）")
        digest = sha256_hex(tmp)
    else:
        print(f"[下载] {url.split('#')[0]}\n[缓存] 压缩包将保留到 {tmp}")
        try:
            download_to(url, tmp)
        except Exception as e:
            print(f"[错误] 下载失败: {e}")
            return None
        digest = sha256_hex(tmp)
    try:
        names = list_archive_files(tmp)
    except Exception as e:
        tmp.unlink(missing_ok=True)
        print(f"[错误] 无法读取压缩包: {e}")
        return None
    if tmpl_digest and tmpl_digest != digest:
        print(f"[警告] 实测 hash 与清单不一致（{digest[:16]}...），将按实测值更新")
    elif tmpl_digest:
        print(f"[hash] 与清单 hash 一致 (OK)  sha256:{digest[:16]}...")

    # 列出全部 exe（顶层优先 + 名称排序）
    exes = [n for n in names if n.lower().endswith(".exe")]
    # 过滤助手 exe（updater/uninstall/7z 等），全被过滤时保留原列表；短文件名优先
    # （教训：DotIsle 便携包内 DotIsle.Updater.exe 按字母序排第 1，主程序是 LyricIsland.exe）
    _non_helper = [n for n in exes if not _is_helper_exe(Path(n).name)]
    exes.sort(key=lambda n: (("/" in n), len(Path(n).name), n.lower()))
    if _non_helper:
        exes = sorted(_non_helper, key=lambda n: (("/" in n), len(Path(n).name), n.lower()))
    if not exes:
        tmp.unlink(missing_ok=True)
        print(f"[提示] {app_name}: 压缩包内未发现 exe（可能是脚本类应用），无法自动补 bin")
        return None
    print(f"[探测] 压缩包内可执行文件（共 {len(exes)} 个）:")
    for i, e in enumerate(exes, 1):
        print(f"    {i}: {e}")

    choice = None
    skip_bin = False
    if select:
        if select.strip() == "0":
            skip_bin = True
            print("[跳过] --select 0：不建立 bin/shortcuts")
        elif select.isdigit():
            idx = int(select) - 1
            if 0 <= idx < len(exes):
                choice = exes[idx]
            else:
                print(f"[错误] 编号超出范围（1-{len(exes)}）")
        else:
            low = select.lower()
            choice = next((e for e in exes if low in e.lower()), None)
            if not choice:
                print(f"[错误] 未找到包含 '{select}' 的 exe")
    else:
        try:
            ans = input(f"请选择主程序编号（0=不建 bin/shortcuts，1-{len(exes)}，回车默认 1）: ").strip()
            if ans == "0":
                skip_bin = True
                print("[跳过] 0：不建立 bin/shortcuts")
            elif ans:
                if ans.isdigit() and 1 <= int(ans) <= len(exes):
                    choice = exes[int(ans) - 1]
                else:
                    choice = next((e for e in exes if ans.lower() in e.lower()), None)
            else:
                choice = exes[0]
        except EOFError:
            choice = exes[0]
    if skip_bin:
        # 0 = 不建 bin/shortcuts：清占位 + 跳过 extract_dir 自动推断，直接 finalize（压缩包保留缓存）
        template.pop("bin", None)
        template.pop("shortcuts", None)
        if not template.get("hash") and not multi_arch:
            template["hash"] = "sha256:" + digest
        return finalize_direct_manifest(template, out_dir, app_name, drop=("bin", "shortcuts"),
                                        assume_digest=digest)
    if not choice:
        tmp.unlink(missing_ok=True)
        return None
    print(f"[选择] {choice}")

    # 若 exe 在子目录且该目录是唯一顶层目录 -> 自动补 extract_dir（version 模板化）
    bin_name = choice
    if "/" in choice:
        top = choice.split("/", 1)[0]
        top_files = [n for n in names if "/" not in n]
        top_dirs = {n.split("/", 1)[0] for n in names if "/" in n}
        if not top_files and top_dirs == {top}:
            tpl = re.sub(r"\d+(?:\.\d+)+", "$version", top, count=1)
            if multi_arch:
                # 多架构：extract_dir 写入 64bit 分支 + autoupdate 对应分支（各架构同名目录）
                (template.setdefault("architecture", {}).setdefault("64bit", {}))["extract_dir"] = top
                au_arch = template.setdefault("autoupdate", {}).setdefault("architecture", {})
                au_64 = au_arch.setdefault("64bit", {})
                if tpl != top:
                    au_64["extract_dir"] = tpl
                print(f"[extract_dir] {top}（已写入 architecture.64bit，模板: {au_64.get('extract_dir', top)}）")
            else:
                template["extract_dir"] = top
                au = template.setdefault("autoupdate", {})
                if tpl != top:
                    au["extract_dir"] = tpl
                print(f"[extract_dir] {top}（已设置模板: {au.get('extract_dir', top)}）")
            bin_name = choice.split("/", 1)[1]
        else:
            print(f"[警告] 压缩包结构较复杂（多目录/顶层散文件），未自动设置 extract_dir，"
                  f"bin 将使用完整相对路径 {choice}")
    template["bin"] = bin_name
    template["shortcuts"] = [[bin_name, arg_value("--shortcut-name") or app_name]]
    # 已确认主程序：移除"请手动添加 bin/shortcuts"占位提示
    if template.get("notes") == "请手动添加 bin 和 shortcuts，或运行脚本后补充。":
        del template["notes"]
    print(f"[写入] bin = {bin_name} | shortcuts 显示名 = {arg_value('--shortcut-name') or app_name}")

    # 压缩包保留在 .dl_cache 供后续复用（不删除）；多架构清单不写顶层 hash（finalize 只校验不覆盖）
    if not template.get("hash") and not multi_arch:
        template["hash"] = "sha256:" + digest
    # assume_digest：本次已实测下载 → finalize 直接复用缓存（多架构顶层无 hash，否则会再下一遍）
    return finalize_direct_manifest(template, out_dir, app_name, assume_digest=digest)


def _fill_bin_from_url(url, out_dir, app_name=None, select=None):
    """--fill-bin <zip URL> 模式：直接由下载链接生成清单——
    优先复用 staging/.dl_cache/ 缓存（免重复下载），支持：
    --version / --exe-name / --shortcut-name / --unzip / --flatten / --select，
    GitHub 链接自动补全 description/homepage/license/checkver。"""
    if not url.split("?")[0].lower().endswith((".zip", ".7z")):
        print("[错误] --fill-bin URL 模式仅支持 zip/7z 链接（exe 直链请用 --add）")
        return None
    if not app_name:
        base = url.split("?")[0].rstrip("/").split("/")[-1].split("#")[0]
        app_name = re.sub(r"[^0-9a-zA-Z._-]", "-", base) or "app"
    version = arg_value("--version")
    if not version:
        m = re.search(r"/releases/download/v?([^/]+)/", url)
        version = m.group(1) if m else (version_from_link(url) or "1.0")
    _warn_if_prerelease(version, "（--fill-bin URL）", app_name)
    template = {
        "version": version,
        "description": arg_value("--description") or "",
        "homepage": arg_value("--homepage") or "",
        "license": arg_value("--license") or "unknown",
        "url": url,
    }
    # GitHub 直链自动补全仓库信息（与 --add 直链一致）
    gm = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:/|$)", url)
    cv_url, cv_regex = arg_value("--checkver-url"), arg_value("--checkver-regex")
    if gm and not (cv_url and cv_regex):
        owner, repo = gm.group(1), gm.group(2)
        try:
            info = get_repo_info(owner, repo, "github")
            if not template["description"]:
                template["description"] = info.get("description") or ""
            if not template["homepage"]:
                template["homepage"] = info.get("homepage") or f"https://github.com/{owner}/{repo}"
            lic = info.get("license") or {}
            spdx = lic.get("spdx_id") if isinstance(lic, dict) else lic
            if spdx and spdx != "NOASSERTION" and template["license"] == "unknown":
                template["license"] = spdx
            if "checkver" not in template:
                template["checkver"] = {"github": f"https://github.com/{owner}/{repo}"}
            print(f"[仓库信息] {owner}/{repo}：已自动补全 description/homepage/license/checkver")
        except Exception as e:
            print(f"[提示] {app_name}: GitHub 仓库信息获取失败（保持用户字段）: {e}")
    if cv_url and cv_regex:
        template["checkver"] = {"url": cv_url, "regex": cv_regex}

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = FALLBACK_OUT_DIR / ".dl_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    ext = ".7z" if url.lower().endswith(".7z") else ".zip"
    tmp = cache_dir / f"{app_name}{ext}"
    if tmp.exists() and "--force-download" not in sys.argv[1:]:
        print(f"[缓存] 复用已有压缩包 {tmp}（跳过下载）")
    else:
        print(f"[下载] {url.split('#')[0]}\n[缓存] 压缩包将保留到 {tmp}")
        try:
            download_to(url, tmp)
        except Exception as e:
            print(f"[错误] 下载失败: {e}")
            return None
    try:
        names = list_archive_files(tmp)
    except Exception as e:
        tmp.unlink(missing_ok=True)
        print(f"[错误] 无法读取压缩包: {e}")
        return None
    digest = sha256_hex(tmp)
    template["hash"] = "sha256:" + digest
    print(f"[hash] sha256:{digest[:16]}...")

    exes = sorted({n for n in names if n.lower().endswith(".exe")}, key=lambda n: n.lower())
    # 过滤助手 exe（updater/uninstall/7z 等），全被过滤时保留原列表；短文件名优先
    _non_helper = [n for n in exes if not _is_helper_exe(Path(n).name)]
    if _non_helper:
        exes = sorted(_non_helper, key=lambda n: (("/" in n), len(Path(n).name), n.lower()))
    if not exes:
        print(f"[提示] {app_name}: 压缩包内未发现 exe（可能是脚本类应用），无法自动补 bin")
        return None
    print(f"[探测] 压缩包内可执行文件（共 {len(exes)} 个）:")
    for i, e in enumerate(exes, 1):
        print(f"    {i}: {e}")

    # 主程序选择：--exe-name > --select > 交互（回车=1；0=不建 bin/shortcuts）
    choice = arg_value("--exe-name")
    skip_bin = False
    if choice:
        full = next((e for e in exes if e.lower() == choice.lower()
                     or e.lower().endswith("/" + choice.lower())), None)
        if full and full.lower() != choice.lower():
            print(f"[exe-name] {choice} → 命中 {full}")
            choice = full
        elif not full:
            print(f"[提示] {app_name}: --exe-name {choice} 未在 zip 中找到精确匹配（仍按指定写入）")
    elif select:
        if select.strip() == "0":
            skip_bin = True
            print("[跳过] --select 0：不建立 bin/shortcuts")
        elif select.isdigit():
            idx = int(select) - 1
            if 0 <= idx < len(exes):
                choice = exes[idx]
            else:
                print(f"[错误] 编号超出范围（1-{len(exes)}）")
                return None
        else:
            low = select.lower()
            choice = next((e for e in exes if low in e.lower()), None)
            if not choice:
                print(f"[错误] 未找到包含 '{select}' 的 exe")
                return None
    else:
        try:
            ans = input(f"请选择主程序编号（0=不建 bin/shortcuts，1-{len(exes)}，回车默认 1）: ").strip()
            if ans == "0":
                skip_bin = True
                print("[跳过] 0：不建立 bin/shortcuts")
            elif ans:
                if ans.isdigit() and 1 <= int(ans) <= len(exes):
                    choice = exes[int(ans) - 1]
                else:
                    choice = next((e for e in exes if ans.lower() in e.lower()), None)
            else:
                choice = exes[0]
        except EOFError:
            choice = exes[0]
    if skip_bin:
        # 0 = 不建 bin/shortcuts：清占位后直接 finalize（hash 已写；drop 防旧清单占位带回）
        template.pop("bin", None)
        template.pop("shortcuts", None)
        return finalize_direct_manifest(template, out_dir, app_name, drop=("bin", "shortcuts"),
                                        assume_digest=digest)
    if not choice:
        return None
    print(f"[选择] {choice}")

    tops = sorted({n.split("/", 1)[0] for n in names if "/" in n})
    top_files = [n for n in names if "/" not in n]
    single_top = len(tops) == 1 and bool(tops[0]) and not top_files
    if "--unzip" in sys.argv[1:]:
        # 无条件解压拍平一层（不检测 exe，内部层级保留），bin 补全子路径
        if single_top:
            template["pre_install"] = [UNZIP_PRE_INSTALL]
            sub = strip_top_dir(locate_exe_subpath(names, Path(choice).name), tops[0]) if "/" in choice else None
            bin_name = f"{sub}/{Path(choice).name}" if sub else Path(choice).name
            print(f"[unzip] 唯一顶层目录「{tops[0]}」：已添加无条件解压拍平，bin = {bin_name}")
            if "--flatten" in sys.argv[1:]:
                print("        --flatten 被忽略（--unzip 优先）")
        else:
            print(f"[警告] --unzip 仅支持唯一顶层目录（当前 {len(tops)} 个目录/顶层有散文件），"
                  f"未加拍平，bin 用完整相对路径")
            bin_name = choice
    elif "--flatten" in sys.argv[1:]:
        # 带 exe 守卫拍平（与 --add 直链默认一致）
        if single_top:
            template["pre_install"] = [FLATTEN_PRE_INSTALL]
            bin_name = Path(choice).name
            print(f"[flatten] 唯一顶层目录「{tops[0]}」：已添加守卫拍平 pre_install，bin = {bin_name}")
        else:
            print(f"[警告] --flatten 仅支持唯一顶层目录（当前 {len(tops)} 个目录/顶层有散文件），本次未加拍平")
            bin_name = choice
    else:
        # 既有 extract_dir 方案（不拍平）
        bin_name = choice
        if "/" in choice:
            top = choice.split("/", 1)[0]
            top_dirs = {n.split("/", 1)[0] for n in names if "/" in n}
            if not top_files and top_dirs == {top}:
                template["extract_dir"] = top
                bin_name = choice.split("/", 1)[1]
                au = template.setdefault("autoupdate", {})
                tpl = re.sub(r"\d+(?:\.\d+)+", "$version", top, count=1)
                if tpl != top:
                    au["extract_dir"] = tpl
                print(f"[extract_dir] {top}（已设置模板: {au.get('extract_dir', top)}）")
            else:
                print(f"[警告] 压缩包结构较复杂（多目录/顶层散文件），未自动设置 extract_dir，"
                      f"bin 将使用完整相对路径 {choice}")
    template["bin"] = bin_name
    template["shortcuts"] = [[bin_name, arg_value("--shortcut-name") or app_name]]
    print(f"[写入] bin = {bin_name} | shortcuts 显示名 = {arg_value('--shortcut-name') or app_name}")
    return finalize_direct_manifest(template, out_dir, app_name, assume_digest=digest)


def probe_installer_exes(tmp, app_name):
    """静默安装 Inno 安装器到临时目录，收集真实 exe 后自动卸载回滚。
    返回**相对路径**列表（顶层即文件名，子目录形如 `bin\\xxx.exe`——入口常在子目录，
    如 sunpack 的 `bin\\sunpack.exe`；写进 bin/shortcuts 时直接用这个相对路径）；
    不含 unins000.exe；失败/回滚异常不影响流程。"""
    import subprocess
    import shutil
    work = FALLBACK_OUT_DIR / ".probe_tmp" / app_name
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    exes = []
    _LAST_PROBE_IME_TAGS.clear()          # 清掉上次探测的残留
    try:
        r = subprocess.run([str(tmp), "/VERYSILENT", "/NORESTART", f"/DIR={work}"],
                           capture_output=True, timeout=600)
        if r.returncode != 0:
            print(f"[警告] 静默安装退出码 {r.returncode}，安装目录可能不完整")
        # 用相对路径而非纯文件名：否则子目录入口（bin\xxx.exe）会被写成顶级 bin=xxx.exe，
        # 安装后根目录没有该文件 → 建 shim 失败
        exes = sorted({str(p.relative_to(work)) for p in work.rglob("*.exe")
                       if not _is_helper_exe(p.name)},
                      key=lambda n: (("\\" in n or "/" in n), n.lower()))
        # 输入法类：趁**回滚前**抓本次安装注册的 TSF（InprocServer32 指向 work）
        _capture_probe_ime_tags(work)
    except subprocess.TimeoutExpired:
        print("[错误] 静默安装超时，已中止")
    finally:
        un = work / "unins000.exe"
        try:
            if un.exists():
                subprocess.run([str(un), "/VERYSILENT"], capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            pass
        shutil.rmtree(work, ignore_errors=True)
    return exes


def probe_exe(src, app_name=None):
    """--exe-name <下载URL 或 本地exe路径>：探测 Inno 安装器解包后的真实 exe 名。
    流程：下载（安装包保留到 staging/.dl_cache/ 供复用）→ Inno 特征检测 →
    - 非 Inno（便携 exe）：直接提示 bin 用文件名即可，不做静默安装；
    - Inno：静默安装到临时目录 → 列出真实 exe → 自动卸载回滚。
    用法: myscoop-update.py --exe-name <url|本地文件> [--name 应用名]（旧名 --probe-exe 兼容）"""
    url = str(src)
    if not app_name:
        app_name = arg_value("--name") or Path(url.split("#")[0].split("?")[0]).stem or "probe"
    is_local = not url.lower().startswith(("http://", "https://"))
    if not is_local and not url.split("?")[0].lower().endswith(".exe"):
        print(f"[提示] {app_name}: 链接不是 .exe（不适用探测），按 --add 直链处理即可")
        return None
    if is_local and not Path(url).exists():
        print("[错误] 本地文件不存在")
        return None
    if is_local:
        tmp = Path(url)
        print(f"[本地] 使用已有文件: {tmp}")
    else:
        cache_dir = FALLBACK_OUT_DIR / ".dl_cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        ext = Path(url.split("?")[0]).suffix or ".exe"
        tmp = cache_dir / f"{app_name}{ext}"
        print(f"[下载] {url.split('#')[0]}\n[缓存] 安装包将保留到 {tmp}")
        try:
            download_to(url, tmp)
        except Exception as e:
            print(f"[错误] 下载失败: {e}")
            return None
    print(f"[hash] sha256:{sha256_hex(tmp)[:16]}...")
    inno = is_innosetup(tmp)
    nsis = is_nsis(tmp) if not inno else False
    if not inno and not nsis:
        print(f"[便携exe] 未检测到安装器特征（Inno/NSIS）——此类直接可运行无需解包，"
              f"bin 用文件名（{tmp.name}）即可，配合 --exe-name 指定生成清单")
        return tmp
    if inno:
        print("[InnoSetup] 检测到安装器，开始静默安装探测…")
        exes = probe_installer_exes(tmp, app_name)
        comment = "Inno 会自动写 innosetup:true"
    else:
        print("[NSIS] 检测到 NSIS 安装器，开始 7z 解包探测…（无需真安装）")
        exes, _self_managing = probe_nsis_exes(tmp, app_name)
        if _self_managing:
            print(f"        [提示] {app_name}: 载荷含 installer-helper：自管理式安装器，建议走 --add --dl 自动生成 script 形态")
        comment = "NSIS 请配合 --add 自动生成的 pre_install 解包"
    if exes:
        roots = [e for e in exes if (tmp.parent / e).exists() or True]
        print(f"[探测] 安装后的真实 exe（{len(exes)} 个）:")
        for i, e in enumerate(exes, 1):
            print(f"    {i}: {e}")
        print(f"→ 请用 --exe-name <上选主程序名> 重新 --add 生成清单（{comment}）")
    else:
        print(f"[提示] {app_name}: 未发现 exe（可能为服务/驱动类或解包失败）")
    print("[回滚] 临时文件已清理")
    return tmp


def add_direct_url(url, app_name=None):
    """非 GitHub 直链新增：由下载链接 + 可选参数组装模板后补全。
    支持 --version / --checkver-url / --checkver-regex / --exe-name /
        --shortcut-name / --homepage / --description / --license / --out-dir"""
    if not app_name:
        base = url.split("?")[0].rstrip("/").split("/")[-1].split("#")[0]
        app_name = re.sub(r"[^0-9a-zA-Z._-]", "-", base) or "app"
    template = {
        "version": arg_value("--version") or "1.0",
        "description": arg_value("--description") or "",
        "homepage": arg_value("--homepage") or "",
        "license": arg_value("--license") or "unknown",
        "url": url,
    }
    cv_url, cv_regex = arg_value("--checkver-url"), arg_value("--checkver-regex")
    if cv_url and cv_regex:
        template["checkver"] = {"url": cv_url, "regex": cv_regex}

    # 若直链属于 GitHub 仓库（github.com/{owner}/{repo}/releases/...），自动获取仓库信息补全
    # （description/homepage/license/checkver.github），网络失败时保持用户字段不阻断
    gm = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:/|$)", url)
    if gm and not (cv_url and cv_regex):
        owner, repo = gm.group(1), gm.group(2)
        try:
            info = get_repo_info(owner, repo, "github")
            if not template["description"]:
                template["description"] = info.get("description") or ""
            if not template["homepage"]:
                template["homepage"] = info.get("homepage") or f"https://github.com/{owner}/{repo}"
            lic = info.get("license") or {}
            spdx = lic.get("spdx_id") if isinstance(lic, dict) else lic
            if spdx and spdx != "NOASSERTION" and template["license"] == "unknown":
                template["license"] = spdx
            if "checkver" not in template:
                template["checkver"] = {"github": f"https://github.com/{owner}/{repo}"}
            print(f"[仓库信息] {owner}/{repo}：已自动补全 description/homepage/license/checkver")
        except Exception as e:
            print(f"[提示] {app_name}: GitHub 仓库信息获取失败（保持用户字段）: {e}")
    exe_name = arg_value("--exe-name")
    if exe_name:
        template["bin"] = exe_name
        template["shortcuts"] = [[exe_name, arg_value("--shortcut-name") or app_name]]
    out_dir = arg_value("--out-dir") or FALLBACK_OUT_DIR
    return finalize_direct_manifest(template, out_dir, app_name)


def extract_installer_links(html, page_url):
    """从下载页提取安装包直链（绝对化），按 exe > zip > 其他 排序。
    href 抓不到时回退扫描裸 URL（搜狗等站的链接写在 JS 字符串里）。"""
    from urllib.parse import urljoin
    found = re.findall(r'href=["\']([^"\']+\.(?:exe|msi|zip|7z))(?:\?[^"\']*)?["\']', html, re.I)
    if not found:
        found = re.findall(r'https?://[^\s"\'<>]+\.(?:exe|msi|zip|7z)(?:\?[^\s"\'<>]*)?', html)
    seen, out = set(), []
    for l in found:
        absl = urljoin(page_url, l.strip())
        if absl not in seen:
            seen.add(absl)
            out.append(absl)

    def key(u):
        e = u.rsplit(".", 1)[-1].lower()
        return (0 if e == "exe" else 1 if e == "zip" else 2, u)

    return sorted(out, key=key)


def version_from_link(url):
    """从安装包链接/文件名提取版本号，如 PixPin_win_3.5.5.1.exe -> 3.5.5.1。
    拒绝\"前后都是字母数字\"的伪版本（如 lzma2603.7z 里的 2603.7）。"""
    for m in re.finditer(r"\d+\.\d+(?:\.\d+)*", url):
        before = url[m.start() - 1] if m.start() > 0 else ""
        after = url[m.end()] if m.end() < len(url) else ""
        if before.isalnum() and after.isalnum():
            continue  # 前/后夹在字符中间，如 2603.7z 的 2603.7
        return m.group(1) if m.groups() else m.group(0)
    return None


def checkver_regex_from_link(url, version):
    r"""由链接生成 checkver 正则，按优先级：文件名版本 > URL 路径版本 > 通用。
    PixPin_win_3.5.5.1.exe -> PixPin_win_([\d.]+)\.exe
    .../download/26.03/7z2603-x64.exe -> .../download/([\d.]+)/7z2603-x64.exe"""
    fname = url.rsplit("/", 1)[-1]
    if version in fname:
        pos = fname.find(version)
        return re.escape(fname[:pos]) + r"([\d.]+)" + re.escape(fname[pos + len(version):])
    pos = url.find(version)
    if pos >= 0:
        return re.escape(url[:pos]) + r"([\d.]+)" + re.escape(url[pos + len(version):])
    return r"([\d.]+)"


def best_link(links):
    """择优：版本最大优先；同版本时 exe > zip、通用/x64 > x86 > arm64"""
    best = None
    for l in links:
        v = version_from_link(l)
        if not v:
            continue
        vt = tuple(int(x) for x in v.split("."))
        lower = l.lower()
        arch = 2 if re.search(r"arm64|aarch64|(?:^|[-._])arm(?:[-._]|$)", lower) else (
            1 if ("x86" in lower or "32bit" in lower or "ia32" in lower) else 0)
        ext = 0 if lower.rsplit(".", 1)[-1] in ("exe", "msi") else 1
        # 版本越大越好；ext/arch 偏好越小越好 → 取负参与比较
        rank = (vt, -ext, -arch)
        if best is None or rank > best[0]:
            best = (rank, l)
    return best[1] if best else links[0]


def add_page_mode(page_url, app_name=None):
    """下载页新增：抓页面 -> 提取安装包链接与版本 -> 组装模板生成 manifest"""
    try:
        html = fetch_text(page_url, headers=PAGE_UA)
    except Exception as e:
        print(f"[错误] 页面抓取失败: {e}")
        return None
    links = extract_installer_links(html, page_url)
    if not links:
        print("[错误] 页面中未找到安装包链接（.exe/.msi/.zip/.7z）")
        return None
    print(f"[页面] {page_url}")
    for i, l in enumerate(links, 1):
        print(f"        链接{i}: {l}")

    link = best_link(links)  # exe 优先 + 版本最大（页面常含历史多版本，如 Vivaldi）
    version = version_from_link(link) or arg_value("--version") or "1.0"
    print(f"[提取] 选用: {link}")
    print(f"[提取] 版本: {version}")
    if not app_name:
        base = link.split("?")[0].split("#")[0].rstrip("/").split("/")[-1]
        app_name = re.sub(r"[^0-9a-zA-Z._-]", "-", base) or "app"
    template = {
        "version": version,
        "description": arg_value("--description") or "",
        "homepage": arg_value("--homepage") or page_url,
        "license": arg_value("--license") or "unknown",
        "url": link,
        "checkver": {
            "url": page_url,
            "regex": checkver_regex_from_link(link, version),
        },
    }
    exe_name = arg_value("--exe-name")
    if exe_name:
        template["bin"] = exe_name
        template["shortcuts"] = [[exe_name, arg_value("--shortcut-name") or app_name]]
    out_dir = arg_value("--out-dir") or FALLBACK_OUT_DIR
    return finalize_direct_manifest(template, out_dir, app_name)


def _parse_readme_table(text, heading):
    """解析 README 中 heading 下的清单表格：返回 (rows, problems)。
    rows = [(序号, 行文本)]；problems = 结构问题（数据行位置 / 缺序号）。
    只认"表头 → 分隔行 → 数据行"的标准结构：表头之前或表头与分隔行之间出现的表格行会被记入 problems
    （防止把新行插到表头之前这种"行数对得上但表已破"的情况漏过）。"""
    problems = []
    # 允许标题带层级序号（如 "### 2.1 第三方官方…"），匹配时忽略序号前缀
    parts = heading.split(" ", 1)
    if len(parts) == 2:
        hashes, title = parts
        prefix = r"(?:(?:[一二三四五六七八九十]+、)|(?:\d+(?:\.\d+)*\s+))?"
        pat = r"^" + re.escape(hashes) + r"\s+" + prefix + re.escape(title) + r"\s*$"
    else:
        pat = r"^" + re.escape(heading) + r"\s*$"
    m = re.search(pat, text, re.M)
    if not m:
        return [], [f"未找到章节「{heading}」"]
    rest = text[m.end():]
    nxt = re.search(r"^#{2,3} ", rest, re.M)
    block = rest[:nxt.start()] if nxt else rest
    lines = block.splitlines()

    hdr_i = next((i for i, l in enumerate(lines) if l.startswith("|") and "安装命令" in l), None)
    if hdr_i is None:
        return [], [f"「{heading}」下未找到表头（含「安装命令」的 | 行）"]
    sep_i = next((i for i in range(hdr_i + 1, len(lines))
                  if re.match(r"^\|[\s\-|:]+\|?\s*$", lines[i])), None)
    if sep_i is None:
        return [], [f"「{heading}」表头后未找到分隔行（|---|）"]

    rows = []
    for i, l in enumerate(lines):
        if not l.startswith("|") or i in (hdr_i, sep_i):
            continue
        if i < sep_i:
            problems.append(f"「{heading}」表头之前/之中出现表格行（应表头→分隔行→数据行）: {l[:60]}")
            continue
        mm = re.match(r"^\|\s*(\d+)\s*\|(.*)$", l)
        if not mm:
            problems.append(f"「{heading}」数据行缺少序号: {l[:60]}")
            continue
        rows.append((int(mm.group(1)), l))
    idxs = [i for i, _ in rows]
    if idxs != list(range(1, len(rows) + 1)):
        problems.append(f"「{heading}」序号不连续/有重复：{idxs[:12]}{' …' if len(idxs) > 12 else ''}"
                        f"（应为 1..{len(rows)}）")
    return rows, problems


def check_consistency():
    """校验 README 两张表 ↔ bucket/*.json ↔ progress.md 计数 是否一致（SKILL 铁律18 自动化）。
    返回 True=全部一致，False=有偏差。"""
    repo_root = Path(__file__).resolve().parent
    bucket = sorted(p.stem for p in BUCKET_DIR.glob("*.json"))
    ok = True

    text = (repo_root / "README.md").read_text(encoding="utf-8-sig")

    t3_rows, t3_problems = _parse_readme_table(text, "### 第三方官方（引用原项目 Release）")
    t1_rows, t1_problems = _parse_readme_table(text, "### 本地维护（自托管 Release）")
    t3 = [l for _, l in t3_rows]
    t1 = [l for _, l in t1_rows]

    # 结构校验：数据行必须在分隔行之后；序号必须是 1..N 连续（问题由 _parse_readme_table 返回）
    struct = list(t3_problems) + list(t1_problems)

    readme_names = set()
    for line in t3 + t1:
        mm = re.search(r"scoop install\s+([\w.@/+-]+)", line)
        if mm:
            readme_names.add(mm.group(1).split("@")[0].split("/")[-1])

    total = len(bucket)
    print("== 一致性校验（README ↔ bucket ↔ progress）==")
    if len(t3) + len(t1) != total:
        ok = False
        print(f"  [不一致] README 表行数 {len(t3)}+{len(t1)}={len(t3)+len(t1)} != bucket 清单数 {total}")
    else:
        print(f"  README 表行数 {len(t3)}+{len(t1)} == bucket 清单数 {total} ✓")

    if struct:
        ok = False
        print("  [结构] 表格结构/序号问题:")
        for p in struct:
            print(f"      {p}")
    else:
        print("  表格结构（数据行紧随分隔行 + 序号 1..N）✓")

    miss = sorted(set(bucket) - readme_names)
    extra = sorted(readme_names - set(bucket))
    if miss:
        ok = False
        print(f"  [缺行] 清单未出现在 README 表中: {', '.join(miss)}")
    if extra:
        ok = False
        print(f"  [多余] README 表中有 bucket 里没有的条目: {', '.join(extra)}")
    if not miss and not extra:
        print("  README 条目与 bucket 清单一一对应 ✓")

    p = repo_root / ".claude" / "skills-myscoop" / "progress.md"
    if p.exists():
        pt = p.read_text(encoding="utf-8-sig")
        m = re.search(r"^## 当前状态.*?(?=^## )", pt, re.M | re.S)
        sect = m.group(0) if m else pt

        def num(label):
            mm = re.search(re.escape(label) + r"[^0-9\n]*?(\d+)", sect)
            return int(mm.group(1)) if mm else None

        for label, exp in (("收录软件总数", total),
                           ("本地维护（自托管 Release）", len(t1)),
                           ("第三方官方（引用原项目 Release）", len(t3))):
            got = num(label)
            if got != exp:
                ok = False
                print(f"  [不一致] progress「{label}」= {got}，应为 {exp}")
            else:
                print(f"  progress「{label}」= {got} ✓")
    print("== 结果: " + ("全部一致 ✓" if ok else "存在不一致 ✗（见上）") + " ==")
    return ok


def _readme_git_date(app_file, first):
    """清单文件的首次/最近提交日期（YYYY-MM-DD）；无 git 历史（未提交/浅克隆）返回 None。"""
    import subprocess
    args = ["git", "log"]
    args += ["--diff-filter=A", "-1"] if first else ["-1"]
    args += ["--format=%ad", "--date=short", "--", str(BUCKET_DIR / app_file)]
    try:
        out = subprocess.run(args, capture_output=True, text=True,
                             cwd=BUCKET_DIR.parent, timeout=30).stdout.strip()
        return out or None
    except Exception:
        return None


def sync_readme_after_update(updated_files):
    """更新后同步 README 软件表，免去再跑一次 tools/sync_readme_versions.py。

    - 版本列：仅第三方官方表 = 清单 version 原样
    - 创建列：两表 = 清单首次提交日期（git log --diff-filter=A）
    - 更新列：本次真正变更的清单 = 今天（这些文件随后会被提交，与提交日期一致）；
      其余 = 最近提交日期
    幂等：无差异不写文件；任一异常只警告，不影响清单更新结果。
    """
    from datetime import date
    today = date.today().isoformat()
    names = set(updated_files)
    readme = BUCKET_DIR.parent / "README.md"
    try:
        lines = readme.read_text(encoding="utf-8-sig").splitlines()
    except Exception as e:
        print(f"  [README] 读取失败，跳过同步: {e}")
        return
    new_lines = list(lines)
    in_third = False
    changed = 0
    for i, line in enumerate(lines):
        if re.match(r"^### (?:\d+(?:\.\d+)*\s+)?第三方官方", line):
            in_third = True
            continue
        if re.match(r"^### (?:\d+(?:\.\d+)*\s+)?本地维护", line):
            in_third = False
            continue
        if not re.match(r"^\|\s*\d+\s*\|", line):
            continue
        m = re.search(r"`scoop install ([a-z0-9._-]+)(?:@[^`\s]+)?`", line)
        if not m:
            continue
        app = m.group(1)
        mf = f"{app}.json"
        mp = BUCKET_DIR / mf
        if not mp.exists():
            continue
        cells = [c.strip() for c in line.split("|")]
        while len(cells) < 8:
            cells.append("")
        edits = []
        if in_third:
            try:
                ver = str(json.loads(mp.read_text(encoding="utf-8-sig")).get("version") or "")
            except Exception:
                ver = ""
            if ver and cells[5] != ver:
                edits.append((5, ver))
        created = _readme_git_date(mf, True) or today
        updated = today if (mf in names or app in names) else (_readme_git_date(mf, False) or today)
        if cells[6] != created:
            edits.append((6, created))
        if cells[7] != updated:
            edits.append((7, updated))
        if edits:
            tag = "第三方" if in_third else "本地"
            print(f"  [README] {tag} {app}: " + ", ".join(
                f"{'版本' if idx == 5 else '创建' if idx == 6 else '更新'}→{v}" for idx, v in edits))
            changed += 1
            for idx, v in edits:
                cells[idx] = v
            new_lines[i] = "| " + " | ".join(cells[1:8]) + " |"
    if changed:
        readme.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        print(f"  [README] 版本/日期列已同步 {changed} 行")
    else:
        print("  [README] 版本/日期列无需更新")


def main():
    args = sys.argv[1:]
    dry_run = "--dry-run" in args
    all_mode = "--all" in args
    add_idx = args.index("--add") if "--add" in args else -1

    # --check：一致性校验（README 两表 ↔ bucket 清单 ↔ progress 计数），不一致非零退出
    if "--check" in args:
        sys.exit(0 if check_consistency() else 1)

    # --exe-name <url|本地exe>：探测 Inno 安装器解包后的真实 exe 名（便携 exe 直接提示）
    # （命令置首使用；旧名 --probe-exe 兼容）
    if args and args[0] in ("--exe-name", "--probe-exe"):
        src = args[1] if len(args) > 1 else None
        if not src:
            print("用法: python3 myscoop-update.py --exe-name <下载URL|本地exe路径> [--name 应用名]")
            sys.exit(1)
        result = probe_exe(src, arg_value("--name"))
        sys.exit(0 if result else 1)

    # --ime-hooks [关键词]：列出本机已注册的 TSF 输入法，并打印可粘进清单的
    # post_install / post_uninstall 登记钩子（收录输入法类清单用；也用于排查语言栏缺失）
    if args and args[0] == "--ime-hooks":
        kw = next((a for a in args[1:] if not a.startswith("--")), None)
        sys.exit(0 if print_ime_hooks(kw) else 1)

    # --installer-mode <清单.json...|--all>：存量清单迁移为 installer 模式（注册型软件修复形态）
    if "--installer-mode" in args:
        im_pos = args.index("--installer-mode")
        rest = args[im_pos + 1:]
        if rest and rest[0] == "--all":
            targets = sorted(BUCKET_DIR.glob("*.json"))
        else:
            targets = [Path(a) for a in rest if a and not a.startswith("--")]
            if not targets:
                print("用法: python3 myscoop-update.py --installer-mode <清单.json...|--all> [--dry-run]")
                sys.exit(1)
            targets = [t if t.exists() else BUCKET_DIR / t.name for t in targets]
        n = 0
        for t in targets:
            try:
                if migrate_installer_mode(t, dry_run=dry_run):
                    n += 1
            except Exception as e:
                print(f"  [错误] {t}: {e}")
        print(f"=== 迁移完成 {n} 个 ===")
        sys.exit(0)

    # --fill-bin <清单.json>：下载 zip 探测 exe，由用户指定主程序，补全 bin/shortcuts
    if "--fill-bin" in args:
        fb_pos = args.index("--fill-bin")
        tpath = args[fb_pos + 1] if fb_pos + 1 < len(args) else None
        if not tpath:
            print("用法: python3 myscoop-update.py --fill-bin <manifest.json|zip下载URL> [--name 应用名] "
                  "[--select 编号|exe名] [--version 版本号] [--exe-name 主程序名] "
                  "[--unzip|--flatten] [--out-dir 输出目录]")
            sys.exit(1)
        result = fill_bin_manifest(tpath, arg_value("--out-dir") or FALLBACK_OUT_DIR,
                                   arg_value("--name"), arg_value("--select"))
        sys.exit(0 if result else 1)

    # --from <模板.json>：非 GitHub 直链模板补全（下载算 hash + 检测 + 校验）
    if "--from" in args:
        from_pos = args.index("--from")
        tpath = args[from_pos + 1] if from_pos + 1 < len(args) else None
        if not tpath:
            print("用法: python3 myscoop-update.py --from <manifest模板.json> [--name 应用名] [--out-dir 输出目录]")
            sys.exit(1)
        try:
            template = json.loads(Path(tpath).read_text(encoding="utf-8-sig"))
        except Exception as e:
            print(f"[错误] 模板解析失败: {e}")
            sys.exit(1)
        app_name = arg_value("--name") or Path(tpath).stem
        out_dir = arg_value("--out-dir") or FALLBACK_OUT_DIR
        result = finalize_direct_manifest(template, out_dir, app_name)
        sys.exit(0 if result else 1)

    args = [a for a in args if not a.startswith("--")]

    # --add 模式：GitHub/Gitee 仓库 → 原有流程；非仓库 http(s) 链接 → 直链模式
    if add_idx >= 0:
        add_args = sys.argv[1:]
        add_pos = add_args.index("--add")
        if add_pos + 1 >= len(add_args):
            print("用法: python3 myscoop-update.py --add <github-url|下载链接> [--name 应用名] [...其他选项]")
            sys.exit(1)
        target = add_args[add_pos + 1]
        app_name = arg_value("--name")
        platform, _o, _r = parse_repo_url(target)
        if platform:
            result = add_manifest(target, app_name, more="--more" in add_args)
        elif target.startswith(("http://", "https://")):
            if re.search(r"\.(?:exe|msi|zip|7z)(?:[?#]|$)", target, re.I):
                result = add_direct_url(target, app_name)
            else:
                result = add_page_mode(target, app_name)
        else:
            print(f"[错误] 无法解析 URL: {target}")
            result = None
        sys.exit(0 if result else 1)

    # 更新模式
    if all_mode:
        paths = sorted(BUCKET_DIR.glob("*.json"))
    elif args:
        paths = [Path(a) for a in args]
        for i, p in enumerate(paths):
            if not p.exists():
                alt = BUCKET_DIR / p.name
                if alt.exists():
                    paths[i] = alt
                else:
                    print(f"文件不存在: {p}")
                    sys.exit(1)
    else:
        print(__doc__)
        sys.exit(0)

    updated = []
    errors = []
    for path in paths:
        try:
            result = update_manifest(path, dry_run=dry_run)
            if result:
                updated.append(result)
        except Exception as e:
            print(f"  [异常] {path.name}: {e}")
            if not dry_run:
                import traceback
                traceback.print_exc()
            errors.append(path.name)

    print()
    if dry_run:
        print(f"=== 共 {len(updated)} 个可更新 ===")
    else:
        print(f"=== 已更新 {len(updated)} 个 ===")
    for u in updated:
        print(f"  {u['manifest']}: {u['old']} → {u['new']}")
    if not dry_run:
        # 更新完清单顺手同步 README（版本列 + 创建/更新日期列），省一次单独调用
        sync_readme_after_update({u["manifest"] for u in updated})
    if errors:
        print(f"=== 异常 {len(errors)} 个: {', '.join(errors)} ===")
        sys.exit(1)


if __name__ == "__main__":
    main()
