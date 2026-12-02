# Void-Chain VM — flags 2 & 3 (Linux-pad)

Scripts die de **Linux-kant** van de room opzetten: de privilege-escalation-keten
voor vlag 2 en vlag 3. De website (vlag 1) draait uit `../flask-login/`.

> ⚠️ Deze scripts maken met opzet een **kwetsbare** machine (zwak wachtwoord,
> sudo-misconfig, root-only wallet). Draai ze **alleen op de geïsoleerde
> oefen-VM**, nooit op een echt systeem of productienetwerk.

## Wat de scripts bouwen

| Stuk | Waar | Hoort bij |
|------|------|-----------|
| User `dev` (wachtwoord `admin`) + `support` | — | vlag 2 |
| `/home/dev/flag2.txt` (alleen dev, 600) | `VOID{db_breach}` | vlag 2 |
| `sudo NOPASSWD: /usr/bin/less` voor `dev` | `/etc/sudoers.d/dev-less` | vlag 3 |
| `/root/wallet/keystore.json` (root-only) | nep hot-wallet | vlag 3 |
| `/root/drain.py` (gesimuleerd) | drainer | vlag 3 |
| `/root/flag3.txt` (root-only) | `VOID{hot_wallet_drained}` | vlag 3 |
| `voidchain.service` (portal op :80, reset-on-boot) | systemd | vlag 1 draait |

De keten: webshell (`www-data`) → SQLi lekt dev-hash → kraken → `su dev`
(wachtwoord `admin`) → `sudo less` → `!/bin/bash` → root → `drain.py` → vlag 3.

## Gebruik

Op de Ubuntu-VM, met de repo gecloned (bv. in `/opt/voidchain`):

```bash
sudo ./vm/setup.sh            # bouwt alles op (idempotent, veilig te herhalen)
sudo ./vm/verify.sh           # checkt de hele keten
```

`setup.sh` pakt automatisch `../flask-login` als app-map. Een andere map:

```bash
sudo ./vm/setup.sh /pad/naar/flask-login
```

## Belangrijke keuzes

- **Portal draait als `www-data`** (niet root), zodat de webshell géén `/home/dev`
  of `/root` kan lezen. De keten dwingt zo echte privesc af.
- **Reset-on-boot**: bij elke start van de service wordt `void.db` opnieuw
  opgebouwd en `uploads/` leeggemaakt — zo blijft er geen webshell van een
  vorige speler achter.
- **Dwaalspoor blijft dood**: `drain.py` weigert de testnet-/lege sleutel uit
  `.env` (saldo 0, geen mainnet) en geeft dan géén vlag. Alleen de echte
  root-only keystore levert vlag 3 op.
- `setup.sh` **wijzigt de bestaande dwaalspoor-bestanden niet**. Ontbreekt
  `.env`, dan wordt alleen een kopie van `.env.example` gemaakt zodat de decoy
  aanwezig is.

## Flag 1 pad

Het ontwerpdoc noemt `/var/www/portal/flag1.txt`. Deze build draait Flask uit
`flask-login/`, dus `flag1.txt` staat daar en is leesbaar voor `www-data`. Wil
je het doc-pad exact, maak dan een symlink:

```bash
sudo mkdir -p /var/www/portal
sudo ln -sf "$(pwd)/flask-login/flag1.txt" /var/www/portal/flag1.txt
```

## Handig

```bash
systemctl status voidchain        # draait de portal?
journalctl -u voidchain -f        # live logs
sudo systemctl restart voidchain  # herstart + reset DB/uploads
```
