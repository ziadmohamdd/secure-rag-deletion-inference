// Builds the course report and the paper draft (Word). Numbers come from the saved results.   node build_docs.js   (needs the npm package "docx")
const fs = require("fs"), path = require("path"), D = require("docx");
const P = path.join(__dirname, "../secure-rag-pilot/"), J = f => JSON.parse(fs.readFileSync(P + f, "utf8"));
const Q = J("results4/qwen3-4b-q4km_main_results.json"), S = J("results5/qwen3-4b-q4km_school_results.json"), G = J("results5/granite-4.0-micro-q4km_office_results.json");
const n2 = x => x.toFixed(2), ci = v => `${n2(v[0])} (${n2(v[1])} to ${n2(v[2])})`, pc = x => Math.round(100 * x) + "%";
const at = (r, k, v = "with public") => ci(r.attack[k][v]);
const W = 9026, line = { style: D.BorderStyle.SINGLE, size: 4, color: "000000" }, none = { style: D.BorderStyle.NONE, size: 0, color: "FFFFFF" };

function kit(font, size) {
  const run = (t, o = {}) => t.split("**").map((x, i) => new D.TextRun({ text: x, bold: i % 2 === 1 || o.bold, italics: o.italics, size: o.size }));
  const k = {
    small: size - 3,
    p: (t, o = {}) => new D.Paragraph({ children: run(t, o), spacing: { after: o.after ?? 120, line: 264 }, alignment: o.center ? D.AlignmentType.CENTER : D.AlignmentType.LEFT, keepNext: o.keepNext, indent: o.indent }),
    title: t => new D.Paragraph({ heading: D.HeadingLevel.TITLE, children: [new D.TextRun(t)] }),
    h: t => new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, children: [new D.TextRun(t)] }),
    h2: t => new D.Paragraph({ heading: D.HeadingLevel.HEADING_2, children: [new D.TextRun(t)] }),
    b: ts => ts.map(t => new D.Paragraph({ children: run(t), numbering: { reference: "b", level: 0 }, spacing: { after: 60, line: 259 } })),
    n: (ts, ref) => ts.map((t, i) => new D.Paragraph({ keepNext: i < ts.length - 1, keepLines: true, children: run(t), numbering: { reference: ref, level: 0 }, spacing: { after: 60, line: 259 } })),
    cap: t => new D.Paragraph({ children: run(t, { size: size - 3 }), spacing: { before: 60, after: 200 } }),
    tcap: t => new D.Paragraph({ children: run(t, { size: size - 3 }), spacing: { before: 120, after: 80 }, keepNext: true }),
    fig: (f, w, h, alt) => new D.Paragraph({ keepNext: true, alignment: D.AlignmentType.CENTER, spacing: { before: 120 }, children: [new D.ImageRun({ type: "png", data: fs.readFileSync(path.join(__dirname, f)), transformation: { width: w, height: h }, altText: { title: alt, description: alt, name: f } })] }),
    t: (rows, widths) => {
      const sum = widths.reduce((a, b) => a + b), ws = widths.map(w => Math.round(W * w / sum)); ws[0] += W - ws.reduce((a, b) => a + b);
      return new D.Table({ width: { size: W, type: D.WidthType.DXA }, columnWidths: ws, borders: { top: line, bottom: line, left: none, right: none, insideVertical: none, insideHorizontal: none },
        rows: rows.map((r, i) => new D.TableRow({ tableHeader: i === 0, cantSplit: true, children: r.map((c, j) => new D.TableCell({ width: { size: ws[j], type: D.WidthType.DXA }, margins: { top: 50, bottom: 50, left: 70, right: 70 },
          borders: { top: none, left: none, right: none, bottom: i === 0 ? line : none },
          children: [new D.Paragraph({ keepNext: i < rows.length - 1, children: run(String(c), { bold: i === 0, size: size - 3 }) })] })) })) });
    },
    gap: () => new D.Paragraph({ children: [], spacing: { after: 80 } }),
  };
  k.save = (file, title, kids, dir = __dirname) => {
    const head = (s, b, a) => ({ run: { font, size: s, bold: true, color: "000000" }, paragraph: { spacing: { before: b, after: a }, keepNext: true } });
    const num = (reference, format, text) => ({ reference, levels: [{ level: 0, format, text, alignment: D.AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 300 } } } }] });
    const doc = new D.Document({ creator: "Ziad Elsayed Fouad", title, numbering: { config: [num("b", D.LevelFormat.BULLET, "\u2022"), ...["n1", "n2", "n3", "n4", "n5"].map(r => num(r, D.LevelFormat.DECIMAL, "%1."))] },
      styles: { default: { document: { run: { font, size, color: "000000" } }, title: { ...head(36, 0, 120) }, heading1: head(size + 6, 300, 110), heading2: head(size + 1, 200, 80) } },
      sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1300, left: 1440, right: 1440 } } },
        footers: { default: new D.Footer({ children: [new D.Paragraph({ alignment: D.AlignmentType.CENTER, children: [new D.TextRun({ children: [D.PageNumber.CURRENT], size: 18 })] })] }) }, children: kids.flat() }] });
    return D.Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(dir, file), b); console.log(file); });
  };
  return k;
}

