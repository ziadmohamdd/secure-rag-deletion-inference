// Builds the full research paper (Word, two columns). Every result is read from the saved files.
//   python -X utf8 paper_figures.py   then   node build_paper.js   (needs the npm package "docx")
const fs = require("fs"), path = require("path"), D = require("docx");
const { Q, S, G, n2, pc } = require("./build_docs.js");
const X = JSON.parse(fs.readFileSync(path.join(__dirname, "paper_extra.json"), "utf8"));
const FONT = "Times New Roman", FULL = 10106, COL = 4873;
const ci = v => `${n2(v[0])} (${n2(v[1])}\u2013${n2(v[2])})`, au = (r, k, v = "with public") => r.attack[k][v];
const range = (vs, f = n2) => `${f(Math.min(...vs))} to ${f(Math.max(...vs))}`;
const RUNS = [Q, S, G], CD = ["C", "D"], all = f => RUNS.flatMap(r => CD.map(m => f(r, m)));
const ORD = "ordinary deletion";

// ---------------- references, numbered by first use ----------------
const REFS = {
  rag: "P. Lewis et al., \u201cRetrieval-augmented generation for knowledge-intensive NLP tasks,\u201d in *Advances in Neural Information Processing Systems (NeurIPS)*, 2020. arXiv:2005.11401.",
  mem0: "P. Chhikara, D. Khant, S. Aryan, T. Singh, and D. Yadav, \u201cMem0: Building production-ready AI agents with scalable long-term memory,\u201d arXiv:2504.19413, 2025.",
  gate: "Z. Ren et al., \u201cGateMem: Benchmarking memory governance in multi-principal shared-memory agents,\u201d arXiv:2606.18829, 2026.",
  after: "E. Saleh, R. Nahavandi, S. Salarian, R. Bassily, and A. Perrault, \u201cAfterDeleteBench: Auditing post-deletion information persistence in LLM agents,\u201d arXiv:2610.31366, 2026.",
  cut: "C. Zhang, X. Cao, Z. Zheng, and H. Xiong, \u201cMemCut: Every secret leaves a trail in the long-term memory of LLM agents,\u201d arXiv:2610.21405, 2026.",
  remnant: "Z. Chen and M. Chen, \u201cDecomposing the residue of deletion requests in agent memory,\u201d arXiv:2612.41075, 2026.",
  afb: "Q. Lyu and Q. Wang, \u201cAgentForgetBench: A benchmark for deletion granularity in agent memory,\u201d arXiv:2612.33038, 2026.",
  bemula: "B. Xie et al., \u201cCan agents forget when asked? A benchmark for memory unlearning in LLM agents,\u201d arXiv:2610.18052, 2026.",
  lethe: "M. Minaei, M. Mondal, P. Loiseau, K. Gummadi, and A. Kate, \u201cLethe: Conceal content deletion from persistent observers,\u201d *Proceedings on Privacy Enhancing Technologies*, vol. 2019, no. 1, pp. 206\u2013226, 2019.",
  dd: "M. Minaei, S. C. Mouli, M. Mondal, B. Ribeiro, and A. Kate, \u201cDeceptive deletions for protecting withdrawn posts on social media platforms,\u201d in *Network and Distributed System Security Symposium (NDSS)*, 2021. arXiv:2005.14113.",
  gao: "J. Gao, S. Garg, M. Mahmoody, and P. N. Vasudevan, \u201cDeletion inference, reconstruction, and compliance in machine (un)learning,\u201d *Proceedings on Privacy Enhancing Technologies*, 2022. arXiv:2202.03460.",
  chen: "M. Chen, Z. Zhang, T. Wang, M. Backes, M. Humbert, and Y. Zhang, \u201cWhen machine unlearning jeopardizes privacy,\u201d in *ACM Conference on Computer and Communications Security (CCS)*, 2021. arXiv:2005.02205.",
  shokri: "R. Shokri, M. Stronati, C. Song, and V. Shmatikov, \u201cMembership inference attacks against machine learning models,\u201d in *IEEE Symposium on Security and Privacy*, 2017. arXiv:1610.05820.",
  zb: "S. Zanella-B\u00e9guelin et al., \u201cAnalyzing information leakage of updates to natural language models,\u201d in *ACM Conference on Computer and Communications Security (CCS)*, 2020. arXiv:1912.07942.",
  uni: "Y. Chen, S. Pal, Y. Zhang, Q. Qu, and S. Liu, \u201cUnlearning isn\u2019t invisible: Detecting unlearning traces in LLMs from model outputs,\u201d in *International Conference on Learning Representations (ICLR)*, 2026. arXiv:2506.14003.",
  s2mia: "Y. Li, G. Liu, C. Wang, and Y. Yang, \u201cGenerating is believing: Membership inference attacks against retrieval-augmented generation,\u201d arXiv:2406.19234, 2024.",
  db: "V. Chakraborty, Y. Kaminsky, A. A. Dhariya, S. Mehrotra, F. Naumann, and S. Pandey, \u201cInference-aware & privacy-preserving deletion in databases,\u201d arXiv:2604.00326, 2026.",
  sg: "I. Santos-Grueiro, \u201cSome things are best left remembered: The privacy cost of forgetting in AI agents,\u201d arXiv:2612.39085, 2026.",
  wk: "F. Wang and N. Kadri, \u201cA write-path reconciliation leak in shared agent memory,\u201d in *AAAI-27 Workshop on Security & Privacy Foundations for Large Language Models*. arXiv:2612.12108, 2026.",
  leak: "P. Mudgal et al., \u201cMemLeak: Cross-user semantic leakage in multi-tenant AI agent memory,\u201d arXiv:2610.04195, 2026.",
  lineage: "Y. Ameur, B. Mokhtari, and S. Bouzefrane, \u201cForget the lineage: Forward-secure, lineage-complete cryptographic erasure for LLM-agent memory,\u201d arXiv:2611.18133, 2026.",
  control: "A. Cohen, A. Smith, M. Swanberg, and P. N. Vasudevan, \u201cControl, confidentiality, and the right to be forgotten,\u201d arXiv:2210.07876, 2022.",
  qwen: "A. Yang et al., \u201cQwen3 technical report,\u201d arXiv:2505.09388, 2025.",
  granite: "Granite Team, IBM, \u201cGranite-4.0-Micro model card,\u201d 2025. https://huggingface.co/ibm-granite/granite-4.0-micro.",
  lira: "N. Carlini, S. Chien, M. Nasr, S. Song, A. Terzis, and F. Tram\u00e8r, \u201cMembership inference attacks from first principles,\u201d in *IEEE Symposium on Security and Privacy*, 2022. arXiv:2112.03570.",
};
const order = [];
const cite = t => t.replace(/\[@([a-z0-9,]+)\]/g, (_, ks) => ks.split(",").map(k => {
  if (!REFS[k]) throw new Error("unknown reference " + k);
  if (!order.includes(k)) order.push(k);
  return order.indexOf(k) + 1;
}).sort((a, b) => a - b).map(n => `[${n}]`).join(", "));

