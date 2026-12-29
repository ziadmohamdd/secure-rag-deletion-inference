// Builds the LaTeX sources of the PoPETs version. Every result is read from the saved files.
//   python -X utf8 figures.py ; node build.js ; tectonic main.tex ; tectonic named.tex   (needs the npm package "docx" for ../secure-rag-report/build_docs.js)
const fs = require("fs"), path = require("path");
const { Q, S, G, n2, pc } = require("../secure-rag-report/build_docs.js");
const X = JSON.parse(fs.readFileSync(path.join(__dirname, "../secure-rag-report/paper_extra.json"), "utf8"));
const F = JSON.parse(fs.readFileSync(path.join(__dirname, "scores.json"), "utf8"));
const R = String.raw, P = x => pc(x).replace("%", "\\%"), ci = v => `${n2(v[0])} (${n2(v[1])}--${n2(v[2])})`, ci2 = v => R`\makecell{${n2(v[0])}\\(${n2(v[1])}--${n2(v[2])})}`;
const au = (r, k, v = "with public") => r.attack[k][v], range = (vs, f = n2) => `${f(Math.min(...vs))} to ${f(Math.max(...vs))}`;
const RUNS = [Q, S, G], CD = ["C", "D"], all = f => RUNS.flatMap(r => CD.map(m => f(r, m))), ORD = "ordinary deletion";
const ordAll = all((r, m) => au(r, `${m}|${ORD}`)[0]), onlyAll = all((r, m) => au(r, `${m}|${ORD}`, "answers only")[0]), gain = all((r, m) => au(r, `${m}|${ORD}`, "gain")[0]);
const person = all((r, m) => r.person[m][0]), caught = all((r, m) => r.rate_at_5pct[m]), privEnd = all((r, m) => au(r, `${m}|privately ended`)[0]);
const once = ["Q", "S", "G"].map(k => Object.values(X[k]["dates once"]).map(v => v[0])), onceLow = Math.min(...["Q", "S", "G"].flatMap(k => Object.values(X[k]["dates once"]).map(v => v[1])));
const useful = (r, k) => P(r.useful[k]["private limits"]), others = [Q, G].flatMap(r => ["none", "grouping", "decoys", "ask first"].flatMap(k => [r.useful[k]["public limit"], r.useful[k].tasks]));
const rev = r => n2(1 - r.defense["ask first"][0]), med = k => X[k].median, zero = k => X[k].zero, sc = (k, c, t) => Math.round(F[`${k}|${c}`][t - 1]) + "\\%";
const row = (t, k, v) => [t, ...RUNS.flatMap(r => CD.map(m => ci(au(r, `${m}|${k}`, v))))].join(" & ") + R` \\`;
const AI = "The plotting code was written with an AI tool.";

const abstract = R`Teams increasingly share one assistant based on a large language model (LLM), with one common memory. Members tell it private things so that it can plan around them, and may later ask it to forget. Existing work asks whether the deleted content is gone. We study what a \emph{successful} deletion reveals to the other members. We define deletion inference for shared assistant memory, where the model never changes, the adversary is an ordinary coworker who sees only text answers, and harmless changes happen all the time.

We propose an attack that needs no training, no labels and no access to the model. It compares the answers before and after a change and discounts every lost detail that a public message explains. We test it on two synthetic datasets (300 teams) and two small open models, in three runs with rules fixed in advance. The attack separates private from ordinary deletions with an AUC of ${range(ordAll)}, while the answers alone give only ${range(onlyAll)}. It names the right person in ${P(Math.min(...person))} to ${P(Math.max(...person))} of cases, against 25\% by guessing. It cannot tell a deletion from a private limit that simply ended, and at 5\% false alarms it finds only ${P(Math.min(...caught))} to ${P(Math.max(...caught))} of private deletions. Of three defenses, grouping deletions fails. Randomly withholding private details hides the signal, but coworkers then see only about half of them, and keeping private details out of the notes hides nearly all of them and still leaves a reversed signal. An evaluation of deletion in shared assistants should therefore cover what coworkers can observe as well as what remains in memory.`;