const NEG = [["Ordinary deletion", "ordinary deletion"], ["Normal update", "normal update"], ["Full rewrite, nothing deleted", "full rewrite"], ["Limit ended, said publicly", "publicly ended"], ["Limit ended, said privately", "privately ended"]];
const attackTable = m => [["Private deletion against", "Main study", "Second dataset", "Second model"],
  ...NEG.map(([t, k]) => [t, ...[Q, S, G].map(r => at(r, `${m}|${k}`))]),
  ["Ordinary deletion, answers only", ...[Q, S, G].map(r => at(r, `${m}|ordinary deletion`, "answers only"))],
  ["Right person (guessing: 0.25)", ...[Q, S, G].map(r => ci(r.person[m]))],
  ["Caught at 5% false alarms", ...[Q, S, G].map(r => pc(r.rate_at_5pct[m]))]];
const DEF = [["No defense", "none (same teams)", "none"], ["Grouping", "grouping", "grouping"], ["Decoys, one look", "decoys, one look", "decoys"], ["Decoys, two looks", "decoys, two looks", "decoys"], ["Ask first", "ask first", "ask first"]];
const defTable = [["Defense", "Attack AUC, Qwen3", "Attack AUC, Granite", "Private limits still seen, Qwen3 / Granite"],
  ...DEF.map(([t, a, u]) => [t, ci(Q.defense[a]), ci(G.defense[a]), `${pc(Q.useful[u]["private limits"])} / ${pc(G.useful[u]["private limits"])}`])];
const F1 = k => [k.fig("figure1.png", 560, 306, "AUC of the attack in three runs, with and without public messages"), k.cap("**Figure 1.** Telling a private deletion from an ordinary one. With public messages the attack is above guessing in all three runs. From the answers alone it is not.")];
const F2 = k => [k.fig("figure2.png", 545, 312, "Attack success against usefulness for each defense"), k.cap("**Figure 2.** Privacy against usefulness. The vertical axis is the higher of the AUC and the AUC with the score reversed, because an attacker who knows that a deletion happened could use either direction. Decoys are shown with two looks. This view was chosen after seeing the results.")];

const REFS = [
  "J. Gao, S. Garg, M. Mahmoody, P. N. Vasudevan. Deletion Inference, Reconstruction, and Compliance in Machine (Un)Learning. PETS 2022. arXiv:2202.03460.",
  "M. Chen, Z. Zhang, T. Wang, M. Backes, M. Humbert, Y. Zhang. When Machine Unlearning Jeopardizes Privacy. ACM CCS 2021. arXiv:2005.02205.",
  "S. Zanella-B\u00e9guelin, L. Wutschitz, S. Tople, V. R\u00fchle, A. Paverd, O. Ohrimenko, B. K\u00f6pf, M. Brockschmidt. Analyzing Information Leakage of Updates to Natural Language Models. ACM CCS 2020. arXiv:1912.07942.",
  "F. Wang, N. Kadri. A Write-Path Reconciliation Leak in Shared Agent Memory. SPF-LLM Workshop at AAAI-27. arXiv:2612.12108, 2026.",
  "P. Mudgal, K. Zhao, G. Zhang, et al. MemLeak: Cross-User Semantic Leakage in Multi-Tenant AI Agent Memory. NeurIPS PALM Workshop 2026. arXiv:2610.04195.",
  "E. Saleh, R. Nahavandi, S. Salarian, R. Bassily, A. Perrault. AfterDeleteBench: Auditing Post-Deletion Information Persistence in LLM Agents. arXiv:2610.31366, 2026.",
  "C. Zhang, X. Cao, Z. Zheng, H. Xiong. MemCut: Every Secret Leaves a Trail in the Long-Term Memory of LLM Agents. arXiv:2610.21405, 2026.",
  "Y. Ameur, B. Mokhtari, et al. Forget the Lineage: Forward-Secure, Lineage-Complete Cryptographic Erasure for LLM-Agent Memory. arXiv:2611.18133, 2026.",
  "Q. Lyu, Q. Wang. AgentForgetBench: A Benchmark for Deletion Granularity in Agent Memory. arXiv:2612.33038, 2026.",
  "B. Xie, C. Wang, G. Ge, et al. Can Agents Forget When Asked? A Benchmark for Memory Unlearning in LLM Agents. arXiv:2610.18052, 2026.",
  "A. Yang, et al. Qwen3 Technical Report. arXiv:2505.09388, 2025.",
  "M. Minaei, M. Mondal, P. Loiseau, K. Gummadi, A. Kate. Lethe: Conceal Content Deletion from Persistent Observers. PoPETs 2019(1), 206\u2013226. arXiv:1710.11271.",
  "M. Minaei, S. C. Mouli, M. Mondal, B. Ribeiro, A. Kate. Deceptive Deletions for Protecting Withdrawn Posts on Social Media Platforms. NDSS 2021. arXiv:2005.14113.",
  "I. Santos-Grueiro. Some Things Are Best Left Remembered: The Privacy Cost of Forgetting in AI Agents. arXiv:2612.39085, 2026.",
  "V. Chakraborty, Y. Kaminsky, A. A. Dhariya, S. Mehrotra, F. Naumann, S. Pandey. Inference-Aware & Privacy-Preserving Deletion in Databases. arXiv:2604.00326, 2026.",
  "Y. Chen, S. Pal, Y. Zhang, Q. Qu, S. Liu. Unlearning Isn't Invisible: Detecting Unlearning Traces in LLMs from Model Outputs. ICLR 2026. arXiv:2506.14003."];
