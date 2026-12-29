#!/usr/bin/env bash
# 学径 LearnBox · Ubuntu 24.04 原生云端多家庭版一键部署脚本（零 Docker、低内存、自动 Caddy HTTPS）
# 用法：先准备好 /opt/learnbox-cloud/.env，再执行：
#   curl -fsSL https://raw.githubusercontent.com/goking81/learnbox-web/main/deploy/install_ubuntu_cloud.sh | sudo bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

TAG="${LEARNBOX_TAG:-v1.6.3}"
CODE_REF="${LEARNBOX_CODE_REF:-refs/tags/${TAG}}"
APP_ROOT="/opt/learnbox-cloud"
DOMAIN="${LEARNBOX_DOMAIN:-app.learnbox.cc}"

echo "=== [LearnBox Cloud] Start deploy tag=${TAG} code_ref=${CODE_REF} domain=${DOMAIN} $(date -Is) ==="
mkdir -p "${APP_ROOT}/cloud_tenants" "${APP_ROOT}/packs"
if [ ! -s "${APP_ROOT}/.env" ]; then
  SESSION_SECRET="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
  cat >"${APP_ROOT}/.env" <<ENVEOF
LEARNBOX_CLOUD_MODE=1
LEARNBOX_TENANTS_DIR=${APP_ROOT}/cloud_tenants
LEARNBOX_PACKS_DIR=${APP_ROOT}/packs
LEARNBOX_CLOUD_URL=https://${DOMAIN}
LEARNBOX_SESSION_SECRET=${SESSION_SECRET}
ENVEOF
  chmod 600 "${APP_ROOT}/.env"
  echo "Generated ${APP_ROOT}/.env (chmod 600)"
fi
cd "${APP_ROOT}"

echo "=== [1/7] Pull ${CODE_REF} source from GitHub ==="
curl -fsSL "https://github.com/goking81/learnbox-web/archive/${CODE_REF}.tar.gz" -o /tmp/lbx_src.tar.gz
rm -rf /tmp/lbx_src_extract && mkdir -p /tmp/lbx_src_extract
tar -xzf /tmp/lbx_src.tar.gz -C /tmp/lbx_src_extract --strip-components=1
rm -rf "${APP_ROOT}/backend" "${APP_ROOT}/frontend" "${APP_ROOT}/deploy"
cp -a /tmp/lbx_src_extract/backend /tmp/lbx_src_extract/frontend /tmp/lbx_src_extract/deploy "${APP_ROOT}/"
rm -rf /tmp/lbx_src.tar.gz /tmp/lbx_src_extract

echo "=== [2/7] Pull 5 public encrypted packs from Release ${TAG} ==="
curl -fsSL "https://github.com/goking81/learnbox-web/releases/download/${TAG}/LearnBox-${TAG}-win64.zip" -o /tmp/lbx_rel.zip
python3 - <<'PY'
import hashlib, json, zipfile
from pathlib import Path

dst = Path('/opt/learnbox-cloud/packs')
dst.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile('/tmp/lbx_rel.zip') as zf:
    for n in zf.namelist():
        if n.startswith('LearnBox/packs/') and not n.endswith('/'):
            fn = Path(n).name
            if 'private_raw' in fn.lower():
                continue
            (dst / fn).write_bytes(zf.read(n))

manifest = json.loads((dst / 'pack_manifest.json').read_text(encoding='utf-8'))
for p in manifest.get('packs', []):
    fn = p.get('filename') or (p['pack_id'] + '.db')
    f = dst / fn
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    assert sha == p['sha256'], f"SHA mismatch: {fn}"
    print(f"Verified {fn} ({f.stat().st_size} bytes)")
assert len(list(dst.glob('pack_sh_8a_*.db'))) == 5
PY
rm -f /tmp/lbx_rel.zip

if find "${APP_ROOT}" -iname '*private_raw*.db' | grep -q .; then
  echo "FATAL: private_raw database detected!"
  exit 1
fi

echo "=== [3/7] Build frontend/dist with portable Node 22 ==="
curl -fsSL "https://nodejs.org/dist/v22.14.0/node-v22.14.0-linux-x64.tar.gz" -o /tmp/node22.tar.gz
rm -rf /tmp/node22 && mkdir -p /tmp/node22
tar -xzf /tmp/node22.tar.gz -C /tmp/node22 --strip-components=1
export PATH="/tmp/node22/bin:${PATH}"
cd "${APP_ROOT}/frontend"
npm ci --no-audit --no-fund
npm run build
test -f "${APP_ROOT}/frontend/dist/index.html"
test -f "${APP_ROOT}/frontend/dist/manifest.webmanifest"
rm -rf "${APP_ROOT}/frontend/node_modules" /tmp/node22 /tmp/node22.tar.gz
cd "${APP_ROOT}"

echo "=== [4/7] Purge unused Docker & install python3-venv + caddy ==="
systemctl disable --now docker docker.socket containerd apache2 nginx 2>/dev/null || true
apt-get purge -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin 2>/dev/null || true
rm -f /etc/apt/sources.list.d/docker.list /etc/apt/keyrings/docker.gpg

apt-get update -qq
apt-get install -y -qq python3-venv python3-pip
if ! command -v caddy >/dev/null 2>&1; then
  if ! apt-get install -y -qq caddy 2>/dev/null; then
    apt-get install -y -qq debian-keyring debian-archive-keyring apt-transport-https curl gnupg
    curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
    curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
    apt-get update -qq && apt-get install -y -qq caddy
  fi
fi
caddy version

echo "=== [5/7] Setup Python venv ==="
[ -d "${APP_ROOT}/.venv" ] || python3 -m venv "${APP_ROOT}/.venv"
"${APP_ROOT}/.venv/bin/pip" install -q --upgrade pip
"${APP_ROOT}/.venv/bin/pip" install -q fastapi uvicorn python-multipart httpx pillow cryptography sympy

echo "=== [6/7] Configure systemd & Caddyfile ==="
cat >/etc/systemd/system/learnbox-cloud.service <<'UNIT'
[Unit]
Description=LearnBox Cloud Multi-Tenant Web Service (app.learnbox.cc)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/opt/learnbox-cloud
EnvironmentFile=/opt/learnbox-cloud/.env
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/learnbox-cloud/.venv/bin/uvicorn app:app --app-dir backend --host 127.0.0.1 --port 8088 --proxy-headers --forwarded-allow-ips=*
Restart=always
RestartSec=3
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
UNIT

cat >/etc/caddy/Caddyfile <<CADDY
${DOMAIN} {
    encode gzip zstd
    request_body {
        max_size 60MB
    }
    reverse_proxy 127.0.0.1:8088
}
CADDY

caddy validate --config /etc/caddy/Caddyfile

echo "=== [7/7] Start learnbox-cloud & caddy ==="
systemctl daemon-reload
systemctl enable --now learnbox-cloud
systemctl restart learnbox-cloud
systemctl enable --now caddy
systemctl reload caddy || systemctl restart caddy

sleep 3
systemctl is-active learnbox-cloud caddy
curl -fsS http://127.0.0.1:8088/api/health
echo ""
ls -lh "${APP_ROOT}/packs/"
free -h
echo "=== DEPLOY_COMPLETE_OK $(date -Is) ==="
