from scapy.all import IP, Raw, TCP, sniff
FUNCTION_NAMES = {
    1: "Reading on/off outputs",
    2: "Reading on/off sensors",
    3: "Reading values (like tank level)",
    4: "Reading sensor values",
    5: "Flipping a switch on/off (like a pump)",
    6: "Changing a value (like faking a sensor)",
    15: "Flipping several switches at once",
    16: "Changing several values at once",
}
WRITES = {5, 6, 15, 16}

def handle(pkt):
    if Raw in pkt and TCP in pkt and pkt[TCP].dport == 502:
        data = bytes(pkt[Raw].load)
        if len(data) < 8:
            return
        fc = data[7]
        src = pkt[IP].src
        name = FUNCTION_NAMES.get(fc, f"Unknown ({fc})")
        if fc in WRITES:
            print(f"[ALERT] WRITE from {src} -> {name} (code {fc})")
        else:
            print(f"[read]  {src} -> {name} (code {fc})")

print("Listening on TCP 502  (Ctrl+C to stop)")
sniff(filter="tcp port 502", prn=handle, store=False)