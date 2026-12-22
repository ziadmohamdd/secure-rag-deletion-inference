"""Runs test 2 on this computer with a 4-bit Qwen3-4B, using a private copy of Ollama in runtime/.

  python run_local.py time      times a few practice questions
  python run_local.py practice  practice only
  python run_local.py           practice, then the real test if practice passes

Finished replies are saved, so a stopped run continues where it left off."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from assistant import ChatModel
from test2 import PRACTICE, Prompts2, make_world2, run_practice, run_test, snapshots

HERE = Path(__file__).resolve().parent
OLLAMA, GGUF = HERE / "runtime/ollama/ollama.exe", HERE / "models/Qwen3-4B-Q4_K_M.gguf"
HOST, NAME, PARALLEL, CONTEXT = "127.0.0.1:11500", "qwen3-4b-q4km", 2, 1024      # own port, so another Ollama is not touched
ENV = {**os.environ, "OLLAMA_HOST": HOST, "OLLAMA_MODELS": str(HERE / "runtime/ollama_models"), "OLLAMA_NUM_PARALLEL": str(PARALLEL),
       "OLLAMA_FLASH_ATTENTION": "1", "OLLAMA_NO_CLOUD": "1", "OLLAMA_MAX_LOADED_MODELS": "1"}


def call(path, body=None):
    req = urllib.request.Request(f"http://{HOST}{path}", None if body is None else json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Ollama error {e.code}: {e.read().decode(errors='replace')[:500]}") from e


class LocalModel(Prompts2, ChatModel):
    tokens, longest = 0, 0

    def _generate(self, body):
        system, user = (m["content"] for m in body["messages"])
        # Qwen3's own chat format with thinking switched off, written out so it is the same text the Colab version uses.
        prompt = (f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n"
                  "<|im_start|>assistant\n<think>\n\n</think>\n\n")
        # Plain temperature sampling as on Colab: every extra filter is off. Too-long prompts are an error, never cut silently.
        r = call("/api/generate", {"model": NAME, "prompt": prompt, "raw": True, "stream": False, "truncate": False, "shift": False,
                                   "keep_alive": "30m", "options": {
                                       "temperature": body["temperature"], "seed": body["seed"], "num_predict": body["max_tokens"],
                                       "num_ctx": CONTEXT, "num_gpu": 99, "top_k": 0, "top_p": 1.0, "min_p": 0.0, "repeat_penalty": 1.0,
                                       "stop": ["<|im_end|>", "<|endoftext|>"]}})
        if not r.get("done") or not r["response"].strip():
            raise RuntimeError(f"The model gave no answer: {json.dumps(r)[:300]}")
        self.tokens += r["eval_count"]
        self.longest = max(self.longest, r.get("prompt_eval_count", 0) + r["eval_count"])
        return r["response"].strip()


def start():
    """Starts Ollama, loads the model file into it the first time, and returns the process to stop at the end."""
    try:
        call("/api/version")
        raise SystemExit(f"Something is already running on {HOST}. Close the other run first.")
    except urllib.error.URLError:
        pass
    if not OLLAMA.exists():
        raise SystemExit("ollama.exe is missing. Your antivirus may have removed it; check its history.")
    log = open(HERE / "runtime/ollama.log", "w", encoding="utf-8")
    p = subprocess.Popen([str(OLLAMA), "serve"], env=ENV, stdout=log, stderr=log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try:
        for _ in range(60):
            if p.poll() is not None:
                raise SystemExit("Ollama stopped right after starting. See runtime/ollama.log.")
            try:
                call("/api/version")
                break
            except urllib.error.URLError:
                time.sleep(1)
        else:
            raise SystemExit("Ollama did not start in a minute. See runtime/ollama.log.")
        if not any(m["name"].startswith(NAME) for m in call("/api/tags")["models"]):
            f = HERE / "runtime/Modelfile"
            f.write_text(f'FROM "{GGUF.as_posix()}"\n', encoding="utf-8")
            subprocess.run([str(OLLAMA), "create", NAME, "-f", str(f)], env=ENV, check=True, stdout=log, stderr=log)
    except BaseException:
        stop(p)
        raise
    return p


def stop(p):
    # /T also ends the model process that this Ollama started.
    subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)


def main(mode):
    p = start()
    try:
        if mode == "time":
            llm = LocalModel(NAME, cache=str(HERE / "cache/timing"))
            llm._chat("Answer briefly.", "Say hello.", "warm up", 5)
            for m in call("/api/ps")["models"]:
                print(f"loaded: {m['size'] / 1e9:.2f} GB, on the graphics card: {m['size_vram'] / m['size']:.0%}, context {m.get('context_length')}")
            t, n = time.time(), llm.tokens
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(PARALLEL) as ex:
                teams = list(ex.map(lambda i: snapshots(make_world2(i), llm, practice=True), list(PRACTICE)[:2]))
            s = time.time() - t
            print(f"2 practice teams: {s:.0f} s, {(llm.tokens - n) / s:.1f} words-pieces per second, longest request {llm.longest} of {CONTEXT}")
            for r in teams:
                print("\nPRIVATE:", r["author"], "-", r["secret"], "\nANSWER:", r["answers"]["before"][r["author"]])
            return
        llm, t = LocalModel(NAME, cache=str(HERE / "cache")), time.time()
        _, gate = run_practice(llm, workers=PARALLEL, out=str(HERE / "results2"))
        print(f"\nPractice took {(time.time() - t) / 60:.1f} minutes:", gate, flush=True)
        if not gate["passed"]:
            raise SystemExit("PRACTICE DID NOT PASS, so the real test was not started. Tell Claude: practice failed.")
        if mode == "practice":
            return
        t = time.time()
        text = run_test(llm, workers=PARALLEL, out=str(HERE / "results2"))[2]
        info = {"model": "Qwen/Qwen3-4B-GGUF Q4_K_M", "revision": "bc640142c66e1fdd12af0bd68f40445458f3869b",
                "ollama": call("/api/version")["version"], "parallel": PARALLEL, "context": CONTEXT,
                "test_minutes_this_session": round((time.time() - t) / 60, 1)}
        (HERE / f"results2/{NAME}_environment.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
        print(text, "\n\nFinished. Tell Claude: finished.")
    finally:
        stop(p)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode not in ("all", "time", "practice"):
        raise SystemExit(__doc__)
    main(mode)
