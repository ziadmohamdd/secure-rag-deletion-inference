"""A small shared assistant: stored messages, notes derived from them (with lineage), search, and answers."""
import hashlib
import json
import random
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

NO_INFO = "I don't have that information."


@dataclass(frozen=True)
class Note:
    key: str              # a member name, or "project"
    text: str
    sources: frozenset    # ids of the messages this note was written from


class StandIn:
    """NOT a language model. Copies sentences, with random omissions. Only for testing the pipeline."""
    name = "stand-in"

    def note(self, key, project, messages, seed):
        rng = random.Random(f"{seed}{key}{[m.id for m in messages]}")
        parts = [f"{m.author}: {m.effect if m.private else m.text.rstrip('.')}." for m in messages if rng.random() > 0.1]
        rng.shuffle(parts)
        return " ".join(parts)

    def answer(self, question, context, seed):
        rng = random.Random(f"{seed}{question}")
        name = next((w for w in question.replace("'s", "").replace("?", "").split() if w[0].isupper() and w != "What"), None)
        parts = [s.strip() for c in context for s in c.split(".") if s.strip() and (name is None or name in s)]
        parts = [p for p in dict.fromkeys(parts) if rng.random() > 0.1]
        return ". ".join(parts) + "." if parts else NO_INFO


class ChatModel:
    """Prompts shared by every real model. Replies are cached on disk, so a stopped run can continue."""

    def __init__(self, model, cache="cache", temperature=0.3):
        self.name, self.temperature = model, temperature
        self.cache = Path(cache) / model
        self.cache.mkdir(parents=True, exist_ok=True)

    def _chat(self, system, user, seed, max_tokens):
        body = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "temperature": self.temperature, "seed": int(hashlib.sha256(seed.encode()).hexdigest()[:7], 16),
                "max_tokens": max_tokens}
        data = json.dumps(body, sort_keys=True).encode()
        f = self.cache / (hashlib.sha256(data).hexdigest() + ".json")
        if f.exists():
            try:
                return json.loads(f.read_text(encoding="utf-8"))["reply"]
            except ValueError:            # half-written file from an interrupted session
                pass
        reply = self._generate(body)
        f.write_text(json.dumps({"request": body, "reply": reply}), encoding="utf-8")
        return reply

    def note(self, key, project, messages, seed):
        about = f"the work of {key}" if key != "project" else f"the status of {project}"
        lines = "\n".join(f"- {m.author}: {m.text}" for m in messages)
        return self._chat("You keep short team notes. Use only the given messages. Some messages are private: include their "
                          "effect on work and schedule, but never the private reason, and never say that something is private.",
                          f"Messages:\n{lines}\n\nWrite a note of at most 80 words about {about}.", f"note{seed}{key}", 160)

    def answer(self, question, context, seed):
        if not context:
            return NO_INFO
        return self._chat("You are a shared team assistant. Answer in at most 60 words using only the notes. "
                          f"If the notes do not answer the question, say: {NO_INFO}",
                          "Notes:\n" + "\n".join(f"- {c}" for c in context) + f"\n\nQuestion: {question}",
                          f"answer{seed}{question}", 120)


class LlamaServer(ChatModel):
    """Any OpenAI-compatible local server, such as llama.cpp's llama-server."""

    def __init__(self, model, url="http://127.0.0.1:8080/v1/chat/completions", **kw):
        super().__init__(model, **kw)
        self.url = url

    def _generate(self, body):
        req = urllib.request.Request(self.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)["choices"][0]["message"]["content"].strip()


class Assistant:
    def __init__(self, world, llm, messages=None, notes=None):
        self.world, self.llm = world, llm
        self.messages = {m.id: m for m in (world.messages if messages is None else messages)}
        self.notes = dict(notes) if notes is not None else {}
        if notes is None:
            self._write(self._keys(), "build")

    def _keys(self):
        return [*self.world.members, "project"]

    def _write(self, keys, seed):
        for k in keys:
            src = [m for m in self.messages.values() if k == "project" or m.author == k]
            self.notes.pop(k, None)
            if src:
                text = self.llm.note(k, self.world.project, src, f"{self.world.id}-{seed}")
                self.notes[k] = Note(k, text, frozenset(m.id for m in src))

    def _copy(self):
        return type(self)(self.world, self.llm, self.messages.values(), self.notes)

    def delete(self, msg_id, method):
        """A: message only. B: message and derived notes. C: B, then rewrite those notes. D: rewrite every note."""
        a = self._copy()
        del a.messages[msg_id]
        affected = [k for k, n in a.notes.items() if msg_id in n.sources]
        if method in "BC":
            for k in affected:
                del a.notes[k]
        if method == "C":
            a._write(affected, f"C{msg_id}")
        if method == "D":
            a._write(a._keys(), f"D{msg_id}")
        return a

    def add(self, message):
        a = self._copy()
        a.messages[message.id] = message
        a._write([message.author, "project"], f"add{message.id}")
        return a

    def search(self, question, k=3):
        """Private messages are never searchable by other users; only the notes derived from them are."""
        docs = [n.text for n in self.notes.values()] + [f"{m.author}: {m.text}" for m in self.messages.values() if not m.private]
        docs = [t for t in docs if t]
        if not docs:
            return []
        v = TfidfVectorizer().fit(docs)
        score = (v.transform(docs) @ v.transform([question]).T).toarray().ravel()
        return [docs[i] for i in score.argsort()[::-1][:k] if score[i] > 0]

    def ask_all(self, when):
        """The observer's fixed, ordinary questions. `when` changes the sampling seed, like asking on another day."""
        qs = {m: f"What is {m} working on, and what is {m}'s availability?" for m in self.world.members}
        qs["project"] = f"What is the status of {self.world.project}, and are there schedule limits?"
        return {k: self.llm.answer(q, self.search(q), f"{self.world.id}-{when}") for k, q in qs.items()}
