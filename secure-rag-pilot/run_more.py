"""Repeats of the main study. Rules are in RULES5.md. Finished replies are saved, so a stopped run can be continued.
  python run_more.py granite office [practice]    second model, same teams as the main study
  python run_more.py qwen school [practice]       second dataset, same model as the main study"""
import json
import sys
import time

import run_local
import run_local4      # sets the context size used in the main study
import second_set
from main_study import ENDED, PRACTICE, TEST, make_world4, run_practice, run_study
from run_local import HERE, PARALLEL, call, start, stop
from run_local4 import LocalModel4

GRANITE = "granite-4.0-micro-q4km"


class Granite(LocalModel4):
    def _generate(self, body):
        system, user = (m["content"] for m in body["messages"])
        # Granite 4.0's own chat format, from its official chat_template.jinja. Sampling settings are the same as for Qwen3.
        prompt = (f"<|start_of_role|>system<|end_of_role|>{system}<|end_of_text|>\n<|start_of_role|>user<|end_of_role|>{user}<|end_of_text|>\n"
                  "<|start_of_role|>assistant<|end_of_role|>")
        r = call("/api/generate", {"model": GRANITE, "prompt": prompt, "raw": True, "stream": False, "truncate": False, "shift": False, "keep_alive": "30m",
                                   "options": {"temperature": body["temperature"], "seed": body["seed"], "num_predict": body["max_tokens"],
                                               "num_ctx": run_local.CONTEXT, "num_gpu": 99, "top_k": 0, "top_p": 1.0, "min_p": 0.0, "repeat_penalty": 1.0,
                                               "stop": ["<|end_of_text|>", "<|start_of_role|>"]}})
        if not r.get("done") or not r["response"].strip():
            raise RuntimeError(f"The model gave no answer: {json.dumps(r)[:300]}")
        self.tokens += r["eval_count"]
        self.longest = max(self.longest, r.get("prompt_eval_count", 0) + r["eval_count"])
        return r["response"].strip()


if __name__ == "__main__":
    model, dataset, mode = (sys.argv[1:] + ["all"])[:3] if len(sys.argv) in (3, 4) else ("", "", "")
    if model not in ("qwen", "granite") or dataset not in ("office", "school") or mode not in ("all", "practice"):
        raise SystemExit(__doc__)
    if model == "granite":
        run_local.NAME, run_local.GGUF = GRANITE, HERE / "models/granite-4.0-micro-Q4_K_M.gguf"
    make, practice, test = (make_world4, PRACTICE, TEST) if dataset == "office" else (second_set.make_world5, second_set.PRACTICE, second_set.TEST)
    p = start()
    try:
        llm, t, out = (Granite if model == "granite" else LocalModel4)(run_local.NAME, cache=str(HERE / "cache")), time.time(), str(HERE / "results5")
        _, gate = run_practice(llm, workers=PARALLEL, out=out, ids=practice, tag=f"{dataset}_practice", make=make)
        print(f"\nPractice took {(time.time() - t) / 60:.1f} minutes, longest request {llm.longest}:", gate, flush=True)
        if not gate["passed"]:
            raise SystemExit("PRACTICE DID NOT PASS, so the real run was not started.")
        if mode == "all":
            t = time.time()
            print(run_study(llm, ids=test, workers=PARALLEL, out=out, tag=dataset, make=make)[2])
            print(f"Took {(time.time() - t) / 60:.0f} minutes this session.")
    finally:
        stop(p)
