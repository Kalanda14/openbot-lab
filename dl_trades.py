"""Download NQ front-month trades month by month (Databento, key from ~/.config/databento/key). Retries; deletes partials."""
import sys, os, time, pandas as pd, databento as db
c = db.Historical(open(os.path.expanduser("~/.config/databento/key")).read().strip())
for m in pd.period_range(sys.argv[1], sys.argv[2], freq="M"):
    f = f"dbdata/nq_trades_{m}.dbn.zst"
    if os.path.exists(f): continue
    for k in range(5):
        try:
            c.timeseries.get_range(dataset="GLBX.MDP3", schema="trades", symbols=["NQ.v.0"], stype_in="continuous",
                                   start=str(m.start_time.date()), end=str((m + 1).start_time.date()), path=f + ".part")
            os.rename(f + ".part", f); print(m, os.path.getsize(f) >> 20, "MB", flush=True); break
        except Exception as e:
            if os.path.exists(f + ".part"): os.remove(f + ".part")
            print(m, "try", k, "failed:", str(e)[:120], flush=True); time.sleep(60 * (k + 1))
    else:
        sys.exit(f"{m} failed 5 times")
