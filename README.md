# ICS/PLC Security Lab — Attack & Detect over Modbus TCP

A hands-on home lab that shows how an industrial control system (the kind
that runs factories, water plants, and power stations) can be attacked over
the network, how to detect that attack, and how to stop it with a firewall.

Built on my own equipment, on my own home network, for learning and for an
Idaho National Laboratory (INL) internship application.

---

## In plain English

Factories and utilities run on small industrial computers called **PLCs**
(Programmable Logic Controllers). A PLC is what actually flips the pump on,
opens the valve, or reads the tank level.

Many of these devices talk using a protocol called **Modbus**, which was
designed in **1979**. Back then, everything was wired point-to-point in a
locked room, so Modbus has **no password and no encryption**. Anyone who can
reach the device on the network can read its sensors and send it commands —
no login required.

This lab proves that in three steps:

1. **Attack** — From an attacker laptop, I scan the network, find the PLC,
   and send it a command to flip a switch. It works. No password needed.
2. **Detect** — A Python monitor watches the network traffic and raises an
   alert the moment someone sends a command (a "write") to the PLC.
3. **Defend** — A firewall on the PLC is configured so that **only the real
   control station** is allowed to send commands. The attacker is blocked,
   and the block is proven in the logs.

The point isn't "Modbus is bad." The point is that these protocols assume a
safe network, so the security has to come from **around** them — knowing
who's allowed to talk, watching the traffic, and blocking everyone else.

---

## The lab setup

| Machine | Role | IP address |
|---|---|---|
| OpenPLC (Pop!_OS VM) | The PLC being protected | 10.0.0.24 |
| Surface Pro (FUXA) | The real control station / HMI (allowed) | 10.0.0.207 |
| Kali Linux VM | The attacker | 10.0.0.23 |
| treytons-pc (Windows) | The defender / network monitor | 10.0.0.19 |

- **PLC services:** Modbus TCP on port **502**, web interface on port **8080**
- **Protocol:** Modbus TCP (no authentication, no encryption)

---

## What's in this repo

- `monitor.py` — the Python network monitor that flags Modbus write commands
- `docs/01-attack.md` — the attack: scanning, finding the PLC, sending commands
- `docs/02-detection.md` — how the monitor works and what it catches
- `docs/03-firewall.md` — the firewall fix, with before/after evidence

---

## Honest notes (what went well, what didn't)

- The attack, detection, and firewall fix all worked and are evidenced with
  real command output and firewall logs.
- The PLC's live I/O monitoring table never surfaced the ladder-logic
  variables in this runtime build, so I proved the unauthenticated write a
  different way: writing a coil and reading the changed value back.
- The firewall decides who to trust by **source IP address**. A determined
  attacker could spoof the trusted station's IP, so in a real plant this
  firewall rule would be one layer of several (defense in depth), not the
  whole answer.

---

## Mapped to MITRE ATT&CK for ICS

- **T0846 – Remote System Discovery** (scanning for the PLC)
- **T0801 – Monitor Process State** (reading sensor values)
- **T0855 – Unauthorized Command Message** (sending a write with no auth)
- **T0831 – Manipulation of Control** (flipping the switch)
