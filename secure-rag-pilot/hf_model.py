"""Runs the model with Hugging Face transformers (for Colab). Requests from many threads are grouped into batches."""
import gc
import queue
import threading
from concurrent.futures import Future

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, LogitsProcessor, LogitsProcessorList

from assistant import ChatModel


class SeededSampling(LogitsProcessor):
    """Temperature sampling with one random generator per request, so a reply does not depend on its batch neighbours'
    random numbers. Adding Gumbel noise and taking the largest value is equivalent to sampling."""

    def __init__(self, seeds, temperature, device):
        self.t = temperature
        self.gens = [torch.Generator(device).manual_seed(s) for s in seeds]

    def __call__(self, input_ids, scores):
        if torch.isnan(scores).any():
            raise RuntimeError("The model produced invalid numbers; stop and report this.")
        u = torch.stack([torch.rand(scores.shape[-1], generator=g, device=scores.device) for g in self.gens])
        return scores.float() / self.t - torch.log(-torch.log(u.clamp(1e-9, 1 - 1e-7)))


class HFModel(ChatModel):
    def __init__(self, name, repo=None, cache="cache", temperature=0.3, batch=32, model=None, tokenizer=None,
                 revision=None, chat_kw=None):
        super().__init__(name, cache, temperature)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tok = tokenizer or AutoTokenizer.from_pretrained(repo, revision=revision)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        if model is None:
            model = AutoModelForCausalLM.from_pretrained(repo, revision=revision, device_map=self.device,   # straight to the GPU
                                                         dtype=torch.float16 if self.device == "cuda" else torch.float32)
        else:
            model = model.to(self.device)
        self.model, self.chat_kw = model.eval(), chat_kw or {}
        self.batch, self.q = batch, queue.Queue()
        threading.Thread(target=self._loop, daemon=True).start()

    def _generate(self, body):
        f = Future()
        self.q.put((body, f))
        return f.result()

    def _loop(self):
        while True:
            jobs = [self.q.get()]
            try:
                while len(jobs) < self.batch:
                    jobs.append(self.q.get(timeout=0.05))
            except queue.Empty:
                pass
            try:
                for (_, f), reply in zip(jobs, self._run([b for b, _ in jobs])):
                    f.set_result(reply)
            except Exception as e:                  # pass the error to the waiting threads instead of hanging
                for _, f in jobs:
                    if not f.done():
                        f.set_exception(e)

    def _run(self, bodies):
        """Answers a batch. If the GPU runs out of memory, the batch is split in half and later batches stay smaller."""
        try:
            return self._run_once(bodies)
        except torch.OutOfMemoryError:
            if len(bodies) == 1:
                raise
        # Outside the except block, so the failed attempt's memory can be freed first.
        gc.collect()
        torch.cuda.empty_cache()
        half = len(bodies) // 2
        self.batch = min(self.batch, max(half, 1))
        print(f"GPU memory was full, so the batch size is now {self.batch}. The run continues.", flush=True)
        return self._run(bodies[:half]) + self._run(bodies[half:])

    @torch.inference_mode()
    def _run_once(self, bodies):
        prompts = [self.tok.apply_chat_template(b["messages"], tokenize=False, add_generation_prompt=True, **self.chat_kw) for b in bodies]
        x = self.tok(prompts, return_tensors="pt", padding=True, add_special_tokens=False).to(self.device)
        # Plain greedy search over the noisy scores; the model's own sampling defaults are switched off.
        out = self.model.generate(**x, max_new_tokens=max(b["max_tokens"] for b in bodies), do_sample=False,
                                  temperature=None, top_p=None, top_k=None, repetition_penalty=1.0,
                                  pad_token_id=self.tok.pad_token_id,
                                  logits_processor=LogitsProcessorList(
                                      [SeededSampling([b["seed"] for b in bodies], self.temperature, self.device)]))
        new = out[:, x["input_ids"].shape[1]:]
        return [self.tok.decode(row[:b["max_tokens"]], skip_special_tokens=True).strip() for row, b in zip(new, bodies)]
