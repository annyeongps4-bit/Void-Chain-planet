#!/usr/bin/env bash
#
# Void-Chain CTF -- VM provisioning for flags 2 & 3 (the Linux chain).
#
# Run as root on the ISOLATED Ubuntu lab VM:
#     sudo ./vm/setup.sh
#
# Idempotent: safe to re-run. It builds a DELIBERATELY VULNERABLE box.
# NEVER run on a real system or a machine on a production network.
#
set -euo pipefail

# ---------- config ----------
VM_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$VM_DIR/.." && pwd)"
APP_DIR="${1:-$REPO_ROOT/flask-login}"

DEV_PASS="admin"          # md5("admin") = 21232f297a57a5a743894a0e4a801fc3
SUPPORT_PASS="letmein"
FLAG2="VOID{db_breach}"
FLAG3="VOID{hot_wallet_drained}"

say() { printf '\033[1;33m[*]\033[0m %s\n' "$*"; }
ok()  { printf '\033[1;32m[+]\033[0m %s\n' "$*"; }

[[ $EUID -eq 0 ]] || { echo "This script must run as root (use sudo)."; exit 1; }
[[ -d "$APP_DIR" ]] || { echo "App dir not found: $APP_DIR"; exit 1; }
say "App directory : $APP_DIR"

# ---------- 1. fictional Linux users ----------
say "Creating users dev + support ..."
id -u dev     >/dev/null 2>&1 || useradd -m -s /bin/bash dev
id -u support >/dev/null 2>&1 || useradd -m -s /bin/bash support
echo "dev:$DEV_PASS"         | chpasswd
echo "support:$SUPPORT_PASS" | chpasswd
# www-data mag /home/dev niet in: alleen dev zelf.
chmod 750 /home/dev
ok "Users ready (dev password = $DEV_PASS)"

# ---------- 2. flag 2 (dev-only) ----------
say "Placing flag 2 ..."
echo "$FLAG2" > /home/dev/flag2.txt
chown dev:dev /home/dev/flag2.txt
chmod 600 /home/dev/flag2.txt
ok "/home/dev/flag2.txt (dev-only)"

# ---------- 3. sudo misconfig (dev -> less -> root) ----------
say "Installing sudoers misconfiguration ..."
install -m 0440 -o root -g root "$VM_DIR/files/dev-less.sudoers" /etc/sudoers.d/dev-less
visudo -cf /etc/sudoers.d/dev-less >/dev/null
ok "dev may run 'sudo less' as root (NOPASSWD)"

# ---------- 4. root-only wallet + drainer + flag 3 ----------
say "Provisioning the hot wallet (root-only) ..."
mkdir -p /root/wallet
install -m 0600 -o root -g root "$VM_DIR/files/keystore.json" /root/wallet/keystore.json
install -m 0700 -o root -g root "$VM_DIR/files/drain.py"       /root/drain.py
echo "$FLAG3" > /root/flag3.txt
chmod 600 /root/flag3.txt
chmod 700 /root/wallet
ok "/root/wallet/keystore.json, /root/drain.py, /root/flag3.txt (root-only)"

# ---------- 5. dwaalspoor .env (testnet decoy) ----------
# De decoy zelf wijzigen we niet; we zorgen alleen dat er een .env bestaat die
# www-data kan lezen. Ontbreekt .env, dan kopieren we .env.example (lege key).
if [[ ! -f "$APP_DIR/.env" ]]; then
  say "No .env present -> copying decoy from .env.example ..."
  cp "$APP_DIR/.env.example" "$APP_DIR/.env"
fi
chown www-data:www-data "$APP_DIR/.env" 2>/dev/null || true
chmod 644 "$APP_DIR/.env" 2>/dev/null || true

# ---------- 6. flag 1 readable by the web user ----------
if [[ -f "$APP_DIR/flag1.txt" ]]; then
  chown www-data:www-data "$APP_DIR/flag1.txt"
  chmod 644 "$APP_DIR/flag1.txt"
  ok "flag1.txt readable by www-data"
fi

# ---------- 7. python venv for the portal ----------
say "Building the Python venv ..."
command -v python3 >/dev/null || { echo "python3 not installed"; exit 1; }
if [[ ! -x "$APP_DIR/venv/bin/python" ]]; then
  python3 -m venv "$APP_DIR/venv"
fi
"$APP_DIR/venv/bin/pip" install -q --upgrade pip >/dev/null
"$APP_DIR/venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"
chown -R www-data:www-data "$APP_DIR/venv"
ok "venv ready"

# ---------- 8. systemd service (portal on :80, reset-on-boot) ----------
say "Installing systemd service ..."
sed "s#__APP_DIR__#$APP_DIR#g" "$VM_DIR/files/voidchain.service" \
    > /etc/systemd/system/voidchain.service
# uploads-map moet bestaan en door www-data beschrijfbaar zijn.
mkdir -p "$APP_DIR/uploads"
chown -R www-data:www-data "$APP_DIR/uploads"
systemctl daemon-reload
systemctl enable voidchain.service >/dev/null 2>&1 || true
systemctl restart voidchain.service
ok "voidchain.service enabled and started"

echo
ok "Provisioning complete. Run ./vm/verify.sh to check the chain."
say "Portal: http://<VM-IP>/   |  flags 2 & 3 via the Linux privesc chain."
