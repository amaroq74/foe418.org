#!/usr/bin/env bash
# Rebuild the site and upload it to the web host over ssh.
#
#   ./deploy.sh             upload new and changed files
#   ./deploy.sh --dry-run   show what would be uploaded, change nothing
#   ./deploy.sh --delete    also remove files on the host that are not in site/
#                           (try it with --dry-run first)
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

# The original photos are not in git. Without them, upload site/ as committed.
if [[ -d old_site/foe418.org/wp-content/gallery ]]; then
  python3 build.py
else
  echo "Original photos not found; uploading site/ without rebuilding."
fi
[[ -f site/index.html ]] || { echo "site/index.html is missing; nothing uploaded." >&2; exit 1; }

ssh_command="ssh -p ${DEPLOY_PORT:-22}"
[[ -n ${DEPLOY_KEY:-} ]] && ssh_command+=" -i '$DEPLOY_KEY'"

# .well-known (https certificates) and .htaccess belong to the host: never deleted.
rsync -rltvz --chmod=D755,F644 \
  --exclude=/.well-known --exclude=/.htaccess --exclude=/cgi-bin \
  ${options[@]+"${options[@]}"} \
  -e "$ssh_command" site/ "$DEPLOY_USER@$DEPLOY_HOST:${DEPLOY_DIR%/}/"
