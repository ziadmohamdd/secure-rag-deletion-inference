# Literature check, 23 December 2026

**Result:** no work found in which a coworker compares a shared assistant's *answers* over time to infer that private information was removed,
uses public messages to decide that it was private, or tests a defense that hides the removal. This is "not found", not proof that none exists.

"Read" says how much was read directly. Parts seen only as an automatic summary are not relied on here.

| Work | What it does | Difference from this project | Read |
|---|---|---|---|
| Gao, Garg, Mahmoody, Vasudevan, PETS 2022 (arXiv 2202.03460) | **Defines "deletion inference"** for trained models: given access before and after, tell which of two records was deleted | Models that are retrained. By the authors' account the basic game does not try to hide that a deletion happened. No assistant memory | Sections 1 to 3 directly; middle part summary only |
| Chen et al., CCS 2021 (arXiv 2005.02205) | Two model versions reveal whether a sample was removed. Deleting in groups weakens the attack (AUC 0.972 to 0.842); label-only output almost stops it | Trained classifiers with confidence values | Main parts, including the defense table |
| Zanella-Béguelin et al., CCS 2020 (arXiv 1912.07942) | Compares two snapshots of a language model to extract the changed training text | Needs the model's word probabilities; the model itself changes | Main text directly |
| A Write-Path Reconciliation Leak in Shared Agent Memory (arXiv 2612.12108, Dec 2026) | A co-user of a shared Mem0 store makes the memory writer reveal another user's current or old value | **Closest setting.** The attacker writes wrong guesses; nothing is deleted, and answers over time are not compared | Full text |
| MemLeak, cross-user (arXiv 2610.04195, Oct 2026) | Another user's memories appear in a coworker's search results | One moment in time, no deletion | Most of the text |
| AfterDeleteBench (arXiv 2610.31366, 2026) | Deleted facts can still be recovered from derived summaries | The opposite signal: what stays, not what the removal shows. One user | Main text; not the appendices |
| Forget the Lineage (arXiv 2611.18133, 2026) | Cryptographic erasure of a memory and everything derived from it | Attacker sees storage, not answers. The authors say the lineage graph still leaks its shape | Main text |
| MemCut (arXiv 2610.21405, 2026) | Secrets can be rebuilt from other memories after deletion | No attacker who notices the deletion | Main text; not all appendices |
| AgentForgetBench (arXiv 2612.33038, Dec 2026) | How precisely memory systems delete | No attacker, one account | Main text |
| BEMULA (arXiv 2610.18052, 2026) | Memory systems pass at most 1.5% of forget requests | One user; it checks the forgotten fact, not the event | Main text and appendices |

## Consequences
- The paper must cite Gao et al. for the term and Chen et al. for before-and-after comparison and for grouping as a defense. Neither is our invention.
- What is new, as far as found: the setting (shared assistant memory, plain text answers, unchanged model), public messages as the way to tell private
  from ordinary, and tests of defenses that hide the removal.
- BEMULA's repository states no licence, so its data is not used. A second fictional dataset replaces it.
- Repeat this search before submitting the paper.
