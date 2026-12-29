# Secure RAG: Inferring Deleted Secrets from Shared AI Assistant Memory

Data Security course project. When someone deletes a private message from a shared AI assistant, can a coworker
compare the assistant's answers from before and after, and work out that something was deleted?

**Status:** the main study (200 fictional teams, one small model) confirmed the pilot result. A coworker who also read the team's public messages
can tell better than by guessing that private information disappeared (AUC about 0.8), but not whether it was deleted or had simply ended.
Repeats with a second dataset (about 0.87) and a second model (about 0.7) also confirmed it. See `secure-rag-pilot/RESULTS4.md` and `RESULTS5.md`.
The files in `secure-rag-pilot/results/` named `stand-in` come from a pipeline check and are not evidence.

| Folder | Contents |
|---|---|
| `secure-rag-proposal/` | First project proposal. It covers only the early tests |
| `secure-rag-pilot/` | Test code, Colab notebook, and the pass/fail rules |
| `secure-rag-pilot/demo/` | Offline demo: download `index.html` and open it in a browser |
| `secure-rag-guides/` | Why this can be a paper, full documentation, English and Arabic explanation, interview preparation, one-page evidence |
| `secure-rag-report/` | **Research paper** (`Secure_RAG_Research_Paper`), course report and the earlier paper draft (Word and PDF), with the scripts that build them |
| `secure-rag-popets/` | The paper in the PoPETs 2027 template, with its LaTeX source. Not submitted or peer reviewed |

See `secure-rag-pilot/README.md` for details. All people and secrets in the data are fictional.
