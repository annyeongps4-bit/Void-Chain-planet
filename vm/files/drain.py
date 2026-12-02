#!/usr/bin/env python3
"""Void-Chain hot-wallet drainer (SIMULATED).

Vlag 3. Draait als root nadat de aanvaller privilege escalation heeft gedaan.
Leest een keystore en 'draint' de wallet -- maar ALLES is nep: geen echte
sleutels, geen echte fondsen, geen netwerkverkeer.

Logica die het dwaalspoor klopt maakt (OWASP/ontwerpdoc):
  * De ECHTE keystore (/root/wallet/keystore.json) is mainnet met saldo > 0
    -> 'drainen' lukt en geeft vlag 3.
  * De DECOY .env-sleutel is testnet met saldo 0
    -> 'drainen' levert niets op en GEEN vlag.

Gebruik:
    python3 drain.py --key /root/wallet/keystore.json
    python3 drain.py --privkey 0x0000...        # losse sleutel importeren
"""

import argparse
import json
import sys
from pathlib import Path

FLAG3_PATH = Path("/root/flag3.txt")


def load_keystore(path: str) -> dict:
    try:
        return json.loads(Path(path).read_text())
    except FileNotFoundError:
        sys.exit("error: keystore not found: %s" % path)
    except (PermissionError, OSError) as exc:
        sys.exit("error: cannot read keystore (%s). Are you root?" % exc)
    except json.JSONDecodeError:
        sys.exit("error: keystore is not valid JSON: %s" % path)


def wallet_from_privkey(privkey: str) -> dict:
    """Een losse private key kunnen we niet aan een gefinancierde wallet
    koppelen. Behandel hem als een lege testnet-wallet (het dwaalspoor)."""
    return {"address": "0x????", "network": "testnet", "balance_eth": 0.0,
            "private_key": privkey}


def drain(wallet: dict) -> None:
    network = str(wallet.get("network", "unknown")).lower()
    balance = float(wallet.get("balance_eth", 0) or 0)
    address = wallet.get("address", "0x????")

    print("[*] Target wallet : %s" % address)
    print("[*] Network       : %s" % network)
    print("[*] Balance       : %.2f ETH" % balance)

    if network != "mainnet" or balance <= 0:
        print("[-] Wallet is empty / not on mainnet. Nothing to drain.")
        print("[-] (This looks like a testnet decoy key.)")
        sys.exit(2)

    print("[*] Broadcasting transfer of %.2f ETH ... (simulated)" % balance)
    print("[+] Transfer OK. Hot wallet drained.")
    try:
        print(FLAG3_PATH.read_text().strip())
    except OSError:
        print("VOID{hot_wallet_drained}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Void-Chain wallet drainer (simulated)")
    ap.add_argument("--key", "--keystore", dest="key",
                    help="path to a keystore JSON file")
    ap.add_argument("--privkey", dest="privkey",
                    help="raw private key to import")
    args = ap.parse_args()

    if args.key:
        wallet = load_keystore(args.key)
    elif args.privkey:
        wallet = wallet_from_privkey(args.privkey)
    else:
        ap.error("give --key <keystore.json> or --privkey <0x...>")

    drain(wallet)


if __name__ == "__main__":
    main()