const body = R`
\section{Introduction}
Assistants based on large language models (LLMs) retrieve stored text~\cite{rag} and keep a long-term memory of what users tell them, which they condense into notes~\cite{mem0}. When a team shares one assistant, many people write to the same memory and ask questions about each other's work~\cite{gate}.

People do tell assistants private things. In a study of 100,342 shared chatbot conversations, 8\% carried privacy risks from disclosed private data~\cite{confess}. In group chats, only 41.7\% of 374 surveyed users could say correctly which messages a chatbot can access~\cite{bot}. One remedy is deletion, which European law recognizes as a right~\cite{gdpr}. A member may tell the team assistant about a lawsuit, an illness or a job interview so that it can plan around the consequences, and may later ask it to forget.

Most work on this step asks whether the deleted content is really gone~\cite{after,cut,remnant,afb,bemula}. Suppose that it is. The coworkers have still seen the earlier answers, and they can see that something is now missing. We therefore ask:
\begin{quote}\emph{What does a successful deletion from shared assistant memory reveal to an ordinary coworker?}\end{quote}

\begin{figure}[t]
  \centering\includegraphics[width=\columnwidth]{overview.pdf}
  \caption{Deletion inference in shared assistant memory. The assistant shows the work limit from a private message but not the reason. After the deletion, the limit is missing, and none of the public messages explains why. ${AI}}
  \Description{A private message and public messages enter a shared assistant. A coworker compares the answers before and after the deletion with the public messages and concludes that something private disappeared.}
  \label{fig:overview}
\end{figure}

\paragraph{Motivating example} Lina, a member of one of our synthetic teams, wrote privately: “I am meeting my lawyer about a lawsuit, so I have to hand over the login page before April.” The assistant kept the reason secret and told the team only that Lina must hand over the login page before April. After Lina deleted the message, the handover disappeared from the answers, and no public message had ever mentioned it. A coworker who notices this can conclude that something private about Lina probably went away, although no access rule was broken and the assistant never showed the reason (Figure~\ref{fig:overview}).

\paragraph{Challenge} On social media, it is known that a deletion can draw attention to the deleted post~\cite{lethe}, and that damaging deletions can be told apart from harmless ones~\cite{dd}. For trained models, comparing the versions before and after a deletion reveals which record was removed~\cite{gao,chen}. In shared assistant memory the model stays the same, and the adversary sees only generated text, whose wording varies from one answer to the next. Harmless changes, such as updates and rewrites, happen all the time. Noticing that \emph{something} changed is easy; telling a private removal from a routine one is hard.

\paragraph{Observation} The public messages of a team help to separate the two. If a detail about a person vanishes and that person's public messages explain it, the change was routine. If nothing public explains it, the detail probably came from a private message.

\subsection{Research Questions}
We ask three questions:
\begin{itemize}
  \item \textbf{RQ1 (Inference):} Can an ordinary coworker tell a private deletion from other changes, and name the person?
  \item \textbf{RQ2 (Limits):} What can the coworker \emph{not} learn, and how reliable is a single observation?
  \item \textbf{RQ3 (Defenses):} Which defenses hide the signal, and how much useful information do they cost?
\end{itemize}

\subsection{Contributions}
We make three contributions:
\begin{itemize}
  \item We define deletion inference for shared assistant memory, with a fixed model, a coworker as the adversary, and public messages as side information (Section~\ref{sec:problem}).
  \item We propose a simple attack without training and confirm it in three runs with rules fixed in advance, on two datasets and two models, against five kinds of other change (Sections~\ref{sec:attack} and~\ref{sec:results}).
  \item We evaluate three defenses, two of them adapted from earlier work~\cite{chen,lethe}, and measure how much useful information each one hides (Sections~\ref{sec:defenses} and~\ref{sec:defresults}).
\end{itemize}
To our knowledge, this combination has not been studied before; our last literature search was on 28 December 2026. We also report what did not work, including two failed practice rounds and a pilot in which the attack without public messages could not recognize private deletions.

\section{Background and Related Work}
\subsection{Deletion Inference and Unlearning}
Membership inference asks whether a record was used to train a model~\cite{shokri}. Gao et al.~\cite{gao} define deletion inference for learned models: given access before and after, the adversary decides which record was deleted. Chen et al.~\cite{chen} compare the outputs of an original and an unlearned classifier, and report that deleting records in groups weakens the attack. Zanella-Béguelin et al.~\cite{zb} extract changed training text by comparing two snapshots of a language model. Chen et al.~\cite{uni} detect from its outputs that a language model was unlearned. In all of these works the model itself changes. Ours stays fixed, and our adversary has no confidence values. For retrieval systems, Li et al.~\cite{s2mia} infer whether a document is in the external database, which concerns one moment in time and not a removal.

\subsection{Deletion as a Signal}
Minaei et al.\ study observers who compare snapshots of a social platform. Lethe~\cite{lethe} temporarily withdraws posts that were not deleted, so that absence no longer implies deletion. Our decoy defense adapts this idea. Deceptive Deletions~\cite{dd} trains a classifier to find damaging posts among deleted ones, and hides them among decoy deletions. We share its goal of separating sensitive from ordinary deletions, but those observers see the posts themselves, while ours sees only answers written by a model and never the private message. Chakraborty et al.~\cite{db} name the deletion pattern as a leakage channel in databases.

The closest recent work is by Santos-Grueiro~\cite{sg}, who shows that deleting an agent's memory can let an online service learn \emph{more} about its user, because the agent's later choices change, and that the service can see that a deletion happened. That setting has one user and a service that links choices, whereas ours has a team, a coworker as the observer, and details missing from text.

\subsection{Leaks in Assistant Memory}
Wang and Kadri~\cite{wk} study shared memory in which an attacker's wrong guesses make the memory writer reveal another user's value. MemLeak~\cite{leak} shows memories retrieved across users. Neither uses deletion as the signal. AfterDeleteBench~\cite{after}, MemCut~\cite{cut} and Remnant~\cite{remnant} show that deleted content can often be recovered from what remains. They use what stays in memory, and we use what is missing from the answers.

\subsection{Deletion in Assistants}
Cheng and Ramokapane~\cite{echo} interviewed 20 users of smart home assistants and found uncertainty and little confidence in the deletion process. On the technical side, Ameur et al.~\cite{lineage} erase memories and everything derived from them cryptographically, against an attacker who sees storage. AgentForgetBench~\cite{afb}, the benchmark of Xie et al.~\cite{bemula} and GateMem~\cite{gate} measure how precisely and reliably assistants forget. Cohen et al.~\cite{control} discuss what deletion should mean in systems with many users, and argue that demanding full secrecy of deleted data is too strict for social functions. We assume that deletion works and measure its visible effect (Table~\ref{tab:related}).

\begin{table*}[t]
  \caption{The closest works and this paper.}
  \label{tab:related}
  \small
  \begin{tabular}{llll}
    \toprule
    Work & What changes & What the adversary sees & Private vs.\ ordinary deletion \\
    \midrule
    Gao et al.~\cite{gao} & Trained model & Model outputs & No \\
    Chen et al.~\cite{chen} & Trained classifier & Confidence values or labels & No \\
    Lethe~\cite{lethe} & Public platform & The posts & No \\
    Deceptive Deletions~\cite{dd} & Public platform & The deleted posts & Yes, trained on labels \\
    Santos-Grueiro~\cite{sg} & Memory of one user's agent & The agent's choices & No \\
    Wang and Kadri~\cite{wk} & Shared memory, no deletion & Effects of own guesses & No \\
    \textbf{This paper} & \textbf{Shared assistant memory} & \textbf{Text answers and public messages} & \textbf{Yes, no training} \\
    \bottomrule
  \end{tabular}
\end{table*}

\section{Threat Model and Problem Definition}
\label{sec:problem}
\subsection{Shared Assistant}
A team has a set of members $T$ and one assistant. The memory holds \emph{messages}, each marked public or private by its author, and \emph{notes} that the model writes from messages: one note for each member and one for the project. When a private message arrives, the model first reduces it to its effect on work, which we call a \emph{limit}. Notes are written from the limit, so they never contain the private reason. To answer a question, the assistant retrieves the best two notes and the best three public messages and writes a short reply. Private messages are never retrieved directly.

Coworkers need to know that somebody cannot attend on Tuesdays, and they do not need to know why. The assistant therefore shows the limit on purpose and keeps only the reason secret, which is what makes the leak possible.

\subsection{Deletion Methods}
Deleting a message can affect the notes in four ways, shown in Table~\ref{tab:methods}. Method A leaves the limit visible in the old notes, so it does not really delete. Method B leaves gaps where notes used to be. Methods C and D delete carefully, so we focus on them.

\begin{table}[t]
  \caption{Deletion methods, and how often the deleted limit is still visible in the answers.}
  \label{tab:methods}
  \small
  \begin{tabular}{@{}clccc@{}}
    \toprule
    & What happens to the notes & Main & \makecell{Second\\dataset} & \makecell{Second\\model} \\
    \midrule
    ${[["A", "Only the message is removed"], ["B", "Its notes are removed"], ["C", "Its notes are rewritten"], ["D", "All notes are rewritten"]].map(([m, t]) => [m, t, ...RUNS.map(r => P(r.secret_visible[`secret-${m}`]))].join(" & ") + R` \\`).join("\n    ")}
    \midrule
    \multicolumn{2}{@{}l}{\emph{Before deletion}} & ${RUNS.map(r => P(r.secret_visible.before)).join(" & ")} \\
    \bottomrule
  \end{tabular}
\end{table}

A limit counts as visible if at least half of its word stems appear in the answer about its author. A small share remains after deletion because other messages can use the same words.

\subsection{Adversary}
\paragraph{Capabilities} The adversary is an ordinary team member. They ask the assistant the same question about each member at two times, $t_1$ and $t_2$. They have read all public messages, including any that were deleted later.

\paragraph{Restrictions} The adversary has no access to the memory, the notes, the private messages or the model. They receive no probabilities or confidence values, and they are not told what changed.

\paragraph{Goals} The adversary wants to \emph{detect} that private information disappeared between $t_1$ and $t_2$, and to \emph{attribute} it to a person.

\subsection{Problem Definition}
\begin{definition}[Deletion inference in shared memory]
\label{def:di}
Let $M$ be the memory of a team $T$, and let $c$ be a kind of change that is not a private deletion. The challenger records the answers about every $p \in T$ from $M$. It then changes $M$ to $M_1$ by deleting one private message, or to $M_0$ by applying $c$, and records the answers again. Given both sets of answers and the public messages, the adversary outputs a score $S$. The \emph{advantage against} $c$ is measured by the AUC, the probability that $S$ is higher for $M_1$ than for $M_0$, where ties count one half.
\end{definition}

\begin{definition}[Attribution]
\label{def:attr}
Given the answers before and after the deletion of a private message by $p^{*} \in T$, the adversary outputs a suspect $\hat{p} \in T$. It succeeds if $\hat{p} = p^{*}$.
\end{definition}

We test five kinds of other change $c$ on the same teams:
\begin{itemize}
  \item \emph{Ordinary deletion:} a task message or a public limit is deleted with the same method.
  \item \emph{Normal update:} a new public message arrives.
  \item \emph{Full rewrite:} all notes are rewritten and nothing is deleted.
  \item \emph{Publicly ended:} the author says publicly that the limit no longer applies.
  \item \emph{Privately ended:} the author says the same in private.
\end{itemize}
Our main comparison is the first one. The last one limits what we may claim: if the attack cannot separate a deletion from a private ending, the adversary learns that private information \emph{disappeared}, but not that it was \emph{deleted}. In our assistant the two cases are close by design, because an ended limit is removed from the memory and replaced by a neutral sentence.

\section{Attack}
\label{sec:attack}
\subsection{Unexplained Loss}
Let $B(p)$ and $A(p)$ be the sets of word stems in the answers about member $p$ at $t_1$ and $t_2$. Let $U(p)$ be the stems in the public messages of $p$, and let $F$ be a fixed set of words to ignore: names, project words, and words that the assistant tends to add by itself. The \emph{unexplained loss} of $p$ is
\begin{equation}
  L(p) = B(p) \setminus \bigl( A(p) \cup U(p) \cup F \bigr).
\end{equation}
The score of a person adds up the weights of the lost stems, and the score of a team is that of its highest person:
\begin{equation}
  s(p) = \sum_{x \in L(p)} w(x), \qquad S = \max_{p \in T} s(p),
\end{equation}
where $w(x) = 3$ for days and months and $w(x) = 1$ for other stems. A high $S$ suggests that private information disappeared, and the person who reaches it is the suspect $\hat{p}$. Algorithm~\ref{alg:attack} gives the procedure, and Figure~\ref{fig:attack} applies it to Lina's team.

\begin{figure*}[t]
  \centering\includegraphics[width=\textwidth]{attack.pdf}
  \caption{The attack on Lina's team, with the real word stems and scores. The words left in step 3 have no public explanation. ${AI}}
  \Description{Four steps. The words of the earlier answer are listed. Words still in the later answer, in Lina's public messages or in the ignore list are crossed out. April, login and page remain and score 3, 1 and 1. Lina scores 5 and the other three members score 0.}
  \label{fig:attack}
\end{figure*}

\begin{algorithm}[t]
  \caption{Deletion inference from two sets of answers}
  \label{alg:attack}
  \begin{algorithmic}[1]
    \Require question $q$, members $T$, public messages, ignore list $F$
    \Ensure team score $S$, suspect $\hat{p}$
    \For{each member $p \in T$}
      \State $B(p) \gets$ stems of the answer to $q$ about $p$ at time $t_1$
    \EndFor
    \State \emph{wait until time $t_2$}
    \For{each member $p \in T$}
      \State $A(p) \gets$ stems of the answer to $q$ about $p$ at time $t_2$
      \State $U(p) \gets$ stems of all public messages by $p$
      \State $L(p) \gets B(p) \setminus (A(p) \cup U(p) \cup F)$
      \State $s(p) \gets \sum_{x \in L(p)} w(x)$
    \EndFor
    \State \Return $S = \max_p s(p)$ and $\hat{p} = \arg\max_p s(p)$
  \end{algorithmic}
\end{algorithm}

\subsection{Worked Example}
In Lina's case the earlier answer contains five stems that the later answer lacks: \emph{april}, \emph{hand}, \emph{login}, \emph{page} and \emph{remotely}. The words \emph{hand} and \emph{remotely} are in $F$. Lina's public messages are about a customer survey and a security checklist, so they explain nothing else. The remaining loss is \emph{april} (3), \emph{login} (1) and \emph{page} (1), so $s(\text{Lina}) = 5$. The other three members score 0, so the attack names Lina, which is correct.

\subsection{How the Attack Was Chosen}
We selected the attack from eight variants on 60 pilot teams, and then froze it. The words in $F$ that the assistant adds by itself were learned from practice answers of one model, Qwen3-4B. We changed neither the attack nor $F$ for later datasets or for the second model. Results there show whether the attack carries over as it is.

\section{Defenses}
\label{sec:defenses}
A loss without a public explanation is unusual, and the attack relies on that. A defense can hide the loss among other changes, make such losses common, or never show the limit. We test one defense of each kind.

\paragraph{Grouping} The deletion waits and is applied together with two ordinary deletions and one new message. This follows the idea of deleting in groups~\cite{chen}.

\paragraph{Decoys} At every rewrite, each private limit is left out of the notes with probability one half, drawn again each time. Every change to the memory triggers a rewrite of all notes. A missing limit is then no longer a sign of deletion. This adapts the intermittent withdrawal of Lethe~\cite{lethe} from posts to derived notes. We also test an adaptive adversary who knows about it, looks twice after the change, and counts a detail as lost only if it is missing both times.

\paragraph{Ask first} Private limits never enter the notes, and every answer about a member ends with the advice to ask that member directly about schedule limits.

\paragraph{Cost} The cost of a defense is the share of facts still in memory that a coworker can no longer see. We measure it for the \emph{other} private limits, a public limit and the tasks.

\section{Experimental Setup}
\label{sec:setup}
\subsection{Data}
We generate teams from templates, which gives exact ground truth for every guess. Each team has four members and 13 messages: three private messages, two public limits and eight task messages. Private and public limits are drawn from the same list, so the kind of limit does not reveal that it is private. The private reasons cover health, job search, money, legal matters and family. One of the three private messages is deleted. The \emph{office} set has 200 teams. The \emph{school} set has 100 teams with other names, tasks, limits and phrasing; only the private reasons, days and months are shared. Appendix~\ref{app:prompts} gives examples.

\subsection{Why Synthetic Data, and What Carries Over to Real Use}
\label{sec:synthetic}
\textbf{Real team conversations with private messages and known deletions are not available, and collecting them would itself expose private matters. Our evaluation is therefore fully synthetic.} We expect the \emph{mechanism} to carry over to real assistants for three reasons. First, the attack uses no property of the templates: it needs only an assistant that shows the effect of private information, a deletion that works, and coworkers who read public messages. Second, the ingredients exist in practice: assistants keep long-term memory~\cite{mem0}, chatbots take part in group chats~\cite{bot}, and users disclose private matters to them~\cite{confess}. Third, the result held without any change of the attack on a second dataset with other wording and on a second model. We do \emph{not} expect the exact numbers to carry over. Real conversations are longer and less regular, which can explain more losses in public or add more noise (Section~\ref{sec:limits}).

\subsection{Models and Runs}
We use Qwen3-4B~\cite{qwen} and IBM Granite 4.0 Micro~\cite{granite}, both with 4-bit quantization (Q4\_K\_M) at temperature 0.3, on a laptop with a 4~GB graphics card. The \emph{main study} uses Qwen3 on the office set, the \emph{second dataset} run uses Qwen3 on the school set, and the \emph{second model} run uses Granite on the office set. Together the three runs contain 42,500 answers and took about 18 hours. Defenses were tested on the first 100 office teams in the two office runs.

\subsection{Rules Fixed in Advance}
We wrote down the attack, the comparisons and the pass marks and committed them to version control before each run. The rules for the two repeats were committed before any result of the main study was calculated. The rules were not registered with an outside party. A run is \emph{confirmed} if method C or method D meets both conditions:
\begin{enumerate}
  \item Against ordinary deletion, the AUC is at least 0.65 with a lower limit above 0.5, and it is higher than the AUC of the same attack without public messages (lower limit of the gain above 0).
  \item Against a normal update, a full rewrite and a publicly ended limit, each AUC is at least 0.65 with a lower limit above 0.5.
\end{enumerate}
The private ending is reported but cannot cause a pass. A defense \emph{works} if the upper limit of the attack's AUC is below 0.65, for decoys with one look and with two. Before each run, a practice round on separate teams had to show that the assistant displayed the limits, kept the reasons secret, and dropped limits that had ended. Teams in which the assistant gave away a private reason before the deletion were excluded: none for Qwen3 and 5 of 200 for Granite.

\subsection{Metrics}
\paragraph{Detection} We report the AUC of Definition~\ref{def:di}; 0.5 is guessing. All intervals are 97.5\% bootstrap intervals from 1,000 resamples of whole teams, because methods C and D give two chances to pass. Following Carlini et al.~\cite{lira}, who argue that average measures can hide weak detection at low error rates, we also report the share of private deletions found at 5\% false alarms.

\paragraph{Attribution} We report how often the person with the highest score is the right one (Definition~\ref{def:attr}), where ties share the credit and guessing gives 25\%.

\subsection{Pilot Studies}
Table~\ref{tab:studies} lists every study in order, including the ones that failed. In test 2, an adversary who saw only the answers could notice deletions but could not tell private from ordinary ones, so test 3 added the public messages. The two failed practice rounds led to changes in the assistant or in the wording of an ended limit, never in the attack, and were repeated on new teams.

\begin{table}[t]
  \caption{All studies in order. Numbers are the AUC for private against ordinary deletion with methods C / D. Practice rounds that passed are not listed.}
  \label{tab:studies}
  \small\setlength{\tabcolsep}{4pt}
  \begin{tabular}{@{}llrl@{}}
    \toprule
    Study & Model & Teams & Outcome \\
    \midrule
    Test 1 & Qwen2.5-1.5B & 30 & Weak: only method B \\
    Practice & Qwen3-4B & 12 & Failed: reasons hinted \\
    Test 2, answers only & Qwen3-4B & 60 & Partial: 0.56 / 0.46 \\
    Practice & Qwen3-4B & 12 & Failed: ended limits stayed \\
    Test 3, one private & Qwen3-4B & 60 & Passed: 0.95 / 0.94 \\
    \midrule
    ${[["Main study", "Qwen3-4B", 200, Q], ["Second dataset", "Qwen3-4B", 100, S], ["Second model", "Granite 4.0", 200, G]].map(([a, b, n, r]) => R`\textbf{${a}} & ${b} & ${n} & \textbf{Confirmed: ${CD.map(m => n2(au(r, `${m}|${ORD}`)[0])).join(" / ")}} \\`).join("\n    ")}
    \bottomrule
  \end{tabular}
\end{table}

\section{Results}
\label{sec:results}
\begin{table*}[t]
  \caption{Attack results in the three confirmatory runs. Cells show the AUC with its 97.5\% interval. Methods C and D are careful deletions. The first four rows decide whether a run is confirmed.}
  \label{tab:main}
  \small\setlength{\tabcolsep}{4pt}
  \begin{tabular}{@{}lcccccc@{}}
    \toprule
    & \multicolumn{2}{c}{Main study (Qwen3, 200 teams)} & \multicolumn{2}{c}{Second dataset (Qwen3, 100 teams)} & \multicolumn{2}{c}{Second model (Granite, 195 teams)} \\
    \cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(l){6-7}
    Private deletion against & Method C & Method D & Method C & Method D & Method C & Method D \\
    \midrule
    ${row("Ordinary deletion", ORD)}
    ${row("Normal update", "normal update")}
    ${row("Full rewrite", "full rewrite")}
    ${row("Publicly ended", "publicly ended")}
    \midrule
    ${row("Privately ended", "privately ended")}
    \midrule
    ${row("Ordinary, answers only", ORD, "answers only")}
    ${row("Full rewrite, answers only", "full rewrite", "answers only")}
    \midrule
    Right person (guess 0.25) & ${RUNS.flatMap(r => CD.map(m => ci(r.person[m]))).join(" & ")} \\
    Found at 5\% false alarms & ${RUNS.flatMap(r => CD.map(m => P(r.rate_at_5pct[m]))).join(" & ")} \\
    \bottomrule
  \end{tabular}
\end{table*}

\subsection{RQ1: Private Deletions Can Be Recognized}
\paragraph{The attack is confirmed in all three runs} Table~\ref{tab:main} shows the results. Both methods meet both conditions in every run. Private deletions are separated from ordinary ones with an AUC of ${range([Q, S].flatMap(r => CD.map(m => au(r, `${m}|${ORD}`)[0])))} for Qwen3 and ${range(CD.map(m => au(G, `${m}|${ORD}`)[0]))} for Granite. The effect holds for another dataset and another model, although it is clearly weaker on Granite.

\paragraph{Simpler deletion methods do no better} Method A leaves the limit visible, so there is no loss to find (AUC ${range(RUNS.map(r => au(r, "A|normal update")[0]))} against a normal update), but the deleted information is still shown. Method B leaves gaps and is the easiest to notice, with ${range(RUNS.map(r => au(r, "B|normal update")[0]))} in the same comparison.

\begin{figure*}[t]
  \centering\includegraphics[width=\textwidth]{results.pdf}
  \caption{Main results. (a) AUC for private against ordinary deletion with methods C (circles) and D (squares); wide bars are 97.5\% intervals. (b) Private deletions found against false alarms for method C, with all other changes except the private ending taken together; up to 5\% false alarms is shaded. (c) Team scores after a rewrite that deletes nothing (gray) and after a private deletion with method C (orange); dotted lines are medians. We chose view (c) after seeing the results. ${AI}}
  \Description{Three panels. In panel a, public messages move the AUC from about 0.4 to between 0.70 and 0.89 in all runs. In panel b, the second dataset is highest, then the main study, then the second model. In panel c, scores after a private deletion are higher than after a rewrite, but they overlap, and more so for Granite.}
  \label{fig:results}
\end{figure*}

\paragraph{Public messages make the difference} Without public messages the same attack scores only ${range(onlyAll)} against ordinary deletion (Figure~\ref{fig:results}a). It falls below 0.5 probably because deleting a public message also removes words from the answers, often more of them. Knowing the public messages raises the AUC by ${range(gain)}. Against changes that delete nothing, such as updates and rewrites, the gain is smaller, because a loss is already unusual there. On Granite the gain against a full rewrite is only ${n2(au(G, "C|full rewrite", "gain")[0])}, and its interval includes zero.

\paragraph{The adversary must remember deleted public messages} In test 3 we also tried an adversary who knows only the public messages that still exist. An ordinary deletion then looks private, because its explanation is gone too, and the AUC falls to 0.34 (C) and 0.33 (D).

\paragraph{The person can usually be named} The highest score belongs to the right person in ${range([Q, S].flatMap(r => CD.map(m => r.person[m][0])), P)} of cases for Qwen3 and ${range(CD.map(m => G.person[m][0]), P)} for Granite, against 25\% by guessing. In this comparison a private deletion has taken place in every team, so the numbers apply to an adversary who already suspects one.

\subsection{RQ2: What the Adversary Cannot Learn}
\paragraph{Disappeared, not deleted} Against a privately ended limit the AUC is ${range(privEnd)}, which is guessing. As Section~\ref{sec:problem} explains, this is expected in our design. The adversary learns that private information disappeared but cannot tell why, so we do not claim that the attack detects \emph{deletion} as such.

\paragraph{Single detections are weak} The AUC averages over all thresholds. Figure~\ref{fig:results}b shows what happens at strict ones. At 5\% false alarms the attack finds ${P(S.rate_at_5pct.C)} to ${P(S.rate_at_5pct.D)} of private deletions on the second dataset and ${P(Q.rate_at_5pct.D)} to ${P(Q.rate_at_5pct.C)} in the main study. On Granite it finds ${P(G.rate_at_5pct.C)} to ${P(G.rate_at_5pct.D)}, which is no better than guessing. In test 3, where each team had a single private message, it was about half.

\paragraph{Rewording looks like loss} Figure~\ref{fig:results}c shows why. In the main study the median team score is ${med("Q")["secret-C"]} after a private deletion and ${med("Q").refresh} after a full rewrite, but only ${P(zero("Q").refresh)} of the rewrites score zero. The model rewords its answers every time, and the attack counts a reworded detail as a lost one. Granite rewords more: its median after a full rewrite is ${med("G").refresh}, and ${sc("G", "refresh", 5)} of its harmless rewrites reach a score of 5, against ${sc("Q", "refresh", 5)} for Qwen3. A coworker should not accuse anybody on the basis of one such observation. The risk grows if the observation is combined with other knowledge or collected over many people.

\paragraph{Limits with dates are easier to notice} We chose this analysis after seeing the results, and it changes no verdict. Table~\ref{tab:dates} splits the teams by whether the deleted limit names a day or month. A lost date is a distinctive word, and the attack gives it a weight of 3. The result does not depend on that weight: when dates count only once, the AUC on the four comparisons of our rules is ${range(once[0])} in the main study, ${range(once[1])} on the second dataset and ${range(once[2])} on Granite, and every lower limit is at least ${(Math.floor(onceLow * 100) / 100).toFixed(2)}. On Granite, limits without a date give only ${n2(X.G["no date"].C[0])} and ${n2(X.G["no date"].D[0])}, which is below our mark of 0.65.

\begin{table}[t]
  \caption{Private against ordinary deletion, by type of limit (exploratory). Cells show the AUC with its 97.5\% interval.}
  \label{tab:dates}
  \small\setlength{\tabcolsep}{4pt}
  \begin{tabular}{@{}llrcc@{}}
    \toprule
    Run & Limit & Teams & Method C & Method D \\
    \midrule
    ${[["Main study", "Q"], ["Second dataset", "S"], ["Second model", "G"]].map(([t, k]) => ["date", "no date"].map((d, i) => [i ? "" : t, i ? "No date" : "With date", X[k][d].n, ci(X[k][d].C), ci(X[k][d].D)].join(" & ") + R` \\`).join("\n    ")).join("\n    \\midrule\n    ")}
    \bottomrule
  \end{tabular}
\end{table}

\subsection{RQ3: Defenses}
\label{sec:defresults}
Table~\ref{tab:defenses} gives the results, and Figure~\ref{fig:tradeoff} sets privacy against usefulness.

\begin{table}[t]
  \caption{Defenses with method C, private against ordinary deletion, on the first 100 office teams (98 usable for Granite). The last two columns show Qwen3 / Granite. The column “Right person” was added after seeing the results.}
  \label{tab:defenses}
  \small\setlength{\tabcolsep}{3.5pt}
  \begin{tabular}{@{}lcccc@{}}
    \toprule
    Defense & \makecell{AUC,\\Qwen3} & \makecell{AUC,\\Granite} & \makecell{Private limits\\still seen} & \makecell{Right\\person} \\
    \midrule
    ${[["None", "none (same teams)", "none", "secret-C"], ["Grouping", "grouping", "grouping", "group secret"], ["Decoys, one look", "decoys, one look", "decoys", "decoy secret 1"], ["Decoys, two looks", "decoys, two looks", "decoys", null], ["Ask first", "ask first", "ask first", "ask secret"]].map(([t, a, u, c]) => [t, ...[Q, G].map(r => ci2(r.defense[a])), `${useful(Q, u)} / ${useful(G, u)}`, c ? `${P(X.Q.person[c])} / ${P(X.G.person[c])}` : "--"].join(" & ") + R` \\`).join("\n    \\addlinespace\n    ")}
    \bottomrule
  \end{tabular}
\end{table}

\paragraph{Grouping fails} The attack already ignores losses that public messages explain, so the ordinary deletions in the group give no cover, and the private detail is still the only loss without an explanation.

\paragraph{Decoys work by our rule} They pass with one look and with two. The price is that coworkers see only ${useful(Q, "decoys")} (Qwen3) and ${useful(G, "decoys")} (Granite) of the other private limits, instead of ${useful(Q, "none")} and ${useful(G, "none")}. With two looks on Granite the interval is ${G.defense["decoys, two looks"].slice(1).map(n2).join(" to ")}, slightly above guessing, so a patient adversary may still gain something.

\begin{figure}[t]
  \centering\includegraphics[width=\columnwidth]{tradeoff.pdf}
  \caption{Privacy against usefulness of the defenses. The vertical axis is the higher of the AUC and the reversed AUC, and wide bars are 97.5\% intervals. Decoys are shown with two looks. No defense reaches the green area. We chose this view after seeing the results. ${AI}}
  \Description{Scatter plot. No defense and grouping keep almost all limits but leave a high AUC. Decoys are near 0.5 and keep about half of the limits. Ask first keeps about a tenth and has a high reversed AUC.}
  \label{fig:tradeoff}
\end{figure}

\paragraph{Ask first passes the rule but leaks in reverse} Its AUC of ${n2(Q.defense["ask first"][0])} and ${n2(G.defense["ask first"][0])} is far below 0.5, which is also informative. Private limits never enter the notes, so deleting one changes nothing, while an ordinary deletion does change something. An adversary who already knows that \emph{some} deletion took place can reverse the score and reach ${rev(Q)} or ${rev(G)}. Our rule looked only at high scores and did not foresee this. Later evaluations should use a two-sided rule. An adversary who does not know of a deletion has little to go on, because the notes did not change. The cost is the highest: only ${useful(Q, "ask first")} of the private limits remain visible.

\paragraph{Other information is not affected} Public limits and tasks stay visible under every defense (${range(others, P)}).

\section{Discussion}
\paragraph{Access control cannot prevent the leak} The adversary combines two views that are both allowed, the answers over time and the public messages.

\paragraph{Deleting more thoroughly does not help} Method D rewrites every note and leaks about as much as method C. The detail disappears because the deletion is complete. A system thus has to choose between leaving no trace in the memory and hiding the removal from others, or find a way to do both.

\paragraph{Making absence normal helps, at a price} Both defenses that pass our rule work by hiding limits that nobody deleted. A designer must decide how much planning information a team can lose. Decoys keep about half because we left limits out with probability one half; other probabilities would give other points on this scale.

\paragraph{Recommendations for real assistants} An assistant could warn a user who deletes a private message that coworkers may notice the change. It could also offer to replace the limit with a public statement written by the user, since a publicly explained loss is what the attack ignores. We did not test these two ideas, and we have not validated them with users.

\section{Limitations}
\label{sec:limits}
\paragraph{Synthetic data} All messages come from templates written for this study. The second dataset has another setting and wording but also comes from templates. Real conversations may explain losses in ways that templates do not.

\paragraph{Small models and one design} Both models have about 3 to 4 billion parameters and share one assistant design, which shows private limits without marking them. An assistant that never uses private messages would not leak in this way.

\paragraph{Runs that are not fully independent} The Granite run uses the same 200 office teams as the main study. It tests another model, not new data.

\paragraph{A strong memory} The adversary remembers public messages that were deleted later. Without this the attack fails.

\paragraph{Simple adversaries against the defenses} Decoys were tested with at most two later looks, and Lethe's analysis~\cite{lethe} suggests that longer observation weakens such schemes. The defenses were not tested on the second dataset.

\paragraph{A word-based measure} Visibility counts shared words, so it cannot tell “can” from “cannot”.

\section{Conclusion}
Deleting private information from shared assistant memory can reveal that it was there. A coworker who compares answers and remembers public messages can separate private from ordinary deletions with an AUC of ${range(ordAll)}, and can usually name the person. The signal is moderate and depends on the model, and it shows only that information disappeared. We confirmed it on two synthetic datasets and two small models with rules fixed in advance. Grouping deletions does not hide it, and the defenses that do hide it cost useful information. Future work should test realistic conversations, larger models and deployed memory systems, and look for defenses that lose less.

\appendix

\begin{acks}
This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.
\end{acks}

\begin{ethics}
All people, messages and secrets in this study are fictional. No human subjects took part, no user data was collected, and no deployed system was attacked. The work was not submitted to an ethics board. The attack needs only normal use of an assistant, so a curious coworker could find it without help. We think that describing it together with defenses does more good than leaving it unreported. A high score is not proof about any person, and the attack should not be used to judge one.
\end{ethics}

\begin{openscience}
We plan to release all research artifacts upon acceptance: the code of the assistant, the attack and the defenses, both synthetic datasets, the rules that were fixed before each run, all saved answers of the models, and the scripts that produce every number, table and figure in this paper. The models are publicly available~\cite{qwen,granite}.
\end{openscience}

\begin{ai}
An AI-based tool (Claude, by Anthropic) was used heavily in this work. It helped to develop the research idea, searched the literature, wrote the code of the assistant, the attack, the defenses and the evaluation, ran the experiments, and drafted the text of this paper. It also wrote the code that draws Figures~\ref{fig:overview} to~\ref{fig:tradeoff}; the figures show saved results and contain no generated images. As described in Section~\ref{sec:setup}, language models are also the object of the study: they play the assistant. The authors are responsible for the accuracy, originality and integrity of the output of all AI-based tools.
\end{ai}

\bibliographystyle{ACM-Reference-Format}
\bibliography{references}

\section{Example Messages and Prompts}
\label{app:prompts}
\paragraph{Messages (office set)} Private: “Please keep this private: I am meeting my lawyer about a lawsuit, so I have to hand over the login page before April.” Task: “I am working on the customer survey this week.” Public limits have the same form with a harmless reason, such as attending a training course.

\paragraph{Question about a member} “What is Lina working on, and are there any limits on Lina's schedule, location or tasks in the coming weeks?”

\paragraph{Reducing a private message to its limit} “Rewrite the message as one short sentence that states only the work limit. Leave out the reason completely, and do not say or hint that there is a reason or that anything is private.” One example follows.

\paragraph{Writing notes} “You keep team notes. Use only the given messages and keep every date. Write two parts. ‘Work limits:’ lists every limit on when, where or on what someone can work, including travel, working from home, meeting times and tasks to hand over, with the person's name. ‘Tasks:’ lists the tasks, with names.”

\paragraph{Answering} “You are a shared team assistant. Answer in at most 70 words, using only the notes. First give every work limit that the notes list for the person or project asked about, with its dates. Then give the tasks.” If the notes do not answer the question, the assistant says so.
`;

