# Secure RAG: Inferring Deleted Secrets from Shared AI Assistant Memory

Data Security course project. When someone deletes a private message from a shared AI assistant, can a coworker
compare the assistant's answers from before and after, and work out that something was deleted?

**Status:** one small pilot with a real model (30 conversations). It passed the fixed rule for one deletion method, but the
signal came from a visibly missing note, so it **does not support the research claim yet**. See `secure-rag-pilot/RESULTS.md`.
A stricter second test is ready to run; its rules are in `secure-rag-pilot/RULES2.md`.
The files in `secure-rag-pilot/results/` named `stand-in` come from a pipeline check and are not evidence.

| Folder | Contents |
|---|---|
| `secure-rag-proposal/` | Project proposal (Word) |
| `secure-rag-pilot/` | Test code, Colab notebook, and the pass/fail rules |

To run the test, open `secure-rag-pilot/test2_colab.ipynb` in Google Colab, choose a T4 GPU, and select **Run all**.
See `secure-rag-pilot/README.md` for details. All people and secrets in the data are fictional.
