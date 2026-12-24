# Part 2 — Detection

Runs on the **defender** machine, treytons-pc (10.0.0.19), using Python with
the scapy library and Npcap.

## The idea

A pure detector. The monitor doesn't try to decide who is trusted — it just
watches all Modbus traffic and raises an alert whenever it sees a **command**
(a "write") sent to the PLC. Deciding *who* is allowed to send commands is
the firewall's job (Part 3). Detection and prevention are kept separate on
purpose.

## How it works

Modbus TCP packets have a 7-byte header, and the 8th byte is the **function
code** — the number that says what the request is doing. The monitor reads
that byte and translates it into plain English:

| Code | Meaning (plain English) | Type |
|---|---|---|
| 1 | Reading on/off outputs | read |
| 2 | Reading on/off sensors | read |
| 3 | Reading values (like tank level) | read |
| 4 | Reading sensor values | read |
| 5 | Flipping a switch on/off (like a pump) | **write** |
| 6 | Changing a value (like faking a sensor) | **write** |
| 15 | Flipping several switches at once | **write** |
| 16 | Changing several values at once | **write** |

Reads are logged quietly. Writes (codes 5, 6, 15, 16) are flagged as
`[ALERT]`, because a write is someone trying to *change* the plant, not just
look at it.

## Running it

```powershell
cd C:\Users\VESATV\Downloads\modbus-monitor
python monitor.py
```

## Proven output

With the monitor running, a read and then a write sent from Kali produced:

```
[read]  10.0.0.23 -> Reading values (like tank level) (code 3)
[read]  10.0.0.23 -> Reading values (like tank level) (code 3)
[read]  10.0.0.23 -> Reading values (like tank level) (code 3)
[read]  10.0.0.23 -> Reading values (like tank level) (code 3)
[read]  10.0.0.23 -> Reading values (like tank level) (code 3)
[ALERT] WRITE from 10.0.0.23 -> Flipping a switch on/off (like a pump) (code 5)
```

The five reads are one request per register (`-c 5`). The single write
triggered the alert.

## Honest limitation

A Windows Wi-Fi adapter normally only sees traffic addressed to itself, so
on this network the monitor reliably sees Modbus traffic on its own segment.
In a real deployment the monitor would sit on a mirrored/SPAN switch port or
inline, so it sees all traffic to the PLC regardless of source.