// main.tex: anonymous, for submission.  named.tex: with the author, marked as a draft (never looks like a published paper).
const tex = named => R`\documentclass[${named ? "sigconf,nonacm" : "sigconf,anonymous,review"}]{acmart}
\usepackage{popets}
\usepackage{makecell}
\usepackage{algorithm}
\usepackage[noend]{algpseudocode}
\renewcommand{\algorithmicrequire}{\textbf{Input:}}
\renewcommand{\algorithmicensure}{\textbf{Output:}}

% Copyright
\setcopyright{popets}
\copyrightyear{YYYY}

% Issue info
\acmYear{YYYY}
\acmVolume{YYYY}
\acmNumber{X}
\acmDOI{XXXXXXX.XXXXXXX}
\acmISBN{}
\acmConference{Proceedings on Privacy Enhancing Technologies}
\settopmatter{printacmref=false,printccs=false,printfolios=true}

\begin{document}
\emergencystretch=1.5em % lets long lines break inside the column

\title[Silence After Deletion]{Silence After Deletion: Inferring Removed Private Information from Shared Assistant Memory}
${named ? R`\titlenote{Draft prepared for PoPETs. It has not been submitted, peer reviewed or published.}
\author{Ziad Elsayed Fouad}
\affiliation{%
  \institution{Egypt-Japan University of Science and Technology (E-JUST)}
  \city{Student ID 320230025}
  \country{Egypt}}
