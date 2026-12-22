"""Bek's helper, always on (launchd KeepAlive). Every 10 min: one bekpoly practice pass; and on weekdays 08:00-15:45 New York it starts
Bek Prop / Bek CFD (dry) if they are not running (macOS holds back timed starts in Low Power Mode; a crash is covered too)."""
import os, subprocess, sys, time, datetime as dt
from zoneinfo import ZoneInfo
D = os.path.dirname(os.path.abspath(__file__)); U = f"gui/{os.getuid()}"
def due(n): return n.weekday() < 5 and dt.time(8, 0) <= n.time() < dt.time(15, 45)
def running(l): return "state = running" in subprocess.run(["launchctl", "print", f"{U}/{l}"], capture_output=True, text=True).stdout
if __name__ == "__main__":
    while True:
        try:
            if due(dt.datetime.now(ZoneInfo("America/New_York"))):
                for l in ("com.bek.prop.dry", "com.bek.cfd.dry"):
                    if not running(l): subprocess.run(["launchctl", "kickstart", f"{U}/{l}"], timeout=30); print(dt.datetime.now(), "started", l, flush=True)
            subprocess.run([sys.executable, f"{D}/bekpoly.py"], stdout=subprocess.DEVNULL, timeout=540)
        except Exception as e: print(dt.datetime.now(), repr(e)[:300], file=sys.stderr, flush=True)
        time.sleep(600)
