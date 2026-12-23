# Secure RAG: Inferring Deleted Secrets from Shared AI Assistant Memory

Data Security course project. When someone deletes a private message from a shared AI assistant, can a coworker
compare the assistant's answers from before and after, and work out that something was deleted?

**Status:** three pilot tests finished. In the third, a coworker who also read the team's public messages could tell that private information
had disappeared, but not whether it was deleted or had simply ended. Fictional teams, one small model. See `secure-rag-pilot/RESULTS3.md`.
The files in `secure-rag-pilot/results/` named `stand-in` come from a pipeline check and are not evidence.

| Folder | Contents |
|---|---|
| `secure-rag-proposal/` | Project proposal (Word) |
| `secure-rag-pilot/` | Test code, Colab notebook, and the pass/fail rules |

See `secure-rag-pilot/README.md` for details. All people and secrets in the data are fictional.