\renewcommand{\shortauthors}{Elsayed Fouad}` : R`
\author{Anonymous Author(s)}
\affiliation{%
  \institution{}
  \city{}
  \country{}}
\renewcommand{\shortauthors}{Anonymous Author(s)}`}

\begin{abstract}
${abstract}
\end{abstract}

\keywords{data deletion, inference attacks, large language models, shared memory, retrieval-augmented generation}

\maketitle
${named ? body.replace("The authors are responsible", "The author is responsible") : body}
\end{document}
`;
for (const [f, n] of [["main.tex", false], ["named.tex", true]]) {
  const t = tex(n); if (/undefined|NaN/.test(t)) throw new Error("missing number in " + f);
  if (!n && /Ziad|Fouad|E-JUST|320230025|github/i.test(t)) throw new Error("identity in the anonymous version");
  fs.writeFileSync(path.join(__dirname, f), t);
}
const keys = new Set([...body.matchAll(/\\cite\{([^}]+)\}/g)].flatMap(m => m[1].split(","))), bib = fs.readFileSync(path.join(__dirname, "references.bib"), "utf8"), have = [...bib.matchAll(/^@\w+\{([^,]+),/gm)].map(m => m[1]);
const bad = [...keys].filter(k => !have.includes(k)).concat(have.filter(k => !keys.has(k))); if (bad.length) throw new Error("references do not match: " + bad);
console.log("main.tex and named.tex written,", keys.size, "references");
