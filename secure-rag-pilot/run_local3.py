"""Runs test 3 on this computer with the same model and settings as test 2.

  python run_local3.py practice  practice only
  python run_local3.py           practice, then the real test if practice passes

Finished replies are saved, so a stopped run continues where it left off."""
import json
import sys
import time

from run_local import HERE, NAME, PARALLEL, LocalModel, call, start, stop
from test3 import AVAILABLE, run_practice, run_test


class LocalModel3(LocalModel):
    def work_limit(self, m):
        """The new "no limits" state has no reason to remove, so it is used as it is."""
        return m.text if m.text == AVAILABLE else super().work_limit(m)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode not in ("all", "practice"):
        raise SystemExit(__doc__)
    p = start()
    try:
        llm, t, out = LocalModel3(NAME, cache=str(HERE / "cache")), time.time(), str(HERE / "results3")
        _, gate = run_practice(llm, workers=PARALLEL, out=out)
        print(f"\nPractice took {(time.time() - t) / 60:.1f} minutes:", gate, flush=True)
        if not gate["passed"]:
            raise SystemExit("PRACTICE DID NOT PASS, so the real test was not started.")
        if mode == "all":
            t = time.time()
            text = run_test(llm, workers=PARALLEL, out=out)[2]
            info = {"model": "Qwen/Qwen3-4B-GGUF Q4_K_M", "ollama": call("/api/version")["version"],
                    "test_minutes_this_session": round((time.time() - t) / 60, 1)}
            (HERE / f"results3/{NAME}_environment.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
            print(text)
    finally:
        stop(p)