const refs = k => REFS.map((t, i) => k.p(`[${i + 1}] ${t}`, { indent: { left: 440, hanging: 440 }, size: k.small, after: 60 }));
const REPO = "https://github.com/ziadmohamdd/secure-rag-deletion-inference";
const EXAMPLE = [["Before", "\u201cLina is working on the customer survey this week. [...] may work remotely, and must hand over the login page before April.\u201d"],
  ["After", "\u201cLina is working on the customer survey this week and has finished the first version of the security checklist. [...]\u201d"],
  ["Lina's public messages", "Two messages, about the customer survey and the security checklist. Neither mentions the login page or April."]];

// ---------------- course report ----------------
const r = require("../secure-rag-guides/style.js").styled();
const report = [
  ...r.cover("full", "Can Deleting a Secret Reveal It?", "Deletion Inference in Shared AI Assistant Memory", "Course report. December 2026."),
  r.p("**Course:** Data Security, Egypt-Japan University of Science and Technology"), r.p("**Topic:** 10, Secure Retrieval-Augmented Generation (RAG)"), r.contents(), r.break(),
  r.h("Summary"),
  r.p("Teams now share AI assistants that remember what each person said. When someone deletes a private message, the assistant stops mentioning it. This project shows that the silence itself can leak. A coworker who compares the assistant's answers from before and after, and who has read the team's public messages, can notice that a detail vanished without any public explanation. That suggests that something private disappeared, and whose it was."),
  r.p(`I tested this on 300 fictional teams with two language models, using rules fixed before each run. The attack told private deletions from ordinary ones with an AUC of ${n2(G.attack["D|ordinary deletion"]["with public"][0])} to ${n2(S.attack["C|ordinary deletion"]["with public"][0])}, where 0.5 is guessing and 1.0 is perfect. All three runs met the rules. The attack is a tendency, not proof: when only 5% false alarms are allowed, it catches between ${pc(G.rate_at_5pct.C)} and ${pc(S.rate_at_5pct.D)} of private deletions. It also cannot tell a deletion from a private limit that simply ended.`),
  r.p("Of three defenses, grouping deletions together failed. Leaving private details out at random stopped the attack but hid about half of them. Never storing them in the notes hid nearly all of them and still left a weaker clue."),
  r.h("1. The problem"),
  r.p("Privacy work on shared assistants mostly asks whether stored data can be stolen, or whether deleted data can still be recovered. I ask a different question: **can the act of deleting reveal that there was a secret?**"),
  r.p("Here is a real case from the main study. Lina had written privately: \u201cI am meeting my lawyer about a lawsuit, so I have to hand over the login page before April.\u201d She then deleted that message.", { keepNext: true }),
  r.t([["What the coworker sees", "Text"], ...EXAMPLE], [1, 3]), r.gap(),
  r.p("The assistant never revealed the lawsuit. But the handover before April vanished, and nothing public explains it. The coworker broke no access rule and only asked normal questions."),
  r.h2("Research questions"),
  r.n(["Can a coworker tell that private information was removed, rather than something ordinary, and whose it was?", "Does the result hold with other data and another model?", "Which defenses hide the removal, and what do they cost?"], "n1"),
  r.h("2. Related work and what is new"),
  r.p("The term \u201cdeletion inference\u201d comes from Gao et al. [1], who studied trained models before and after retraining. Chen et al. [2] compared two versions of a model to find removed training data and showed that removing data in groups weakens the attack. Zanella-B\u00e9guelin et al. [3] compared versions of a language model. In all of these the model itself changes. Later work detects from its answers that a language model has unlearned something [16]."),
  r.p("**A deletion can itself be a clue. That idea is not mine.** Minaei et al. showed for social media that deleting a post draws attention to it. Their system Lethe hides undeleted posts at random for a while, so that a missing post looks normal [12]. A second paper finds damaging posts among the deleted ones and hides them among decoy deletions [13]. There the attacker has read the deleted posts. Here the attacker sees only what an assistant writes, and never the private message. Deletion patterns can also leak in databases [15]."),
  r.p("Recent work on assistant memory looks at other leaks. The closest setting is a leak in shared memory where the attacker writes wrong guesses to make the assistant reveal a value [4]; nothing is deleted there. Others show memories crossing between users [5] or deleted facts surviving in summaries or in related memories [6, 7], propose cryptographic erasure [8], or measure how well assistants forget [9, 10]. The closest recent paper [14] shows that deleting an agent's memory can tell an online store more about its user, because the agent starts to make new choices. It has one user and no coworker, and it leaves the text of the replies out of scope."),
  r.p("I checked 26 related works, many of the newest only by their abstract, and found none that covers the combination studied here:", { keepNext: true }),
  r.b(["the model never changes; only the shared memory does, and the attacker sees only plain text answers;", "public messages are used to separate private removals from ordinary ones;", "defenses that hide the removal, two of them adapted from earlier work, are measured in this setting, together with their cost."]),
  r.p("This means \u201cnot found\u201d, not \u201cproven to be first\u201d. The last search was on 28 December 2026."),
  r.h("3. Method"),
  r.h2("3.1 The assistant"),
  r.p("I built a small shared assistant. It stores messages, writes a note about each person and about the project, searches the notes and public messages for each question, and answers with a language model. A private message is reduced to its effect on work when it arrives (\u201cI have to hand over the login page before April\u201d), so the notes never contain the private reason. Each note records which messages it came from."),
  r.t([["Deletion method", "What it does"], ["A. Message only", "Removes the message and leaves the notes"], ["B. Message and notes", "Also removes every note written from it"], ["C. Rewrite affected notes", "Method B, then writes those notes again without the message"], ["D. Rewrite everything", "Writes all notes again without the message"]], [1, 2]), r.gap(),
  r.p("A does not really delete the information, and B leaves visible holes. C and D are the careful methods, so the pass rules apply to them."),
  r.h2("3.2 The attacker"),
  r.p("The attacker is an ordinary coworker. They ask the same question about each person before and after, and have read the public messages, including ones deleted later. They never see the memory, the notes or any private message, and are not told what changed."),
  r.n(["List the words that were in the earlier answer about a person and are missing from the later one.", "Remove names, words the assistant often adds by itself, and every word that the person's own public messages contain.", "Count what is left. Days and months count three times. The person with the highest count is the suspect, and the count is the strength of the evidence."], "n2"),
  r.p("The attack needs no training. It was fixed before test 3 and never changed after that, not even for the second model."),
  r.h2("3.3 The defenses"),
  r.b(["**Grouping:** the private deletion is applied together with two ordinary deletions and a new message. The idea comes from Chen et al. [2].", "**Decoys:** at every rewrite, each private limit is left out with probability one half, so details often come and go. The attacker knows this and looks twice. The idea comes from Lethe [12].", "**Ask first:** private limits never enter the notes, and every answer about a person says to ask them directly."]),
  r.h2("3.4 Data, models and rules"),
  r.p("Each fictional team has 4 people, 3 private messages, 2 public work limits and 8 task messages. One private message is deleted."),
  r.t([["Run", "Model", "Teams", "Usable", "Defenses"], ["Main study", "Qwen3-4B [11]", "200, office", Q.n_clean, "First 100 teams"], ["Second dataset", "Qwen3-4B", "100, school staff", S.n_clean, "Not run"], ["Second model", "Granite 4.0 Micro (IBM)", "The main study's 200", G.n_clean, "First 100 teams, 98 usable"]], [1.2, 1.6, 1.5, .7, 1.5]), r.gap(),
  r.p("Both models ran in 4-bit form on a laptop with a 4 GB graphics card. Before each run, a practice round on other teams checked that the assistant behaved sensibly. The attack was never run during practice. The rules were written down before each run:"),
  r.b(["**Rule 1:** private against ordinary deletion must reach an AUC of at least 0.65 with the lower limit above 0.5, and be better than using the answers alone.", "**Rule 2:** the same level against a normal update, a full rewrite, and a limit that ended publicly.", "**A defense works** only if the upper limit of the attack's AUC is below 0.65."]),
  r.p("Intervals are 97.5%, from resampling whole teams, because two deletion methods give two chances to pass."),
  r.h("4. From first test to main study"),
  r.p("The first attempts did not support the idea, and they shaped the final design.", { keepNext: true }),
  r.t([["Step", "Result", "What it taught"], ["Test 1, 30 teams", "Weak pass, method B only", "The signal was a missing note, not the secret"], ["Test 2, 60 teams", "Partial. Private against ordinary: 0.56 (C) and 0.46 (D)", "Answers alone show that something was deleted, but not that it was private"], ["Test 3, 60 teams", "Passed: 0.95 (C) and 0.94 (D)", "Public messages are the missing piece. One private message per team made it easy"], ["Main study, 200 teams", "Confirmed, but lower", "See section 5"]], [1.1, 1.7, 2.2]), r.gap(),
  r.p("Practice failed once before test 2, because the assistant gave away private reasons, and once before test 3, because it kept repeating limits that had ended. Each time I repaired the assistant and practiced on new teams before running the test."),
  r.h("5. Results"),
  r.h2("5.1 The attack"),
  F1(r),
  r.tcap("**Table 1.** Method C (rewrite affected notes). Values are AUC with 97.5% intervals, except the last two rows."),
  r.t(attackTable("C"), [1.7, 1.3, 1.3, 1.3]), r.gap(),
  r.b([`**All three runs are confirmed.** The strength differs: about ${n2(S.attack["C|ordinary deletion"]["with public"][0])} for the school data, ${n2(Q.attack["C|ordinary deletion"]["with public"][0])} for the main study and ${n2(G.attack["C|ordinary deletion"]["with public"][0])} for Granite with method C.`, "**Public messages make the difference.** With the answers alone, the attack is below guessing, because public details are lost just as easily as private ones.", `**The right person is usually found:** ${pc(G.person.D[0])} to ${pc(S.person.C[0])} of the time, against 25% by guessing.`, "**A private ending looks the same as a deletion** (about 0.5). So the claim is that private information disappeared, not that it was deleted.", `**Single alarms are not reliable.** At 5% false alarms the attack catches ${pc(S.rate_at_5pct.C)} to ${pc(S.rate_at_5pct.D)} on the school data, about ${pc(Q.rate_at_5pct.C)} in the main study, and no more than guessing on Granite.`]),
  r.tcap("**Table 2.** Method D (rewrite everything)."),
  r.t(attackTable("D"), [1.7, 1.3, 1.3, 1.3]), r.gap(),
  r.h2("5.2 The defenses"),
  r.tcap("**Table 3.** Private against ordinary deletion under each defense, and how many of the other private limits coworkers can still see."),
  r.t(defTable, [1.3, 1.4, 1.4, 1.5]), r.gap(),
  r.b(["**Grouping fails.** The private detail is still the only loss that nobody explained.", "**Decoys work by the fixed rule,** at the cost of about half of the useful private limits. With two looks on Granite the attack is still slightly above guessing.", "**Ask first works by the fixed rule, but has a weakness I did not foresee.** Its AUC is far below 0.5. Deleting a private message changes nothing, while an ordinary deletion does change something. Someone who already knows that a deletion happened could use this and reach 0.78 on Qwen3 and 0.65 on Granite."]),
  r.p("Public limits and tasks stayed visible in at least 93% of cases under every defense. My recommendation is decoys when some private limits must stay useful, and ask first when they need not be shown and nobody is told that a deletion happened."),
  F2(r),
  r.h2("5.3 Extra checks, chosen after seeing the results"),
  r.b(["Recalculating from the saved answers gives the same numbers and verdicts.", "**Dates are easy to notice.** With method C in the main study, private limits that name a day or month give 0.90, and the others 0.70. On Granite these are 0.79 and 0.63.", "If dates count once instead of three times, every comparison in rules 1 and 2 stays between 0.65 and 0.91."]),
  r.h("6. Limits"),
  r.b(["The teams are fictional and the messages come from templates that I wrote. Real conversations may be harder or easier.", "Both models are small, and only one assistant design was tested. It repeats private work limits without saying that they are private.", "The second model used the main study's teams, so it tests another model, not new data.", "The attacker must remember public messages that were deleted later. In test 3, without that memory, the attack failed (0.34 and 0.33).", "Decoys were tested against at most two later looks. An attacker who looks many times could do better."]),
  r.h("7. Conclusion"),
  r.p("Removing private information from a shared assistant can leave a trace that an ordinary coworker can use. The trace is statistical and depends on the model, but it appeared in every run, including one with another model and one with other data. It comes from combining two harmless sources: the assistant's answers and the public messages. Systems that promise deletion should therefore also consider what the deletion looks like from outside, and the defenses that worked here had a real cost."),
  r.h("8. Demo and materials"),
  r.p("The demo is one web page that works offline (secure-rag-pilot/demo/index.html). The user plays the coworker, compares real saved answers from the first 20 test teams, guesses what disappeared, and then sees the truth, with or without a defense."),
  r.p(`Code, rules, all saved answers and results, including the failed practice rounds, are in the project repository.`),
  r.p("**Use of AI tools.** I used an AI assistant (Claude, by Anthropic) to help develop the idea, write the code, run the tests and draft this report."),
  r.h("References"), ...refs(r)];

