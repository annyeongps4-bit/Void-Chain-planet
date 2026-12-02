#!/usr/bin/env bash
#
# Void-Chain CTF -- sanity-check the Linux chain (flags 2 & 3).
# Run as root on the lab VM AFTER setup.sh:  sudo ./vm/verify.sh
#
set -uo pipefail

VM_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${1:-$(cd "$VM_DIR/.." && pwd)/flask-login}"

pass=0; fail=0
chk() {  # chk "name" <test-command...>
  local name="$1"; shift
  if "$@" >/dev/null 2>&1; then printf '  \033[1;32mPASS\033[0m %s\n' "$name"; pass=$((pass+1))
  else printf '  \033[1;31mFAIL\033[0m %s\n' "$name"; fail=$((fail+1)); fi
}
chk_not() { local name="$1"; shift; if "$@" >/dev/null 2>&1; then printf '  \033[1;31mFAIL\033[0m %s\n' "$name"; fail=$((fail+1)); else printf '  \033[1;32mPASS\033[0m %s\n' "$name"; pass=$((pass+1)); fi; }

echo "== users & flag 2 =="
chk "dev user exists"            id -u dev
chk "support user exists"        id -u support
chk "flag2 present"              test -f /home/dev/flag2.txt
chk "flag2 is dev-only (600)"    bash -c '[[ $(stat -c %a /home/dev/flag2.txt) == 600 ]]'
chk_not "www-data CANNOT read flag2"  sudo -u www-data cat /home/dev/flag2.txt

echo "== sudo misconfig (flag 3 step) =="
chk "sudoers drop-in valid"      visudo -cf /etc/sudoers.d/dev-less
chk "dev may sudo less"          bash -c "sudo -l -U dev 2>/dev/null | grep -q '/usr/bin/less'"

echo "== root wallet & flag 3 =="
chk "keystore present"           test -f /root/wallet/keystore.json
chk "keystore root-only (600)"   bash -c '[[ $(stat -c %a /root/wallet/keystore.json) == 600 ]]'
chk "drain.py present"           test -f /root/drain.py
chk "flag3 present"              test -f /root/flag3.txt
chk_not "www-data CANNOT read flag3"  sudo -u www-data cat /root/flag3.txt

echo "== drainer logic =="
chk "real keystore drains (flag3)" bash -c "python3 /root/drain.py --key /root/wallet/keystore.json 2>/dev/null | grep -q 'VOID{hot_wallet_drained}'"
chk "testnet key is a dead end"    bash -c "python3 /root/drain.py --privkey 0x0 2>/dev/null; [[ \$? -ne 0 ]]"

echo "== portal service =="
chk "voidchain.service active"   systemctl is-active --quiet voidchain.service
chk "portal answers on :80"      bash -c "curl -fsS http://127.0.0.1/ -o /dev/null"
chk "flag1 readable by www-data" sudo -u www-data test -r "$APP_DIR/flag1.txt"

echo
printf 'RESULT: %d passed, %d failed\n' "$pass" "$fail"
[[ $fail -eq 0 ]]
