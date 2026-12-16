#!/usr/bin/env bash
# Upload the website to the web host over ssh.
#
#   ./deploy.sh             upload new and changed files
#   ./deploy.sh --dry-run   show what would be uploaded, change nothing
#   ./deploy.sh --delete    also remove pages and photos on the host that were
#                           removed here (try it with --dry-run first)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

options=()
for arg in "$@"; do
  case $arg in
    --dry-run|--delete) options+=("$arg") ;;
    *) sed -n '2,7s/^# \{0,1\}//p' "${BASH_SOURCE[0]}"; exit 2 ;;
  esac
done

if [[ ! -f deploy.conf ]]; then
  echo "No deploy.conf found. Copy deploy.conf.example to deploy.conf and fill it in." >&2
  exit 1
fi
source ./deploy.conf
: "${DEPLOY_HOST:?is not set in deploy.conf}"
: "${DEPLOY_USER:?is not set in deploy.conf}"
: "${DEPLOY_DIR:?is not set in deploy.conf}"

# Upload only the website itself: top-level pages, the shared folders, and any
# folder that has an index.html. Everything else here (old_site, _tools, this
# script, ...) is private and must never be sent.
items=(index.html favicon.ico robots.txt sitemap.xml assets photos)
for page in */index.html; do
  folder=${page%/index.html}
  case $folder in
    old_site|_*|assets|photos) ;;
    *) items+=("$folder") ;;
  esac
done

ssh_command="ssh -p ${DEPLOY_PORT:-22}"
[[ -n ${DEPLOY_KEY:-} ]] && ssh_command+=" -i '$DEPLOY_KEY'"

rsync -rltvz --chmod=D755,F644 ${options[@]+"${options[@]}"} \
  -e "$ssh_command" "${items[@]}" "$DEPLOY_USER@$DEPLOY_HOST:${DEPLOY_DIR%/}/"
