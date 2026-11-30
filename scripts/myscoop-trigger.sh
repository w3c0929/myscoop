#!/bin/bash
# myscoop-trigger.sh — 用服务器 cron 定时触发 GitHub Actions 的 workflow_dispatch
#
# 背景：GitHub 自带 schedule 常延迟 5-10 小时；服务器 cron 可以准时触发。
# 适用：Fork 本仓库后，希望每 4 小时准时运行 .github/workflows/auto-update.yml。
#
# 使用前修改下面 6 个变量（默认值可直接用，但 REPO 必须改）：
#   REPO        你的 GitHub 仓库，格式 用户名/仓库名
#   WORKFLOW    工作流文件名（默认 auto-update.yml）
#   REF         分支名（默认 main）
#   TOKEN_FILE  存放 GitHub PAT 的文件，一行，无空格（默认 /root/.config/myscoop/token）
#   LOG         日志文件（默认 /var/log/myscoop-trigger.log）
#   LOCK        锁文件（默认 /var/lock/myscoop-trigger.lock）
#
# PAT 权限：细粒度 token 勾选目标仓库的 Actions: Read and write；
#           或经典 token 勾选 repo 权限。
#
# 部署：
#   install -m 755 scripts/myscoop-trigger.sh /usr/local/bin/myscoop-trigger.sh
#   mkdir -p /root/.config/myscoop
#   printf '%s' '<你的 GitHub PAT>' > /root/.config/myscoop/token
#   chmod 600 /root/.config/myscoop/token
#   crontab -e    # 添加：20 */4 * * * /usr/local/bin/myscoop-trigger.sh >/dev/null 2>&1
#
# 手动测试：
#   /usr/local/bin/myscoop-trigger.sh; tail -n 5 /var/log/myscoop-trigger.log
#
# 注意：cron 使用服务器本地时区；GitHub Actions 页面显示 UTC。
#       token 只保存在服务器，不要提交到仓库。

set -uo pipefail

REPO="owner/repo"                       # TODO: 改成你的仓库，例如 yourname/myscoop
WORKFLOW="auto-update.yml"
REF="main"
TOKEN_FILE="/root/.config/myscoop/token"
LOG="/var/log/myscoop-trigger.log"
LOCK="/var/lock/myscoop-trigger.lock"

log() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }

if [ ! -r "$TOKEN_FILE" ]; then
  log "ERROR token 文件不存在: $TOKEN_FILE"
  exit 1
fi

TOKEN=$(tr -d ' \r\n\t' < "$TOKEN_FILE")
if [ -z "$TOKEN" ]; then
  log "ERROR token 为空"
  exit 1
fi

exec 9>"$LOCK"
if ! flock -n 9; then
  log "SKIP 已有实例在运行"
  exit 0
fi

RESP=$(curl -sS --max-time 30 -w '\n%{http_code}' -X POST \
  -H "Accept: application/vnd.github+json" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  "https://api.github.com/repos/$REPO/actions/workflows/$WORKFLOW/dispatches" \
  -d "{\"ref\":\"$REF\"}" 2>&1)

CODE=$(printf '%s' "$RESP" | tail -n1)
BODY=$(printf '%s' "$RESP" | sed '$d')

case "$CODE" in
  204) log "OK 已触发 $WORKFLOW@$REF" ;;
  401) log "FAIL 401 token 无效或过期" ;;
  403) log "FAIL 403 权限不足（需 Actions: write） body=$BODY" ;;
  404) log "FAIL 404 仓库或 workflow 不存在 body=$BODY" ;;
  *)   log "FAIL http=$CODE body=$BODY" ;;
esac

# 日志保留最近 2000 行
if [ -f "$LOG" ]; then
  tail -n 2000 "$LOG" > "$LOG.tmp" 2>/dev/null && mv "$LOG.tmp" "$LOG"
fi

[ "$CODE" = "204" ] && exit 0 || exit 1