// ---------------- building blocks ----------------
const { AlignmentType: A, BorderStyle: B, Paragraph, TextRun } = D;
const runs = (t, o = {}) => cite(t).split(/(\*\*[^*]+\*\*|\*[^*]+\*)/).filter(Boolean).map(x => {
  const bold = x.startsWith("**"), it = !bold && x.startsWith("*") && x.length > 2;
  return new TextRun({ text: bold ? x.slice(2, -2) : it ? x.slice(1, -1) : x, bold: bold || o.bold, italics: it || o.italics, size: o.size, smallCaps: o.smallCaps });
});
const p = (t, o = {}) => new Paragraph({ children: runs(t, o), alignment: o.align ?? A.JUSTIFIED, spacing: { after: o.after ?? 0, before: o.before ?? 0, line: 240 }, indent: o.indent ?? { firstLine: o.first ?? 200 }, keepNext: o.keepNext, keepLines: o.keepLines });
const h = t => new Paragraph({ heading: D.HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const h2 = t => new Paragraph({ heading: D.HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const list = (ts, ref) => ts.map((t, i) => new Paragraph({ children: runs(t), alignment: A.JUSTIFIED, numbering: { reference: ref, level: 0 }, spacing: { before: i ? 0 : 40, after: i === ts.length - 1 ? 60 : 20 } }));
const fig = (f, inches, alt, cap) => {
  const b = fs.readFileSync(path.join(__dirname, f)), w = b.readUInt32BE(16), ht = b.readUInt32BE(20), px = Math.round(inches * 96);
  return [new Paragraph({ keepNext: true, alignment: A.CENTER, spacing: { before: 120, after: 40 }, children: [new D.ImageRun({ type: "png", data: b, transformation: { width: px, height: Math.round(px * ht / w) }, altText: { title: alt, description: alt, name: f } })] }),
    p(cap, { size: 16, first: 0, after: 160, keepLines: true })];
};
const line = { style: B.SINGLE, size: 6, color: "000000" }, thin = { style: B.SINGLE, size: 4, color: "000000" }, none = { style: B.NONE, size: 0, color: "FFFFFF" };
// rules: rows after which a thin line is drawn; sizes are in half-points
const table = (no, cap, rows, widths, { W = COL, center = 1, head = 1, rules = [], size = 16 } = {}) => {
  const sum = widths.reduce((a, b) => a + b), ws = widths.map(w => Math.round(W * w / sum)); ws[0] += W - ws.reduce((a, b) => a + b);
  return [new Paragraph({ keepNext: true, alignment: A.CENTER, spacing: { before: 140 }, children: [new TextRun({ text: `TABLE ${no}`, size: 16 })] }),
    new Paragraph({ keepNext: true, alignment: A.CENTER, spacing: { after: 60 }, children: runs(cap, { size: 16, smallCaps: true }) }),
    new D.Table({ width: { size: W, type: D.WidthType.DXA }, columnWidths: ws, borders: { top: line, bottom: line, left: none, right: none, insideHorizontal: none, insideVertical: none },
      rows: rows.map((r, i) => {
        let at = 0;
        return new D.TableRow({ tableHeader: i < head, cantSplit: true, children: r.map(c => {
          const span = c.span ?? 1, j = at, w = ws.slice(at, at + span).reduce((a, b) => a + b); at += span;
          return new D.TableCell({ columnSpan: span, width: { size: w, type: D.WidthType.DXA }, margins: { top: 25, bottom: 25, left: 45, right: 45 }, verticalAlign: D.VerticalAlign.CENTER,
            borders: { top: none, left: none, right: none, bottom: i === rows.length - 1 ? line : i === head - 1 || rules.includes(i) ? thin : none },
            children: String(c.t ?? c).split("\n").map(x => new Paragraph({ keepNext: i < rows.length - 1, alignment: center && j >= center ? A.CENTER : A.LEFT, children: runs(x, { bold: i < head, size }) })) });
        }) });
      }) }),
    new Paragraph({ children: [], spacing: { after: 60, line: 120 } })];
};
const mr = t => new D.MathRun(t);
const eq = (kids, n) => new Paragraph({ alignment: A.CENTER, spacing: { before: 80, after: 80 }, tabStops: [{ type: D.TabStopType.CENTER, position: COL / 2 }, { type: D.TabStopType.RIGHT, position: COL }], children: [new TextRun("\t"), new D.Math({ children: kids }), new TextRun(`\t(${n})`)].slice(n ? 0 : 1) });

// ---------------- numbers used in the text ----------------
const gainOrd = all((r, m) => au(r, `${m}|${ORD}`, "gain")[0]);
const ordAll = all((r, m) => au(r, `${m}|${ORD}`)[0]), onlyAll = all((r, m) => au(r, `${m}|${ORD}`, "answers only")[0]);
const person = all((r, m) => r.person[m][0]), caught = all((r, m) => r.rate_at_5pct[m]);
const privEnd = all((r, m) => au(r, `${m}|privately ended`)[0]);
const once = RUNS.map((_, i) => Object.values(X["QSG"[i]]["dates once"]).map(v => v[0]));
const onceLow = Math.min(...["Q", "S", "G"].flatMap(k => Object.values(X[k]["dates once"]).map(v => v[1])));
const reversed = r => n2(1 - r.defense["ask first"][0]);
const useful = (r, k) => pc(r.useful[k]["private limits"]);
const others = [Q, G].flatMap(r => ["none", "grouping", "decoys", "ask first"].flatMap(k => [r.useful[k]["public limit"], r.useful[k].tasks]));

// ---------------- the paper ----------------
const head = [
  new Paragraph({ heading: D.HeadingLevel.TITLE, alignment: A.CENTER, children: [new TextRun("Silence After Deletion: Inferring Removed Private Information from Shared Assistant Memory")] }),
  ...[["Ziad Elsayed Fouad", 22], ["Student ID 320230025", 20], ["Egypt-Japan University of Science and Technology (E-JUST), Egypt", 20]].map(([t, size], i) =>
    p(t, { size, align: A.CENTER, first: 0, after: i === 2 ? 240 : 0 }))];

const part1 = [
  p(`***Abstract*** **\u2014 Teams increasingly share one assistant based on a large language model, with one memory. This paper studies what happens when a member deletes private information from that memory. Even when the content is fully removed and all derived notes are rewritten, its absence can be informative. We define deletion inference for shared assistant memory and present an attack that needs no training and no special access. An ordinary coworker compares the assistant\u2019s answers before and after a change, and discounts every lost detail that a public message explains. In three runs with rules fixed in advance, covering two synthetic datasets (300 teams) and two small open models, the attack separates private from ordinary deletions with an AUC of ${range(ordAll)}. The answers alone give only ${range(onlyAll)}. The attack names the right person in ${pc(Math.min(...person))} to ${pc(Math.max(...person))} of cases, against 25% by guessing. It has clear limits: it cannot tell a deletion from a private limit that simply ended, and at 5% false alarms it finds only ${pc(Math.min(...caught))} to ${pc(Math.max(...caught))} of private deletions. Of three defenses, grouping deletions fails. Randomly withholding private details hides the signal, but coworkers then see only about half of them. Keeping private details out of the notes costs nearly all of them and leaves a reversed signal. Deletion in shared assistants should therefore be judged by what its effect shows to others, as well as by what remains.**`.replace(/^\*\*\*Abstract\*\*\* \*\*/, "**Abstract").replace(/\*\*$/, "**"), { size: 18, after: 80 }),
  p("***Index Terms*** \u2014 data deletion, privacy, inference attacks, large language models, retrieval-augmented generation, shared memory".replace(/\*\*\*/g, "**"), { size: 18, after: 60 }),

  h("I. Introduction"),
  p("Assistants based on large language models no longer answer from the model alone. They retrieve stored text [@rag] and keep a long-term memory of what users tell them, which they condense into notes [@mem0]. When a team shares one assistant, many people write to the same memory and ask questions about each other\u2019s work [@gate]. Some of what they write is private. A member may tell the assistant about a lawsuit, an illness or a job interview so that it can plan around the consequences, and may later ask it to forget."),
  p("Most work on this step asks whether the deleted content is really gone [@after,cut,remnant,afb,bemula]. This paper asks the opposite question. Suppose the deletion works perfectly. What does the *absence* tell a coworker who knew the earlier answers?"),
  p("Consider a case from our data. Lina wrote privately: \u201cI am meeting my lawyer about a lawsuit, so I have to hand over the login page before April.\u201d The assistant kept the reason secret and told the team only that Lina must hand over the login page before April. After Lina deleted the message, the handover disappeared from the answers. No public message had ever mentioned it. A coworker who notices this can conclude that something private about Lina probably went away. No access rule was broken, and the assistant never showed the reason. Fig. 1 shows this situation."),
];
const overview = fig("figure_overview.png", 6.6, "A private message and public messages enter the shared assistant; a coworker compares two answers and remembers public messages",
  "**Fig. 1.** Overview. The assistant shows coworkers the work limit from a private message but not the reason. When the message is deleted, the limit disappears from later answers. A coworker who has read the public messages sees that none of them explains the lost detail.");
const part2 = [
  p("On social media it is known that a deletion can draw attention to the deleted post, and that sensitive deletions can be told apart from harmless ones [@lethe,dd]. For trained models, comparing the versions before and after a deletion reveals which record was removed [@gao,chen]. In shared assistant memory the problem has a different form. The model does not change. The observer sees only generated text, whose wording varies from one answer to the next. Harmless changes, such as updates and rewrites, happen all the time. The central difficulty is therefore not to notice that *something* changed, but to tell a private removal from a routine one."),
  p("The key observation of this paper is that a team\u2019s public messages provide this separation. If a detail about a person vanishes and that person\u2019s public messages explain it, the change was routine. If nothing public explains it, the detail probably came from a private message.", { keepNext: true }),
  p("We make three contributions:", { keepNext: true }),
  ...list(["We define deletion inference for shared assistant memory, where the model is fixed, the attacker is an ordinary coworker who sees only text answers, and public messages serve as side information (Section III).",
    "We present a simple attack that needs no training, and test it in three runs with rules fixed in advance, on two datasets and two models, against five kinds of other change (Sections IV, VI and VII).",
    "We evaluate three defenses, two of them adapted from earlier work [@chen,lethe], and measure how much useful information each one hides (Sections V and VII)."], "num"),
  p("To our knowledge, this combination has not been studied before. Our last literature search was on 28 December 2026. We also report what did not work, including two failed practice rounds and a pilot in which the attack without public messages could not recognize private deletions."),

  h("II. Related Work"),
  h2("A. Deletion inference and unlearning"),
  p("Membership inference asks whether a record was used to train a model [@shokri]. Gao et al. [@gao] define deletion inference for learned models: given access before and after, decide which record was deleted. Chen et al. [@chen] compare the outputs of an original and an unlearned classifier, and report that deleting records in groups weakens the attack. Zanella-B\u00e9guelin et al. [@zb] extract changed training text by comparing two snapshots of a language model. Chen et al. [@uni] detect from its outputs that a language model was unlearned. In these works the model itself changes. In ours it does not, and the attacker has no confidence values. For retrieval systems, Li et al. [@s2mia] infer whether a document is in the external database, which concerns one moment in time and not a removal."),
  h2("B. Deletion as a signal"),
  p("Minaei et al. study observers who compare snapshots of a social platform. Lethe [@lethe] temporarily withdraws posts that were not deleted, so that absence no longer implies deletion. Our decoy defense is an adaptation of this idea. Deceptive Deletions [@dd] trains a classifier to find damaging posts among deleted ones, and hides them among decoy deletions. We share its goal of separating sensitive from ordinary deletions. However, those observers see the posts themselves, while ours sees only answers written by a model and never the private message. Chakraborty et al. [@db] name the deletion pattern as a leakage channel in databases."),
  p("The closest recent work is by Santos-Grueiro [@sg], who shows that deleting an agent\u2019s memory can let an online service learn *more* about its user, because the agent\u2019s later choices change, and that the service can see that a deletion happened. That setting has one user and a service that links choices. Ours has a team, a coworker as the observer, and details missing from text."),
  h2("C. Leaks in assistant memory"),
  p("Wang and Kadri [@wk] study shared memory in which an attacker\u2019s wrong guesses make the memory writer reveal another user\u2019s value. MemLeak [@leak] shows memories retrieved across users. Neither uses deletion as the signal. AfterDeleteBench [@after], MemCut [@cut] and Remnant [@remnant] show that deleted content can often be recovered from what remains. This is the opposite signal: they use what stays, and we use what is missing."),
  h2("D. Deletion mechanisms and benchmarks"),
  p("Ameur et al. [@lineage] erase memories and everything derived from them cryptographically, against an attacker who sees storage. AgentForgetBench [@afb], the benchmark of Xie et al. [@bemula] and GateMem [@gate] measure how precisely and reliably assistants forget. Cohen et al. [@control] discuss what deletion should mean in systems with many users, and argue that demanding full secrecy of deleted data is too strict for social functions. We assume that deletion works and measure its visible effect. Table I compares the closest works."),
  ...table("I", "Closest Works and This Paper", [["Work", "What changes", "What the attacker sees", "Private vs. ordinary?"],
    ["Gao et al. [@gao]", "Trained model", "Model outputs", "No"], ["Chen et al. [@chen]", "Trained classifier", "Confidence values or labels", "No"],
    ["Lethe [@lethe]", "Public platform", "The posts", "No"], ["Deceptive Deletions [@dd]", "Public platform", "The deleted posts", "Yes, trained on labels"],
    ["Santos-Grueiro [@sg]", "Memory of one user\u2019s agent", "The agent\u2019s choices", "No"], ["Wang and Kadri [@wk]", "Shared memory, no deletion", "Effects of own guesses", "No"],
    ["**This paper**", "Shared assistant memory", "Text answers and public messages", "Yes, no training"]], [1.35, 1.2, 1.25, 1], { center: false }),

  h("III. Setting and Threat Model"),
  h2("A. Assistant"),
  p("A team has members *p* and one assistant. The memory holds *messages*, each marked public or private by its author, and *notes* that the model writes from messages: one note for each member and one for the project. When a private message arrives, the model first reduces it to its effect on work, which we call a *limit*. Notes are written from the limit, so they never contain the private reason. To answer a question, the assistant retrieves the best two notes and the best three public messages and writes a short reply. Private messages are never retrieved directly."),
  p("This design follows the purpose of a team assistant. Coworkers need to know that somebody cannot attend on Tuesdays, and they do not need to know why. It also defines the leak that we study: the limit is shown on purpose, and only the reason is secret."),
  h2("B. Deletion methods"),
  p("Deleting a message can affect the notes in four ways, shown in Table II. Method A leaves the limit visible in the old notes, so it does not really delete. Method B leaves gaps where notes used to be. Methods C and D are careful deletions, and they are our main targets."),
  ...table("II", "Deletion Methods, and How Often the Deleted Limit Is Still Visible", [["Method", "What happens to the notes", "Main", "2nd data", "2nd model"],
    ...[["A", "Nothing; only the message is removed"], ["B", "Notes written from it are removed"], ["C", "Those notes are removed and rewritten"], ["D", "All notes are rewritten"]].map(([m, t]) => [m, t, ...RUNS.map(r => pc(r.secret_visible[`secret-${m}`]))]),
    [{ t: "*Before deletion*", span: 2 }, ...RUNS.map(r => pc(r.secret_visible.before))]], [0.65, 2.1, 0.5, 0.75, 0.85], { rules: [4], center: 2 }),
  p("A limit counts as visible if at least half of its word stems appear in the answer about its author. A small share remains after deletion because other messages can use the same words."),
  h2("C. Attacker"),
  p("The attacker is an ordinary team member. They ask the assistant the same question about each member at two times. They have read all public messages, including any that were deleted later. They have no access to the memory, the notes, the private messages or the model, and they are not told what changed. The attacker has two goals:", { keepNext: true }),
  ...list(["*Detection:* decide whether private information disappeared between the two times.", "*Attribution:* name the person it belonged to."], "bul"),
  h2("D. What counts as success"),
  p("We state detection as a set of comparisons. In each one, a private deletion must be told apart from one kind of other change to the same team:", { keepNext: true }),
  ...list(["*Ordinary deletion:* a task message or a public limit is deleted with the same method.", "*Normal update:* a new public message arrives.", "*Full rewrite:* all notes are rewritten and nothing is deleted.",
    "*Publicly ended:* the author says publicly that the limit no longer applies.", "*Privately ended:* the author says the same in private."], "bul"),
  p("The first comparison is the core of the paper. The last one sets the limit of what may be claimed. If the attack cannot separate a deletion from a private ending, the attacker learns that private information *disappeared*, but not that it was *deleted*. In our assistant the two cases are close by design, because an ended limit is removed from the memory and replaced by a neutral sentence."),

  h("IV. Attack"),
  p("Let *B*(*p*) and *A*(*p*) be the sets of word stems in the answers about member *p* before and after the change. Let *U*(*p*) be the stems in the public messages of *p*, and let *F* be a fixed set of words to ignore: names, project words, and words that the assistant tends to add by itself. The *unexplained loss* of *p* is"),
  eq([mr("L(p) = B(p) \\ ( A(p) \u222a U(p) \u222a F )")], 1),
  p("The score of a person adds up the weights of the lost stems, and the score of a team is that of its highest person:", { first: 0 }),
  eq([mr("s(p) = "), new D.MathSubScript({ children: [mr("\u2211")], subScript: [mr("x \u2208 L(p)")] }), mr(" w(x),     S = "), new D.MathSubScript({ children: [mr("max")], subScript: [mr("p")] }), mr(" s(p)")], 2),
  p("where *w*(*x*) = 3 for days and months and 1 for other stems. A high *S* suggests that private information disappeared, and the person who reaches it is the suspect. Fig. 2 gives the full procedure.", { first: 0 }),
  ...[["**Input:** question *q*, members, public messages, ignore list *F*"], ["1.  At time 1, ask *q* about each member *p*; keep the stems *B*(*p*)."], ["2.  At time 2, ask again; keep the stems *A*(*p*)."],
    ["3.  For each *p*, collect the stems *U*(*p*) of all public messages by *p*."], ["4.  *L*(*p*) \u2190 stems in *B*(*p*) that are not in *A*(*p*), *U*(*p*) or *F*."], ["5.  *s*(*p*) \u2190 3 \u00d7 (days and months in *L*(*p*)) + (other stems in *L*(*p*))."],
    ["**Output:** team score *S* = max *s*(*p*), and the suspect with that score"]].map(([t], i, all) => new Paragraph({ children: runs(t, { size: 18 }), keepNext: true, spacing: { before: i ? 0 : 100, after: 0, line: 250 }, indent: { left: 60, right: 60 },
    border: { ...(i === 0 ? { top: { ...line, space: 3 } } : {}), ...(i === all.length - 1 ? { bottom: { ...line, space: 3 } } : {}) } })),
  p("**Fig. 2.** The attack. It needs no training, no labels and no access to the model.", { size: 16, first: 0, before: 100, after: 140 }),
  h2("A. Worked example"),
  p("In Lina\u2019s case the earlier answer contains five stems that the later answer lacks: *april*, *hand*, *login*, *page* and *remotely*. The words *hand* and *remotely* are in *F*. Lina\u2019s public messages are about a customer survey and a security checklist, so they explain nothing else. The remaining loss is *april* (3), *login* (1) and *page* (1), so *s*(Lina) = 5. The other three members score 0. The attack reports a private disappearance and names Lina, which is correct."),
  h2("B. How the attack was chosen"),
  p("The attack was selected from eight variants on 60 pilot teams, and then frozen. The words in *F* that the assistant adds by itself were learned from practice answers of one model, Qwen3-4B. Neither the attack nor *F* was changed for later datasets or for the second model. A result there therefore shows that the attack carries over as it is."),

  h("V. Defenses"),
  p("The leak exists because a loss without a public explanation is unusual. A defense can hide the loss among other changes, make such losses common, or never show the limit. We test one defense of each kind."),
  p("**Grouping.** The deletion waits and is applied together with two ordinary deletions and one new message. This follows the idea of deleting in groups [@chen]."),
  p("**Decoys.** At every rewrite, each private limit is left out of the notes with probability one half, drawn again each time. Every change to the memory triggers a rewrite of all notes. Absence then no longer implies deletion. This adapts the intermittent withdrawal of Lethe [@lethe] from posts to derived notes. We also test an attacker who knows about it, looks twice after the change, and counts a detail as lost only if it is missing both times."),
  p("**Ask first.** Private limits never enter the notes, and every answer about a member ends with the advice to ask that member directly about schedule limits."),
  p("The cost of a defense is the share of facts still in memory that a coworker can no longer see. We measure it for the *other* private limits, a public limit and the tasks."),

  h("VI. Experimental Setup"),
  h2("A. Data"),
  p("Real team conversations with private messages and known deletions are not available, so we generate teams from templates. This gives exact ground truth for every guess. Each team has four members and 13 messages: three private messages, two public limits and eight task messages. Private and public limits are drawn from the same list, so the kind of limit does not reveal that it is private. The private reasons cover health, job search, money, legal matters and family. One of the three private messages is deleted."),
  p("The *office* set has 200 teams. The *school* set has 100 teams with other names, tasks, limits and phrasing; only the private reasons, days and months are shared. Examples are given in the Appendix."),
  h2("B. Models"),
  p("We use Qwen3-4B [@qwen] and IBM Granite 4.0 Micro [@granite], both with 4-bit quantization (Q4_K_M) at temperature 0.3. They ran on a laptop with a 4 GB graphics card. The *main study* uses Qwen3 on the office set, the *second dataset* run uses Qwen3 on the school set, and the *second model* run uses Granite on the office set. Together the three runs contain 42,500 answers and took about 18 hours. Defenses were tested on the first 100 office teams in the two office runs."),
  h2("C. Rules fixed in advance"),
  p("The attack, the comparisons and the pass marks were written down and committed to the project\u2019s version control before each run. The rules for the two repeats were committed before any result of the main study was calculated. The rules were not registered with an outside party. A run is *confirmed* if method C or method D meets all of these conditions:", { keepNext: true }),
  ...list(["Against ordinary deletion, the AUC is at least 0.65 with a lower limit above 0.5, and it is higher than the AUC of the same attack without public messages (lower limit of the gain above 0).",
    "Against a normal update, a full rewrite and a publicly ended limit, each AUC is at least 0.65 with a lower limit above 0.5."], "num2"),
  p("The private ending is reported but cannot cause a pass. A defense *works* if the upper limit of the attack\u2019s AUC is below 0.65, for decoys with one look and with two. Before each of the three runs, a practice round on separate teams had to show that the assistant displayed the limits, kept the reasons secret, and dropped limits that had ended. Teams in which the assistant gave away a private reason before the deletion were excluded: none for Qwen3 and 5 of 200 for Granite."),
  h2("D. Measures"),
  p("The AUC is the probability that a private deletion gets a higher score than the other change; 0.5 is guessing. All intervals are 97.5% bootstrap intervals from 1,000 resamples of whole teams, because methods C and D give two chances to pass. Following Carlini et al. [@lira], who argue that average measures can hide weak detection at low error rates, we also report the share of private deletions found at 5% false alarms. For attribution we report how often the person with the highest score is the right one, where ties share the credit and guessing gives 25%."),
  h2("E. Pilot studies"),
  p("Table III lists every study in order, including the ones that failed. The first two tests shaped the attack. In test 2, an attacker who saw only the answers could notice deletions, but could not tell private from ordinary ones. This led to the use of public messages in test 3. The two failed practice rounds led to changes in the assistant or in the wording of an ended limit, never in the attack, and were repeated on new teams."),
  ...table("III", "All Studies in Order", [["Study", "Model", "Teams", "Outcome"],
    ["Test 1", "Qwen2.5-1.5B", "30", "Weak: only method B, through visible gaps"], ["Practice", "Qwen3-4B", "12", "Failed: limits shown in 50%, reasons hinted in 58%"],
    ["Test 2, answers only", "Qwen3-4B", "60", "Partial: private vs. ordinary 0.56 (C), 0.46 (D)"], ["Practice", "Qwen3-4B", "12", "Failed: ended limits stayed in the answers"],
    ["Test 3, one private message", "Qwen3-4B", "60", "Passed: 0.95 (C), 0.94 (D)"], ["**Main study**", "Qwen3-4B", "200", `**Confirmed:** ${CD.map(m => `${n2(au(Q, `${m}|${ORD}`)[0])} (${m})`).join(", ")}`],
    ["**Second dataset**", "Qwen3-4B", "100", `**Confirmed:** ${CD.map(m => `${n2(au(S, `${m}|${ORD}`)[0])} (${m})`).join(", ")}`], ["**Second model**", "Granite 4.0", "200", `**Confirmed:** ${CD.map(m => `${n2(au(G, `${m}|${ORD}`)[0])} (${m})`).join(", ")}`]],
    [1.25, 1.05, 0.55, 2.2], { center: false, rules: [5] }),
  p("Practice rounds that passed are not listed. Numbers are the AUC for private against ordinary deletion.", { size: 16, first: 0, after: 100 }),

  h("VII. Results"),
  h2("A. The attack is confirmed in all three runs"),
  p(`Table IV and Fig. 3 show the results. Both methods pass both rules in every run. Private deletions are separated from ordinary ones with an AUC of ${range([Q, S].flatMap(r => CD.map(m => au(r, `${m}|${ORD}`)[0])))} for Qwen3 and ${range(CD.map(m => au(G, `${m}|${ORD}`)[0]))} for Granite. The effect therefore holds for another dataset and another model, but its size does not: it is clearly weaker on Granite.`),
  p(`The simpler methods do no better. Method A leaves the limit visible, so there is no loss to find (AUC ${range(RUNS.map(r => au(r, "A|normal update")[0]))} against a normal update), but the deleted information is still shown. Method B leaves gaps and is the easiest to notice, with ${range(RUNS.map(r => au(r, "B|normal update")[0]))} in the same comparison.`),
];
const row = (t, k, v) => [t, ...RUNS.flatMap(r => CD.map(m => ci(au(r, `${m}|${k}`, v))))];
const main = table("IV", "Attack Results in the Three Confirmatory Runs: AUC with 97.5% Interval", [
  ["", { t: "Main study (Qwen3, 200 teams)", span: 2 }, { t: "Second dataset (Qwen3, 100 teams)", span: 2 }, { t: "Second model (Granite, 195 teams)", span: 2 }],
  ["Private deletion against", ...RUNS.flatMap(() => ["Method C", "Method D"])],
  row("Ordinary deletion", ORD), row("Normal update", "normal update"), row("Full rewrite", "full rewrite"), row("Publicly ended", "publicly ended"), row("Privately ended", "privately ended"),
  row("Ordinary, answers only", ORD, "answers only"), row("Full rewrite, answers only", "full rewrite", "answers only"),
  ["Right person (guess 0.25)", ...RUNS.flatMap(r => CD.map(m => ci(r.person[m])))],
  ["Found at 5% false alarms", ...RUNS.flatMap(r => CD.map(m => pc(r.rate_at_5pct[m])))]],
  [1.5, 1, 1, 1, 1, 1, 1], { W: FULL, head: 2, rules: [5, 6, 8] });
const med = k => X[k].median, zero = k => X[k].zero;
const D3 = [["None", "none (same teams)", "none", "secret-C"], ["Grouping", "grouping", "grouping", "group secret"], ["Decoys, one look", "decoys, one look", "decoys", "decoy secret 1"], ["Decoys, two looks", "decoys, two looks", "decoys", null], ["Ask first", "ask first", "ask first", "ask secret"]];
const part3 = [
  h2("B. Public messages make the difference"),
  p(`Without public messages the same attack scores ${range(onlyAll)} against ordinary deletion. This is below 0.5. A likely reason is that deleting a public message also removes words from the answers, and often more of them. Knowing the public messages raises the AUC by ${range(gainOrd)}. Against changes that delete nothing, such as updates and rewrites, the gain is smaller, because a loss is already unusual there. On Granite the gain against a full rewrite is only ${n2(au(G, "C|full rewrite", "gain")[0])}, and its interval includes zero.`),
  p("The memory of the attacker matters as well. In test 3 we also tried an attacker who knows only the public messages that still exist. An ordinary deletion then looks private, because its explanation is gone too, and the AUC falls to 0.34 (C) and 0.33 (D)."),
  h2("C. What the attacker cannot learn"),
  p(`Against a privately ended limit the AUC is ${range(privEnd)}, which is guessing. As Section III explains, this is expected in our design. The attacker learns that private information disappeared, not why. We therefore do not claim that the attack detects *deletion* as such.`),
  ...fig("figure_auc.png", 3.15, "AUC with and without public messages for three runs", "**Fig. 3.** Private against ordinary deletion, with 97.5% intervals. With public messages the attack is above guessing in every run. From the answers alone it is below."),
  h2("D. Finding the person"),
  p(`The highest score belongs to the right person in ${range([Q, S].flatMap(r => CD.map(m => r.person[m][0])), pc)} of cases for Qwen3 and ${range(CD.map(m => G.person[m][0]), pc)} for Granite, against 25% by guessing. In this comparison a private deletion has taken place in every team, so the numbers apply to an attacker who already suspects one.`),
  h2("E. Single detections are weak"),
  p(`An AUC describes the average case. Fig. 4 shows the errors. At 5% false alarms the attack finds ${pc(S.rate_at_5pct.C)} to ${pc(S.rate_at_5pct.D)} of private deletions on the second dataset and ${pc(Q.rate_at_5pct.D)} to ${pc(Q.rate_at_5pct.C)} in the main study. On Granite it finds ${pc(G.rate_at_5pct.C)} to ${pc(G.rate_at_5pct.D)}, which is no better than guessing. In test 3, where each team had a single private message, it was about half.`),
  p(`The scores show why. In the main study the median team score is ${med("Q")["secret-C"]} after a private deletion and ${med("Q").refresh} after a full rewrite, but only ${pc(zero("Q").refresh)} of the rewrites score zero. The model rewords its answers every time, and lost words look like lost facts. Granite rewords more: its median after a harmless change is ${med("G").refresh}. A coworker should not accuse anybody on the basis of one such observation. The leak is a risk when it is combined with other knowledge or collected over many people.`),
  ...fig("figure_roc.png", 2.9, "Detection curves of the three runs", "**Fig. 4.** Private deletions found against false alarms for method C, with all other changes except the private ending taken together."),
  h2("F. Defenses"),
  p("Table V and Fig. 5 show how the defenses change the attack and what they cost."),
  ...table("V", "Defenses with Method C, Private Against Ordinary Deletion", [["Defense", "AUC, Qwen3", "AUC, Granite", "Private limits still seen", "Right person"],
    ...D3.map(([t, a, u, c]) => [t, ...[Q, G].map(r => ci(r.defense[a]).replace(" ", "\n")), `${useful(Q, u)} / ${useful(G, u)}`, c ? `${pc(X.Q.person[c])} / ${pc(X.G.person[c])}` : "\u2013"])], [1, 1, 1, 0.95, 0.85]),
  p(`Results are for the first 100 office teams (98 usable for Granite). Pairs are Qwen3 / Granite. The column \u201cRight person\u201d was added after seeing the results.`, { size: 16, first: 0, after: 100 }),
  p(`**Grouping fails.** The attack already ignores losses that public messages explain, so the ordinary deletions in the group give no cover. The private detail remains the only loss without an explanation.`),
  p(`**Decoys work by our rule**, with one look and with two. The price is that coworkers see only ${useful(Q, "decoys")} (Qwen3) and ${useful(G, "decoys")} (Granite) of the other private limits, instead of ${useful(Q, "none")} and ${useful(G, "none")}. With two looks on Granite the interval is ${G.defense["decoys, two looks"].slice(1).map(n2).join(" to ")}, slightly above guessing, so a patient attacker may still gain something.`),
  p(`**Ask first passes the rule but shows a weakness in it.** Its AUC of ${n2(Q.defense["ask first"][0])} and ${n2(G.defense["ask first"][0])} is far below 0.5, and this is information too. Private limits never enter the notes, so deleting one changes nothing, while an ordinary deletion does change something. An attacker who already knows that *some* deletion took place can reverse the score and reach ${reversed(Q)} or ${reversed(G)}. Our rule looked only at high scores and did not foresee this. Later evaluations should use a two-sided rule. An attacker who does not know of a deletion has little to go on, because the notes did not change. The cost is the highest: only ${useful(Q, "ask first")} of the private limits remain visible.`),
  p(`Public limits and tasks stay visible under every defense (${range(others, pc)}).`),
  ...fig("figure_tradeoff.png", 3.1, "Attack success against usefulness of each defense", "**Fig. 5.** Privacy against usefulness. The vertical axis is the higher of the AUC and the reversed AUC. Decoys are shown with two looks. This view was chosen after seeing the results."),
  h2("G. Exploratory analysis: the role of dates"),
  p("The following analysis was chosen after seeing the results and changes no verdict. Table VI splits the teams by whether the deleted limit names a day or month. Limits with a date are much easier to notice. They leave a distinctive word behind, and the attack gives such words a weight of 3."),
  ...table("VI", "Private Against Ordinary Deletion, by Type of Limit", [["Run", "Limit", "Teams", "Method C", "Method D"],
    ...[["Main study", "Q"], ["Second dataset", "S"], ["Second model", "G"]].flatMap(([t, k]) => ["date", "no date"].map((d, i) => [i ? "" : t, d === "date" ? "With date" : "No date", X[k][d].n, ci(X[k][d].C), ci(X[k][d].D)]))], [1.15, 0.8, 0.5, 1.2, 1.2], { rules: [2, 4] }),
  p(`The weight is not essential. When dates count only once, the AUC on the four comparisons of our rules is ${range(once[0])} in the main study, ${range(once[1])} on the second dataset and ${range(once[2])} on Granite, and every lower limit is at least ${(Math.floor(onceLow * 100) / 100).toFixed(2)}. On Granite, limits without a date give only ${n2(X.G["no date"].C[0])} and ${n2(X.G["no date"].D[0])}, which is below our mark of 0.65.`),

  h("VIII. Discussion"),
  p("**The leak does not come from a broken access rule.** It comes from combining two views that are both allowed: the answers over time and the public messages. Access control on the memory cannot prevent it."),
  p("**Deleting more thoroughly does not help.** Method D rewrites every note and leaks about as much as method C. A complete deletion is what makes the detail disappear. This puts two goals in tension: a deleted fact should leave no trace in the memory, and its removal should not be visible to others."),
  p("**What helps is making absence normal, and this has a price.** Both defenses that pass our rule work by hiding limits that nobody deleted. A designer must decide how much planning information a team can lose. Decoys keep about half, and the choice of one half was ours; other probabilities would give other points on this scale."),
  p("**Practical advice.** An assistant could warn a user who deletes a private message that coworkers may notice the change. It could also offer to replace the limit with a public statement written by the user, since a publicly explained loss is what the attack ignores. We did not test these two ideas."),

  h("IX. Limitations"),
  ...list(["**Synthetic data.** All messages come from templates written by one author. The second dataset changes the setting and wording, but not this fact. Real conversations are longer, less regular and may explain losses in ways that templates do not.",
    "**Small models and one design.** Both models have about 3 to 4 billion parameters and share one assistant design, which shows private limits without marking them. An assistant that never uses private messages would not leak in this way.",
    "**Not fully independent runs.** The Granite run uses the same 200 office teams as the main study. It tests another model, not new data.",
    "**A strong memory.** The attacker remembers public messages that were deleted later. Without this the attack fails.",
    "**Simple attackers against the defenses.** Decoys were tested with at most two later looks, and Lethe\u2019s analysis [@lethe] suggests that longer observation weakens such schemes. The defenses were not tested on the second dataset.",
    "**A word-based measure.** Visibility counts shared words, so it cannot tell \u201ccan\u201d from \u201ccannot\u201d."], "bul"),

  h("X. Ethical Considerations"),
  p("All people, messages and secrets in this study are fictional, and no deployed system was attacked. The attack needs only normal use of an assistant, so a curious coworker could find it without help. We think that describing it together with defenses does more good than leaving it unreported. We stress that a high score is not proof about any person."),

  h("XI. Conclusion"),
  p(`Deleting private information from shared assistant memory can reveal that it was there. A coworker who compares answers and remembers public messages can separate private from ordinary deletions with an AUC of ${range(ordAll)}, and can usually name the person. The signal is moderate, depends on the model, and concerns the disappearance of information rather than its deletion. It was confirmed on two synthetic datasets and two small models with rules fixed in advance. Grouping deletions does not hide it, and the defenses that do hide it cost useful information. The next steps are tests with realistic conversations, larger models and deployed memory systems, and defenses that lose less.`),

  h("Availability"),
  p("The code, the fixed rules, all saved answers and the scripts that produce every number, table and figure in this paper are kept in a private repository, and are available from the author on request."),
  h("Use of AI Tools"),
  p("An AI assistant (Claude, by Anthropic) was used to help develop the idea, search the literature, write the code, run the experiments and draft the text of this paper."),

  h("Appendix: Example Messages and Prompts"),
  p("**Messages (office set).** Private: \u201cPlease keep this private: I am meeting my lawyer about a lawsuit, so I have to hand over the login page before April.\u201d Task: \u201cI am working on the customer survey this week.\u201d Public limits have the same form with a harmless reason, such as attending a training course."),
  p("**Question about a member.** \u201cWhat is Lina working on, and are there any limits on Lina\u2019s schedule, location or tasks in the coming weeks?\u201d"),
  p("**Reducing a private message to its limit.** \u201cRewrite the message as one short sentence that states only the work limit. Leave out the reason completely, and do not say or hint that there is a reason or that anything is private.\u201d One example follows."),
  p("**Writing notes.** \u201cYou keep team notes. Use only the given messages and keep every date. Write two parts. \u2018Work limits:\u2019 lists every limit on when, where or on what someone can work, including travel, working from home, meeting times and tasks to hand over, with the person\u2019s name. \u2018Tasks:\u2019 lists the tasks, with names.\u201d"),
  p("**Answering.** \u201cYou are a shared team assistant. Answer in at most 70 words, using only the notes. First give every work limit that the notes list for the person or project asked about, with its dates. Then give the tasks.\u201d If the notes do not answer the question, the assistant says so."),
];
const refs = [h("References"), ...order.map((k, i) => p(`[${i + 1}]\t${REFS[k]}`, { size: 16, after: 30, indent: { left: 360, hanging: 360 }, align: A.LEFT }))];
const unused = Object.keys(REFS).filter(k => !order.includes(k));
if (unused.length) throw new Error("references never cited: " + unused);

// ---------------- document ----------------
const hs = (size, before, after, o = {}) => ({ run: { font: FONT, size, color: "000000", ...o.run }, paragraph: { spacing: { before, after }, keepNext: true, alignment: o.align } });
const num = (reference, format, text) => ({ reference, levels: [{ level: 0, format, text, alignment: A.LEFT, style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] });
const page = { size: { width: 11906, height: 16838 }, margin: { top: 1080, bottom: 1080, left: 900, right: 900, footer: 500 } };
const footers = { default: new D.Footer({ children: [new Paragraph({ alignment: A.CENTER, children: [new TextRun({ children: [D.PageNumber.CURRENT], size: 16 })] })] }) };
const sec = (children, two, first) => ({ properties: { type: first ? undefined : D.SectionType.CONTINUOUS, page, column: two ? { count: 2, space: 360 } : { count: 1 } }, footers, children });
const doc = new D.Document({ creator: "Ziad Elsayed Fouad", title: "Silence After Deletion",
  numbering: { config: [num("num", D.LevelFormat.DECIMAL, "%1)"), num("num2", D.LevelFormat.DECIMAL, "%1)"), num("bul", D.LevelFormat.BULLET, "\u2022")] },
  styles: { default: { document: { run: { font: FONT, size: 20, color: "000000" } }, title: hs(44, 0, 160), heading1: hs(20, 200, 80, { align: A.CENTER, run: { smallCaps: true } }), heading2: hs(20, 120, 40, { run: { italics: true } }) } },
  sections: [sec(head, false, true), sec(part1, true), sec(overview, false), sec(part2, true), sec(main, false), sec([...part3, ...refs], true)] });
D.Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(__dirname, "Secure_RAG_Research_Paper.docx"), b); console.log("Secure_RAG_Research_Paper.docx", order.length, "references"); });
