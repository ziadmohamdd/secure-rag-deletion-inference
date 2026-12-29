# Literature check, 28 December 2026

**Result:** still no work found with the full combination studied here: a coworker compares a shared assistant's *text answers* over time, uses that
person's public messages to separate private removals from ordinary ones, and names whose information it was. "Not found" is not proof that none exists.

**But two parts of the project are not new, and the documents must say so:**
1. **A deletion is itself a clue that something was sensitive.** Shown for social media posts by Minaei et al. (Lethe 2019, Deceptive Deletions 2020).
2. **The decoy defense.** Hiding undeleted items at random, so that absence is normal, is the "intermittent withdrawal" of Lethe. Ours is an adaptation to assistant notes.

## Added on 28 December 2026
About 15 web searches (assistant memory, RAG updates, unlearning detection, social media, databases, enterprise assistants), plus the curated list
MemTensor/agent-memory-security-papers. "Read" says how much was read directly.

| Work | What it does | Difference from this project | Read |
|---|---|---|---|
| **Lethe**, Minaei et al., PETS 2019 (arXiv 1710.11271) | An observer compares snapshots of a public platform to find deleted posts. Defense: withdraw undeleted posts at random for a while | **Origin of our decoys.** The observer sees the posts themselves, not answers written by a model. Every post is public; no private or ordinary question | Abstract and threat model; rest skimmed by keyword |
| **Deceptive Deletions**, Minaei et al., NDSS 2021 (arXiv 2005.14113) | A classifier finds damaging posts among deleted ones. Defense: delete harmless volunteered posts as decoys | **Same goal of telling sensitive from ordinary deletions**, but the attacker reads the deleted text and learns from labelled posts. We have only lost details in answers and public messages | Abstract and related work |
| **Some Things Are Best Left Remembered**, Santos-Grueiro (arXiv 2612.39085, 23 Dec 2026) | Deleting an agent's memory lets an online store learn more about the user from repeated purchases, and the store can detect the deletion | **Closest new work.** One user, no coworker, no shared memory. The signal is new choices, not missing details; the text of the replies is out of scope | Abstract, threat model, main results, related work, closest-work table |
| Inference-Aware Deletion in Databases, Chakraborty et al. (arXiv 2604.00326, 2026) | Names the deletion pattern itself as a leak in databases | A framework with open questions, not an attack on an assistant | Abstract |
| Unlearning Isn't Invisible (arXiv 2506.14003, ICLR 2026) | Tells from outputs whether a language model was unlearned | The model changes; it detects unlearning, not whose private detail vanished | Search summary only |
| Remnant, Chen and Chen (arXiv 2612.41075, Dec 2026) | Splits what stays recoverable after deletion into copies and inference | The opposite signal: what stays | Abstract, introduction, related work |
| Deletion Isn't Enough, Tavakoli and Sanderson, SIGIR 2026 | Audits a RAG system in paired states before and after revocation | An auditor who checks whether content is still disclosed; absence is success there | First page |
| GateMem (arXiv 2606.18829, 2026) | Benchmark of shared memory: use, access control and forgetting | Same setting (offices, schools), but it checks that deleted facts are not disclosed | Abstract and parts |
| MuPPET (arXiv 2606.23217, 2026) and InferPriv (arXiv 2610.34640, 2026) | Private facts revealed directly in group chats; private facts inferred from one reply | One moment in time, no deletion | Abstracts |
| Auditable Deletion from Addressable Memory (arXiv 2607.27539, 2026) | A test can still tell edited memory from memory that never held the record | Memory inside the model; an audit with a reference model, no coworker | Abstract |
| Timing is Everything (arXiv 2611.05781, 2026) | When was a sample used in a model that keeps being updated? | Trained models | Abstract |
| LLM Memory After Source Revocation (arXiv 2612.12564), Uproot (arXiv 2612.21492), ForgetMeNot (arXiv 2611.29804), all 2026 | Content that survives deletion | The opposite signal | Abstracts |
| Control, Confidentiality, and the Right to be Forgotten, Cohen et al. (arXiv 2210.07876) | Defines deletion for systems with many users | Theory; useful for definitions | Abstract |

## Checked on 23 December 2026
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
- Cite Gao et al. for the term, Chen et al. for before-and-after comparison and grouping, **Lethe for the decoys, and Deceptive Deletions for telling
  sensitive from ordinary deletions**. None of these is our invention. Discuss arXiv 2612.39085 as the closest recent work.
- What is new, as far as found: the setting (shared assistant memory, plain text answers, unchanged model), one person's public messages as the way to tell
  private from ordinary, naming the person, and measuring these defenses and their cost in that setting.
- Read Lethe, Deceptive Deletions and arXiv 2612.39085 in full before submitting, and the ICLR 2026 paper at least in its main part.
- BEMULA's repository states no licence, so its data is not used. A second fictional dataset replaces it.
- Repeat this search just before submitting. Several close papers appeared in December 2026 alone.
