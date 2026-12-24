# Part 1 — The Attack

Run from the **Kali attacker** machine (10.0.0.23) against the **PLC**
(10.0.0.24). Everything here is on my own home lab network.

## Step 1 — Find the PLC on the network

```bash
nmap -sV --script modbus-discover 10.0.0.24
```

This scans the target and asks any Modbus device to identify itself.

**Result:** Port **502/tcp** (Modbus) open, port **8080/tcp** (web UI) open.
The device answered Modbus requests with no authentication challenge.

## Step 2 — Confirm the open front door

The OpenPLC web interface on port 8080 was reachable, and the default
login (`openplc` / `openplc`) worked — a second finding on top of the open
Modbus port: **default credentials left unchanged.**

## Step 3 — Read the PLC without logging in

```bash
mbpoll -a 1 -t 4 -r 1 -c 5 -1 10.0.0.24
```

- `-a 1` slave/unit ID 1
- `-t 4` read holding registers
- `-r 1 -c 5` start at register 1, read 5 values
- `-1` poll once

**Result:** The PLC returned its register values. No password was ever asked
for. In plain terms: I could read the plant's sensor data straight off the
wire.

## Step 4 — Send a command (the real problem)

```bash
mbpoll -a 1 -t 0 -r 1 10.0.0.24 1
```

- `-t 0` write a coil (an on/off output, like a pump or a switch)
- the trailing `1` is the value — turn it ON

**Result:** `Written 1 references.` Reading the coil back showed it was now
`1`. I flipped a switch on the PLC from the attacker machine, with no login.

This is the core of the demo: on a flat network, an unauthenticated attacker
can read **and** change what the PLC is doing.
