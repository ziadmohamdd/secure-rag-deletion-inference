"""Runs the main study on this computer.   python run_local4.py practice | python run_local4.py   (finished replies are saved, so it can be continued)"""
import json
import sys
import time

import run_local
from main_study import ENDED, run_practice, run_study
from run_local import HERE, NAME, PARALLEL, LocalModel, call, start, stop

run_local.CONTEXT = 1536      # more messages per team than in test 3


class LocalModel4(LocalModel):
    def work_limit(self, m):
        return m.text if m.text == ENDED else super().work_limit(m)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode not in ("all", "practice"):
        raise SystemExit(__doc__)
    p = start()
    try:
        llm, t, out = LocalModel4(NAME, cache=str(HERE / "cache")), time.time(), str(HERE / "results4")
        _, gate = run_practice(llm, workers=PARALLEL, out=out)
        print(f"\nPractice took {(time.time() - t) / 60:.1f} minutes, longest request {llm.longest} of {run_local.CONTEXT}:", gate, flush=True)
        if not gate["passed"]:
            raise SystemExit("PRACTICE DID NOT PASS, so the main study was not started.")
        if mode == "all":
            t = time.time()
            text = run_study(llm, workers=PARALLEL, out=out)[2]
            info = {"model": "Qwen/Qwen3-4B-GGUF Q4_K_M", "ollama": call("/api/version")["version"], "context": run_local.CONTEXT,
                    "minutes_this_session": round((time.time() - t) / 60, 1)}
            (HERE / f"results4/{NAME}_environment.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
            print(text)
    finally:
        stop(p)