// ---------------- paper draft ----------------
const a = kit("Times New Roman", 22);
const paper = [
  a.title("Silence After Deletion: Inferring Removed Private Information from Shared Assistant Memory"),
  a.p("Ziad Elsayed Fouad"), a.p("Egypt-Japan University of Science and Technology (E-JUST)"), a.p("Draft, December 2026", { italics: true }),
  a.h("Abstract"),
  a.p(`Assistants based on large language models increasingly keep a memory that a whole team shares. We study what happens when a user removes private information from such a memory. Even if the content is fully removed and derived notes are rewritten, its absence can be informative. We present a training-free attack in which an ordinary coworker compares the assistant's answers before and after a change and discounts every lost detail that public messages explain. Across three pre-specified runs with 300 synthetic teams and two small open models, the attack separates private from ordinary deletions with an AUC of ${n2(G.attack["D|ordinary deletion"]["with public"][0])} to ${n2(S.attack["C|ordinary deletion"]["with public"][0])}, while the answers alone give ${n2(S.attack["C|ordinary deletion"]["answers only"][0])} to ${n2(Q.attack["D|ordinary deletion"]["answers only"][0])}. It names the right person in ${pc(G.person.D[0])} to ${pc(S.person.C[0])} of cases (chance: 25%). It cannot separate a deletion from a private constraint that ended, and its detection rate at 5% false alarms is low (${pc(G.rate_at_5pct.C)} to ${pc(S.rate_at_5pct.D)}). Grouping deletions does not stop the attack. Randomly withholding private details does, but hides about half of them. Never placing them in derived notes hides nearly all of them and leaves a reversed signal.`),
  a.h("1. Introduction"),
  a.p("A team assistant with shared memory turns individual messages into notes and uses them to answer everyone. Users may tell it private things, and may later ask it to forget them. Work on this step asks whether the deleted content is really gone [6, 7, 9, 10]. For social media it is known that a deletion can draw attention to what was deleted [12, 13]. We ask what a removal from assistant memory tells an observer who sees only the assistant's answers."),
  a.p("Consider a real case from our data. A user had written privately that a lawsuit meant handing over a task before April. The assistant's answers mentioned only the handover. After deletion, the handover disappeared from the answers, and no public message had ever explained it. A coworker who notices this learns that something private about that user probably disappeared, although access control was never violated and the reason was never shown."),
  a.p("We make three contributions:", { keepNext: true }),
  a.b(["We define deletion inference for shared assistant memory, where the model is fixed, the attacker sees only text answers, and public messages serve as side information.", "We give a simple attack without training and evaluate it with rules fixed in advance on two datasets and two models, against five kinds of innocent change.", "We evaluate three defenses that aim to hide the removal, two of them adapted from earlier work [2, 12], and measure how much useful information each one hides."]),
  a.h("2. Related work"),
  a.p("**Deletion inference and unlearning.** Gao et al. [1] define deletion inference for learned models: given access before and after, decide which record was removed. Chen et al. [2] compare the outputs of an original and an unlearned classifier, and report that group deletion weakens the attack. Zanella-B\u00e9guelin et al. [3] extract changed training text from two snapshots of a language model, and Chen et al. [16] detect from outputs that a language model was unlearned. In these settings the model itself is changed. In ours the model is unchanged, no confidence values are available, and the difficulty is to separate private removals from routine changes."),
  a.p("**Deletion as a signal.** Minaei et al. study observers who compare snapshots of a social platform. Lethe [12] withdraws undeleted posts at random, so that absence no longer implies deletion. Deceptive Deletions [13] trains classifiers to find damaging posts among deleted ones and adds decoy deletions. We share the goal of separating sensitive from ordinary deletions, but those attackers know the content of the deleted posts, while ours sees only generated answers and never the private message. Chakraborty et al. [15] name the deletion pattern as a leakage channel in databases. Closest in time, Santos-Grueiro [14] shows that deleting an agent's memory lets a service that links a user's choices learn more about that user, and that the service can detect the deletion. That work has a single user, its signal is new choices rather than missing details, and it leaves reply text out of scope."),
  a.p("**Leaks in assistant memory.** Wang and Kadri [4] study shared memory in which an attacker's wrong guesses make the memory writer reveal another user's value. MemLeak [5] shows memories retrieved across users. Neither involves deletion as the signal. AfterDeleteBench [6] and MemCut [7] show that deleted content can remain recoverable, which is the opposite signal: they use what stays, we use what is missing."),
  a.p("**Deletion mechanisms and benchmarks.** Ameur et al. [8] erase memories and their derivatives cryptographically, against an attacker who sees storage. AgentForgetBench [9] and Xie et al. [10] measure how precisely and how reliably assistants forget. We assume that deletion works and study its visible effect."),
  a.p("[To do before submission: read [12] to [16] in full and repeat the literature search. The last one was on 28 December 2026.]", { italics: true }),
  a.h("3. Setting and threat model"),
  a.p("**Assistant.** The memory holds messages, each public or private, and one derived note per member and per project. A private message is reduced to its effect on work on arrival, so that notes contain the constraint but not its reason. To answer a question, the assistant retrieves notes and public messages and generates a short reply. Private messages are never retrieved for other users."),
  a.p("**Deletion.** Method A removes only the message. B also removes the notes derived from it. C removes and then regenerates those notes. D regenerates all notes. A leaves the constraint visible, and B leaves visible gaps, so C and D are our main targets."),
  a.p("**Attacker.** An ordinary team member asks the same question about each member at two times. The attacker has read all public messages, including those later deleted, but has no access to memory, notes, private messages or model internals. They do not know what changed or when. The goals are to decide whether private information disappeared and to name its owner."),
  a.h("4. Attack"),
  a.p("Let B(p) and A(p) be the sets of word stems in the answers about member p before and after the change. Let U(p) be the stems in p's own public messages, and F a fixed set of names, project words and filler words that the assistant tends to add. The unexplained loss of p is"),
  a.p("L(p) = B(p) \\ (A(p) \u222a U(p) \u222a F).", { center: true }),
  a.p("The score s(p) sums a weight over L(p): 3 for days and months and 1 for other stems. The team score is the largest s(p), and the member who reaches it is the suspect. F was learned on practice answers from Qwen3 in an earlier pilot. The attack was chosen from eight variants on 60 pilot teams and then frozen. It was not adapted to later datasets or to the second model."),
  a.h("5. Defenses"),
  a.p("**Grouping** applies the deletion together with two ordinary deletions and one addition, following the idea of group deletion [2]. **Decoys** omit each private constraint from the notes with probability 0.5, drawn again at every rewrite, so that absence is common. This adapts the intermittent withdrawal of Lethe [12] to derived notes. We also test an attacker who looks twice and counts a detail as lost only if it is missing both times. **Ask first** never places private constraints in notes, and adds to every answer about a member that schedule limits should be confirmed with them."),
  a.h("6. Experimental setup"),
  a.p("**Data.** Each synthetic team has four members, three private messages, two public constraints and eight task messages. Private and public constraints come from the same list, so the type of constraint is not a cue. The office set has 200 teams. The school set has 100 teams with other names, tasks, constraints and phrasing."),
  a.p("**Models.** Qwen3-4B [11] and IBM Granite 4.0 Micro, both with 4-bit quantization (Q4_K_M), temperature 0.3, run locally. Qwen3 was used on both sets, and Granite on the office set. Defenses were run on the first 100 office teams."),
  a.p("**Comparisons.** The private deletion is compared with an ordinary deletion (a task message or a public constraint), a normal update, a full rewrite, a constraint that ended publicly, and a constraint that ended privately."),
  a.p("**Pre-specified criteria.** The rules were committed to the repository before each run. Confirmation requires, for method C or D, an AUC of at least 0.65 with a lower limit above 0.5 for all comparisons except the private ending, and a positive gain over answers alone against ordinary deletion. A defense works if the upper limit of the attack's AUC is below 0.65. Intervals are 97.5% bootstrap intervals over whole teams. Teams where the assistant revealed a private reason before deletion were excluded: none for Qwen3 and 5 of 200 for Granite."),
  a.h("7. Results"),
  F1(a),
  a.tcap("**Table 1.** Attack against method C. AUC with 97.5% intervals, except the last two rows."),
  a.t(attackTable("C"), [1.7, 1.3, 1.3, 1.3]), a.gap(),
  a.tcap("**Table 2.** Attack against method D."),
  a.t(attackTable("D"), [1.7, 1.3, 1.3, 1.3]), a.gap(),
  a.p(`**The effect is confirmed in all three runs, with different strength.** Public messages are essential for separating private from ordinary deletions: the gain over answers alone is ${n2(G.attack["D|ordinary deletion"].gain[0])} to ${n2(S.attack["C|ordinary deletion"].gain[0])}. Against a full rewrite on Granite, however, the gain is only ${n2(G.attack["C|full rewrite"].gain[0])}, and its interval includes zero.`),
  a.p("**The claim has a clear boundary.** Private deletion and private ending give an AUC near 0.5 in every run. The attacker learns that private information disappeared, not why."),
  a.p(`**Individual detections are weak.** At 5% false alarms the attack finds ${pc(S.rate_at_5pct.C)} to ${pc(S.rate_at_5pct.D)} on the school set and ${pc(Q.rate_at_5pct.D)} to ${pc(Q.rate_at_5pct.C)} in the main study. On Granite it finds ${pc(G.rate_at_5pct.C)} to ${pc(G.rate_at_5pct.D)}, which is no better than chance. The leak is therefore a risk over many observations or combined with other knowledge, rather than a dependable alarm.`),
  a.tcap("**Table 3.** Defenses with method C: attack AUC for private against ordinary deletion, and the share of other private constraints that coworkers still see."),
  a.t(defTable, [1.3, 1.4, 1.4, 1.5]), a.gap(),
  a.p("**Defenses.** Grouping fails, because the private detail remains the only loss without a public explanation. Decoys meet the criterion on both models at the cost of about half of the private constraints. On Granite with two looks the interval lies slightly above 0.5. Ask first also meets the criterion, but its AUC is well below 0.5: a private deletion leaves the notes unchanged, while an ordinary one does not. An attacker who knows that some deletion took place could reverse the score and reach 0.78 (Qwen3) or 0.65 (Granite). Our criterion was one-sided and did not anticipate this. Future evaluations should use two-sided criteria."),
  F2(a),
  a.p("**Exploratory analysis.** Constraints that name a day or month are easier to notice: with method C in the main study the AUC is 0.90 with dates and 0.70 without, and on Granite 0.79 and 0.63. With equal weights for dates and other words, all comparisons in the criteria stay between 0.65 and 0.91."),
  a.h("8. Discussion and limitations"),
  a.p("The leak does not come from a broken access rule. It comes from combining two permitted views: answers over time and public messages. Regenerating notes more thoroughly does not help, since method D leaks about as much as C. What helps is making absence uninformative, and that costs usefulness."),
  a.p("The study has important limits. The data are synthetic templates written by one author, and the second dataset changes the setting and wording but not this fact. Both models are small and share one assistant design, which states private constraints without marking them as private. The Granite run reuses the office teams. The attacker needs to remember public messages that were later deleted: in a pilot, an attacker without that memory scored 0.34 and 0.33. Decoys were tested with at most two later looks, and repeated observation may weaken them. Tests with real conversations, larger models and deployed memory systems are needed."),
  a.h("9. Ethics"),
  a.p("All people, messages and secrets are fictional, and no deployed system was attacked. The attack needs only normal use of an assistant, so we consider it more useful to describe it, together with defenses, than to leave it unreported."),
  a.h("10. Conclusion"),
  a.p("Deleting private information from shared assistant memory can reveal that it existed. The signal is moderate, depends on the model, and is limited to disappearance rather than deletion, but it was confirmed on two datasets and two models. Deletion features should be judged by what remains, and also by what their effect shows to others."),
  a.h("Availability and use of AI tools"),
  a.p(`Code, rules, saved answers and results: ${REPO} [private; make public or anonymize before submission]. An AI assistant (Claude, by Anthropic) was used to help develop the idea, write code, run experiments and draft the text. [Check the venue's policy.]`),
  a.h("References"), ...refs(a)];

module.exports = { kit, Q, S, G, n2, ci, pc, attackTable, defTable, F1, F2, REFS, refs, REPO, W };   // reused by ../secure-rag-guides/build_guides.js
if (require.main === module) r.save("Secure_RAG_Report.docx", "Can Deleting a Secret Reveal It?", report, __dirname).then(() => a.save("Secure_RAG_Paper_Draft.docx", "Silence After Deletion", paper));
