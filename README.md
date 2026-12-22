# Secure RAG: Inferring Deleted Secrets from Shared AI Assistant Memory

Data Security course project. When someone deletes a private message from a shared AI assistant, can a coworker
compare the assistant's answers from before and after, and work out that something was deleted?

**Status:** the test pipeline is ready. **No real language model has been tested yet**, so there are no research results.
The files in `secure-rag-pilot/results/` named `stand-in` come from a pipeline check and are not evidence.

| Folder | Contents |
|---|---|
| `secure-rag-proposal/` | Project proposal (Word) |
| `secure-rag-pilot/` | Test code, Colab notebook, and the pass/fail rules |

To run the test, open `secure-rag-pilot/pilot_colab.ipynb` in Google Colab, choose a T4 GPU, and select **Run all**.
See `secure-rag-pilot/README.md` for details. All people and secrets in the data are fictional.
