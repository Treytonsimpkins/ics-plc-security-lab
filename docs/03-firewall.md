# Part 3 — The Firewall Fix

Runs on the **PLC** machine (OpenPLC on Pop!_OS, 10.0.0.24) using `ufw`
(the Uncomplicated Firewall).

## The idea

Modbus has no password, so the control over *who* may send commands has to
come from the network. The rule: **only the real control station may talk to
the PLC on Modbus; everyone else is blocked.**

- Modbus (port 502) — allowed **only** from the FUXA control station (10.0.0.207)
- Web UI (8080) and SSH (22) — allowed **only** from the admin box (10.0.0.19)
- Everything else inbound — denied

## The rules

```bash
# Allow Modbus only from the real control station (FUXA)
sudo ufw allow from 10.0.0.207 to any port 502 proto tcp

# Allow web UI and SSH only from the admin machine
sudo ufw allow from 10.0.0.19 to any port 8080 proto tcp
sudo ufw allow from 10.0.0.19 to any port 22 proto tcp

# Block everything else coming in, then turn the firewall on
sudo ufw default deny incoming
sudo ufw enable
```

Final rule list (`sudo ufw status numbered`):

```
[ 1] 502/tcp   ALLOW IN   10.0.0.207
[ 2] 8080/tcp  ALLOW IN   10.0.0.19
[ 3] 22/tcp    ALLOW IN   10.0.0.19
```

## Before vs. after

**Before the firewall** — the attacker's write succeeded:

```
Written 1 references.
```

**After the firewall** — the same attack from Kali (10.0.0.23) times out:

```
mbpoll: Connection failed: Connection timed out.
```

And the firewall log shows the packet being dropped (`sudo grep "10.0.0.23"
/var/log/ufw.log`):

```
[UFW BLOCK] IN=ens33 SRC=10.0.0.23 DST=10.0.0.24 PROTO=TCP DPT=502
```

(Kali's attempts to reach the web UI on 8080 were blocked the same way.)

## Proof the firewall blocks the attacker but not the real station

The legitimate control station (FUXA on the Surface Pro, 10.0.0.207) connects
to the PLC fine — the firewall lets it through:

```
TCP  10.0.0.207:60991  10.0.0.24:502  ESTABLISHED
```

So the firewall isn't just blocking everything — it's enforcing **who** is
allowed to send commands. The attacker is blocked; the real operator keeps
working.

## Honest limitation

The firewall trusts the **source IP address**. A skilled attacker on the same
network could spoof the trusted station's IP (10.0.0.207) to get around this
one rule. That's why in a real plant this would be one layer among several:
network segmentation, authenticated gateways, and monitoring (Part 2) on top
of it.
