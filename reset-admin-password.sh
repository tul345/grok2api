#!/usr/bin/env bash
set -euo pipefail

base=/root/api-deploy/grok2api/grok2api-v3-migration
runtime="$base/runtime"
config="$runtime/config.yaml"
data="$runtime/data"
container=grok2api

read -r -s -p 'New Grok2API v3 admin password: ' new_password
printf '\n'
read -r -s -p 'Confirm new password: ' confirmed_password
printf '\n'

if [ "$new_password" != "$confirmed_password" ]; then
  echo 'Passwords do not match.' >&2
  exit 2
fi
if [ "${#new_password}" -lt 12 ]; then
  echo 'Use at least 12 characters.' >&2
  exit 2
fi

python3 - "$data/backend.db" <<'PY'
import sqlite3, sys
db = sqlite3.connect(sys.argv[1])
for table in ("provider_accounts", "account_credentials", "client_keys"):
    count = db.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
    if count:
        raise SystemExit(f'Reset refused: {table} is not empty.')
PY

docker stop -t 30 "$container" >/dev/null
rollback() { docker start "$container" >/dev/null 2>&1 || true; }
trap rollback ERR

stamp=$(date +%Y%m%d-%H%M%S)
mv "$data" "$runtime/data-before-admin-reset-$stamp"
install -d -m 700 "$data"
uid_gid=$(docker run --rm --entrypoint /bin/sh grok2api-v3-migration:local -c 'id -u grok2api; id -g grok2api' | tr '\n' ':' | sed 's/:$//')
chown "${uid_gid%:*}:${uid_gid#*:}" "$data"

export NEW_PASSWORD="$new_password"
python3 - "$config" <<'PY'
import json, os, re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
start = text.find("bootstrapAdmin:\n")
end = text.find("\nfrontend:", start)
if start < 0 or end < 0:
    raise SystemExit("bootstrapAdmin configuration not found")
section = text[start:end]
quoted_password = json.dumps(os.environ["NEW_PASSWORD"], ensure_ascii=False)
section, changed = re.subn(r"(?m)^(\s*password:\s*).*$", lambda m: m.group(1) + quoted_password, section, count=1)
if changed != 1:
    raise SystemExit("bootstrap password entry not found")
with open(path, "w", encoding="utf-8") as output:
    output.write(text[:start] + section + text[end:])
PY
unset NEW_PASSWORD new_password confirmed_password
chmod 600 "$config"

docker start "$container" >/dev/null
for i in $(seq 1 25); do
  if curl --fail --silent --max-time 3 http://127.0.0.1:8002/healthz >/dev/null 2>&1; then
    echo 'Admin password reset completed. v3 is healthy.'
    trap - ERR
    exit 0
  fi
  sleep 1
done

echo 'v3 did not become healthy; the previous empty database is retained as a backup.' >&2
exit 1
