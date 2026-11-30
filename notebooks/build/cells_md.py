MD = {}

MD["title"] = r'''
# Who shaped whom? The influence network of programming languages

*A network analysis of 90 programming languages and 218 documented influence ties, from Fortran (1957) to Zig (2016). Version 3 of the data.*

Programming languages are usually drawn as family trees: neat lines of parents and children. Influence does not stay inside families, though. A language may take its type system from one tradition, its syntax from a second and a library idea from a third. Seen this way, the history of programming languages looks less like a pedigree and more like a social network, and the vocabulary of social network analysis fits it well: centrality and status, positions that can or cannot be compared, weak ties, cohesive subgroups, and the question of whether a prominent position reflects anything more than having arrived early.

This notebook asks seven questions of the data behind the interactive map:

1. **Influence.** Which languages shaped the most others, directly and through their descendants? And which of these comparisons hold whatever index of influence is used?
2. **Borrowing.** Which languages drew on the most sources?
3. **Connectors.** Which languages sit between others, so that influence passes through them?
4. **Weak ties.** Do weak ties connect separate traditions, as Granovetter (1973) argued for social ties?
5. **Families.** Do the curated language families hold together more than chance would produce?
6. **Age.** How much of a language's reach is simply a matter of having been early?
7. **Tie formation.** When a new language borrows, which of the existing languages does it choose?

Every result is tested against alternative ways of drawing the network (section 13), and the conclusions (section 14) say which ones survive. The aim is a set of claims that can be defended, not a set of rankings.
'''

MD["summary"] = r'''
## Summary

**What this is.** Ninety programming languages, 218 documented cases of one borrowing from another, and one question: what does the history of programming languages look like when it is read as a network instead of a family tree? Because the data are a curated record built from cited sources, a second question runs through everything: which findings can be trusted? The analysis is therefore built around checks. Influence is followed in time order, positions are compared before any index is chosen, the network is redrawn five ways, the record is perturbed in both directions (wrong ties and missing ties, also with whole sources failing at once), and every comparison has a chance baseline.

**What it finds.**

- **Fortran (1957), LISP (1958) and ALGOL 60 are the most influential languages.** LISP has the most direct heirs (12, with C); Fortran and ALGOL 60 reach the most languages through chains of descendants (62 and 60). Every other language is matched or beaten by one of the three at every chain length, so the result holds however influence is measured. Their own order depends on how much a distant heir counts.
- **The backbone of the network runs from Fortran to Java.** The main line of descent is Fortran → ALGOL 60 → CPL → BCPL → B → C → C++ → Java, where it fans out to C#, Scala, Kotlin and Dart. More than half of all chains of descent pass through a single tie, Fortran → ALGOL 60, so the notebook shows what changes without it.
- **Python is the great synthesizer.** It has ten recorded sources from six of the nine families and seven heirs in six, the widest spread on both sides. Rust and Julia borrow as widely but have passed on almost nothing so far. Python's borrowings are mostly single features, so the pattern shows in the full record, not among the strong ties, and source counts also reflect how well designers documented them.
- **C++ and C are the connectors that hold under every check.** They sit between other languages in every version of the network. Python and C# join them only when weak or later-version ties are counted.
- **Weak ties cross traditions, but they are not bridges.** Four in five weak ties link different families, against fewer than two in five strong ties. Yet they run between languages that already share a source, the opposite of what Granovetter found for social ties. They are secondary borrowings, not first contacts.
- **The families are real, and porous.** Ties stay inside a family far more often than chance would produce, and still most ties (58%) cross a family line.
- **Languages borrow from the recent past, and the old ones live on through their descendants.** At the moment of borrowing, the most likely source is 6 to 15 years old, and a language over 30 is about eight times less likely to be chosen. The oldest languages owe their reach to chains of heirs, not to being borrowed from again and again.

The sections below give the method, the evidence for each question, and a full list of what is robust and what is not.
'''

MD["howto"] = r'''
> **Reading and running this notebook.** The analysis exists in two forms: a [web page](https://nomoteticus.github.io/programming-language-lineage/network-analysis.html) without the code, for reading, and the notebook [`notebooks/network-analysis.ipynb`](https://github.com/nomoteticus/programming-language-lineage/blob/main/notebooks/network-analysis.ipynb) with the code and its results. Both belong to the [Programming Language Lineage repository](https://github.com/nomoteticus/programming-language-lineage), next to the [interactive map](https://nomoteticus.github.io/programming-language-lineage/) and the data. To rerun the notebook, install the packages in `requirements.txt` (at the root of the repository) and run all cells from the `notebooks/` folder; it takes about a minute. Every random step is seeded, so a rerun reproduces the numbers quoted in the text. Figures are also saved to `notebooks/figures/`.
>
> **What is new compared with the analysis of version 2.** The data were rebuilt (every cited source re-read against a written inclusion rule), and the analysis was redesigned with them: influence is followed in time order; positions are compared directly, so that results do not hang on the choice of one index; ties of different kinds and different evidence are tested separately instead of being pooled; uncertainty covers missing ties as well as wrong ones, and errors shared by all ties from one source; every comparison with the families has a chance baseline; a model of tie formation was added; and the analysis of health, which depended on AI-assigned ratings, was dropped.
'''

MD["toc"] = r'''
## Contents

1. [Setup](#sec-1)
2. [The data and the graph](#sec-2)
3. [Measures](#sec-3)
4. [Uncertainty: what if the record is wrong?](#sec-4)
5. [The shape of the network, and its main path](#sec-5)
6. [RQ1: Which languages were the most influential?](#sec-6)
7. [RQ2: Which languages borrowed the most?](#sec-7)
8. [RQ3: Which languages sit between others?](#sec-8)
9. [RQ4: Do weak ties connect separate traditions?](#sec-9)
10. [RQ5: Do the language families hold together?](#sec-10)
11. [RQ6: Is influence just a matter of being early?](#sec-11)
12. [RQ7: When a new language borrows, whom does it choose?](#sec-12)
13. [Robustness: do the results depend on how the network is drawn?](#sec-13)
14. [Conclusions](#sec-14)
15. [Caveats](#sec-15)

[References](#references)
'''

MD["setup"] = r'''
<a id="sec-1"></a>

## 1. Setup
'''

MD["data"] = r'''
<a id="sec-2"></a>

## 2. The data and the graph

A network is not found in the world. It is a way of representing a phenomenon, and the choices made on the way (what counts as a unit, what counts as a tie) shape every result (Brandes et al. 2013). The phenomenon here is the borrowing of ideas between programming languages. It is represented as follows.

Each **node** is a language, taken as one unit over its whole life. Each **tie** A → B records that B's designers drew on something from A, backed by a cited source (the evidence record is in `data/edges.csv`). Ties point from the source to the borrower. A tie is therefore a documented claim, not an observed event. Each tie carries:

- a **strength**: *strong* for a main or substantial influence, *weak* for a partial one (a single feature, a stated aim, a shared designer, a library);
- a **kind**: design, syntax, type, or one of four other mechanisms (library, implementation, platform, organizational). By rule, every tie of an "other" kind is weak;
- a **verdict** on the evidence: *supported* by the quoted sentence, or *partly supported*. This is kept apart from strength, so a strong tie can be partly supported and a weak one fully supported;
- for 32 ties, a **later version** (for example Python 2.0 or pandas 2008) and its year, when the borrowing happened after the language's first release.

The headline analysis uses **all 218 ties, unweighted**, so that every documented influence counts once. Because other reasonable representations exist, four reduced versions of the network are defined alongside it (design, syntax and type ties only; strong ties only; first-release ties only; supported ties only), and section 13 repeats the analysis on each.
'''

MD["glance"] = r'''
**The network at a glance.** The network is sparse: under 3% of the possible ordered pairs are tied, and the average language has between four and five ties. All languages but two (Forth and SAS, which have no documented tie) form one connected component. The graph has three small loops, all caused by later-version ties: a younger language that fed something back into an older one (for example Swift into Rust 0.12, or Java into Ada 2005). Loops are what time order, introduced next, takes care of.
'''

MD["measures"] = r'''
<a id="sec-3"></a>

## 3. Measures

| Question | Measure | What it counts |
|---|---|---|
| Who influenced the most? | **Direct influence** (outdegree) | Languages that borrowed directly from it. |
| | **Influence domain** | All languages that its influence can reach along chains of ties, however many steps away (Wasserman and Faust 1994, ch. 5). |
| | **Status** (PageRank on reversed ties) | A language has high status when it is borrowed from by languages that are themselves borrowed from; this recursive idea goes back to Katz (1953) and Bonacich (1987), and PageRank (Brin and Page 1998) is its best-known form. It makes one further assumption: a borrower's credit is divided equally among its sources. |
| Who borrowed the most? | **Direct borrowing** (indegree) | Languages it borrowed from directly. |
| | **Ancestry** | All languages that can reach it along chains of ties. |
| Who connects? | **Betweenness** (Freeman 1977) | For every pair of languages, the share of their shortest chains of influence that pass through it. |

Direct influence and influence domain are the two ends of one scale: the first counts only heirs one step away, the second counts every heir alike, however distant. Section 6 compares languages on the whole scale at once.

### Chains must respect time

A measure that follows chains (influence domain, ancestry, betweenness) normally assumes that anything can travel along any path. Here that would be wrong. A tie A → B records a particular feature at a particular date. If B took a feature from A in 2008 (as pandas took ideas from R), that feature cannot have passed on from B to a language that borrowed from B in 1995.

So a chain A → B → C counts **only if the tie B → C is no earlier than the tie A → B**. Chains of this kind are the time-respecting paths of temporal network analysis (Kempe, Kleinberg and Kumar 2002; Holme and Saramäki 2012). A tie is dated by the later version it records (Python 2.0 is 2000) or, if it has none, by the year the borrowing language first appeared. This also removes the loops of section 2: chains never run backward.

The functions below implement this. Reach is found by an earliest-arrival search. Chain lengths and betweenness use a breadth-first search over ties instead of over languages, because the shortest chain to a language is not always the one that can be continued; betweenness then counts the shortest time-respecting chains, one of the variants of temporal betweenness described by Buß et al. (2020), with the accumulation step of Brandes (2001, 2008). Three checks guard the code. On the ties present at first release, where every chain already runs forward in time, the results must equal those of networkx, and they do. On the full network, the two searches must find the same reach, and they do. And `notebooks/build/check_chains.py` compares the functions with a brute-force enumeration of every chain on 400 random small graphs with loops; there are no differences.

The effect on this data is modest overall (the rank correlation with ignoring dates is 0.99 for both reach measures) but it matters for particular languages: PowerShell's ancestry falls from 42 to 28, PL/SQL's from 23 to 10, and Java's influence domain from 26 to 17.
'''

MD["uncertainty"] = r'''
<a id="sec-4"></a>

## 4. Uncertainty: what if the record is wrong?

The 90 languages and 218 ties are not a random sample from a larger population. They are a curated record, so sampling-based confidence intervals and p-values do not apply to the rankings. The real uncertainty is measurement error in **the record itself**, and it runs in two directions (in the terms of Wang et al. 2012, false positive and false negative ties):

- a recorded tie may not be a real design influence (a source can be misread, and 18 ties are only partly supported by their quoted sentence);
- real ties may be missing, because nobody wrote them down or the sources do not mention them. The sources of version 3 were re-read in full, but an influence that no source states is invisible.

The notebook therefore re-runs every measure on **1,000 perturbed copies** of the network, in the manner of Borgatti, Carley and Krackhardt (2006), who studied how centrality measures respond to ties deleted and added at random. In each copy, every tie is dropped with a probability set by its evidence, and extra ties are added between random pairs of languages (the older one as the source). The tables report each language's **rank on the full network**, its **median rank across the copies**, and the **90% interval** of its rank (5th to 95th percentile). A narrow interval means the position does not depend on any one uncertain tie.

| | Drop a supported tie | Drop a partly supported tie | Random ties added | Errors are |
|---|---|---|---|---|
| **Moderate** (the intervals in the tables) | 10% | 50% | 10% of the number of ties (22) | independent across ties |
| **Severe** (a stress test, section 13) | 20% | 60% | 25% of the number of ties (54) | independent across ties |
| **Whole sources** (section 13) | 10% | 50% | 10% of the number of ties (22) | shared by all ties that rest on the same source document |

The third setting is there because errors in this record are unlikely to be independent. The 218 ties rest on 108 source documents, and 15 documents support four or more ties each: all ten of Rust's recorded influences come from one page. If that page is a poor guide, all ten ties are wrong together. In the "whole sources" setting the ties of one document therefore stand or fall together, with the same probabilities as in the moderate setting.

These are assumptions, not estimates; nothing in the data calibrates them. They are chosen to be clearly pessimistic, and the conclusions rest on results that hold under the severe setting as well. Two further points about reading the intervals: languages with the same value share a rank, and the full network is the most generous case, so an interval need not be centered on the observed rank.
'''

MD["timeline"] = r'''
<a id="sec-5"></a>

## 5. The shape of the network, and its main path

Figure 1 places every language at its year of creation, in a band for its family. Node size shows the influence domain.

The dark line is the network's **main path**. Main path analysis was developed by Hummon and Doreian (1989) to find the backbone of a citation network, the chain of papers through which a field's knowledge flowed. Each tie gets a **search path count**: the number of chains from a source (a language with no recorded parent) to a sink (one with no recorded heir) that pass through it (Batagelj 2003). The **global main path** is the source-to-sink chain with the highest total count (Liu and Lu 2012).

A main path is meant to trace the principal line of descent, so it is computed here on the **strong ties present at first release** (103 ties): the ties that record a main or substantial influence. A weak tie records a single borrowed feature, and a chain of single features is not a line of descent. These ties all run forward in time, so the graph has no loops, as the method requires. When several chains tie for the best, all of them are shown, so that no ending is chosen arbitrarily. The table also gives the path that results when weak ties are included.
'''

MD["timeline_read"] = r'''
**Reading Figure 1.** The main path runs **Fortran → ALGOL 60 → CPL → BCPL → B → C → C++ → Java**, and there it fans out to the four languages that took Java as a main source: **C#, Scala, Kotlin and Dart**. This is the spine of the network: the line from ALGOL to C, and the object-oriented languages built on it.

Three cautions.

- **The path depends on which ties count as descent.** With weak ties included it is the same as far as Java, and then continues C# → F# → Elixir or Power Query M. Those last steps are three weak ties, each recording one borrowed feature (objects and properties from C# to F#, the pipe operator from F# to Elixir, a resemblance between F# and Power Query M). The method adds up path counts along a chain, so it always prefers a longer chain, however thin its last links. Keeping to strong ties removes that artifact.
- **Main paths favor long unbranched stretches**, for the same reason. ALGOL 60 → CPL → BCPL → B → C scores well because it is long: each of its four ties carries the same 21 chains. The table of the busiest individual ties is a better guide to where the traffic is.
- **One tie carries most of the traffic.** Fortran → ALGOL 60 lies on 55 of the 95 chains of strong ties (58%). With weak ties included it lies on half of the 835 chains, and the weak tie PL/I → C comes second (26%). Removing Fortran → ALGOL 60 leaves the main path unchanged from ALGOL 60 onward.
'''

MD["rq1"] = r'''
<a id="sec-6"></a>

## 6. RQ1: Which languages were the most influential?

### Direct influence
'''

MD["rq1b"] = r'''
### Influence domain and status

"Share of them reached" divides the influence domain by the number of languages created in or after the same year, so that a language is not credited simply for having had more time.
'''

MD["rq1_read"] = r'''
**Reading.** The three measures answer different questions.

- **Direct influence** is led by **LISP** and **C** (12 direct heirs each), then **ALGOL 60** (9) and a group at 8 (Java, Smalltalk, C#, Haskell). LISP's rank interval is the narrowest (1st to 2nd); C ranges from 1st to 3rd. Beyond the top three, the order is a matter of one or two ties, and the intervals overlap widely.
- **Influence domain** is led by **Fortran** (62 languages) and **ALGOL 60** (60), then **COBOL** (44) and **LISP** (43). Both leaders reach about 70% of the languages that came after them. ALGOL 60's rank is 1st or 2nd in 90% of the perturbed copies; Fortran's runs from 1st to 3rd. COBOL's reach runs mostly through PL/I and then C, a weak tie, which is why it is the least secure of the four.
- **CPL, BCPL and B** have large domains (35 to 37) but very wide intervals (up to 64th), because each is one link in a single chain (ALGOL 60 → CPL → BCPL → B → C) and losing one link cuts the reach of those before it. Structurally they are conduits, not sources.
- **Status** puts **Fortran, ALGOL 60 and LISP** in the first three places. ALGOL 60 and LISP stay in the top three in 90% or more of the copies.

So the measures agree on a small leading group and disagree on its order: LISP and C lead on direct influence, Fortran and ALGOL 60 on reach. The next step asks how much of that disagreement is real.
'''

MD["positions"] = r'''
### Comparing positions without choosing an index

The disagreement between direct influence and influence domain is about one thing: how much a distant heir should count compared with a direct one. Direct influence counts only heirs one step away. The influence domain counts every heir alike, however far. Any index in between (closeness-type indices, or any sum in which a language reached in more steps counts no more than one reached in fewer) is one more answer to the same question, and there is no evidence in the data for preferring one answer.

Instead of choosing, one can ask which comparisons hold for **all** such indices. This follows the positional approach to centrality (Brandes 2016; Schoch and Brandes 2016): compare the positions of two nodes first, and treat an index as one way of settling the pairs that the positions leave open. A language's position is summarized here by its **reach profile**: the number of languages its influence reaches within one step, within two steps, and so on, along time-respecting chains. If language A reaches at least as many languages as B within every number of steps (and more within at least one), then A is **ahead of B at every distance**, and no index of the kind just described can rank B above A, because every such index is a sum of the profile's values with non-negative weights. If the two profiles cross, the order depends on the index, and the data alone do not settle it.

Three remarks on scope. Schoch and Brandes (2016) prove a result of this kind for neighborhoods in undirected graphs; the version used here, for distances along directed, time-respecting chains, follows directly from the definition above. The profile records how many languages are reached and how far away they are, not which ones, so all heirs are treated as equally important. And status (PageRank) is not an index of this kind, since it divides each borrower's credit among its sources; it stays a separate measure.
'''

MD["positions_read"] = r'''
**Reading.** Figure 3 draws the reach profile of every language with at least one heir. A curve that lies on or above another belongs to a language that is ahead on every distance-based index.

- **Most comparisons do not depend on the index.** Among the 63 languages with an heir, 72% of the pairs are ordered the same way at every distance, and 2% have identical profiles. For the remaining 25% the order depends on how distance is weighted; direct influence and influence domain put 21% of the pairs in opposite order.
- **Three languages are undominated: Fortran, ALGOL 60 and LISP.** No other language is ahead of any of them at every distance, and every other language is behind at least one of them at every distance. This statement needs no choice of index.
- **Their own order is open.** LISP leads within one and two steps (12 and 31 languages, against 9 and 30 for ALGOL 60). ALGOL 60 leads at three steps (57, against 42 for Fortran and 39 for LISP). Fortran passes LISP at three steps and ALGOL 60 only at four (61 against 60). Fortran's influence is the most indirect of the three: it has 7 direct heirs and reaches 62 languages in all.
- **C comes next**: only LISP is ahead of it at every distance (the same 12 direct heirs, but 31 against 25 within two steps). ALGOL 68 and COBOL are each behind two of the leading three, and Smalltalk and C++ are behind LISP, ALGOL 60 and C.

**Answer to RQ1.** **Fortran, ALGOL 60 and LISP are the most influential languages of the record, and that holds for every index that counts reached languages and lets distance reduce their weight.** They also take the first three places on status. Which of the three is "the" most influential depends on how much indirect influence is taken to count: LISP if direct heirs matter most, ALGOL 60 in between, Fortran if all descendants count alike. **C** shares first place with LISP on direct influence and is behind LISP alone overall. Fortran's place among the three rests on its tie to ALGOL 60 (section 13): without it, Fortran is dominated, falls to third on reach and seventh on status, and ALGOL 60 leads.
'''

MD["rq2"] = r'''
<a id="sec-7"></a>

## 7. RQ2: Which languages borrowed the most?

Borrowing is where the quality of the record matters most. A language's in-degree counts the ties that someone wrote down, and some languages document their own heritage far more thoroughly than others (the Rust Reference lists its influences on one page). The table therefore shows how many distinct sources lie behind a language's ties, and how many come from its single largest source.
'''

MD["rq2_synth"] = r'''
### Borrowing and passing on

Borrowing widely is one half of what it means to synthesize. The other half is to pass the result on. The table takes the languages with at least seven recorded sources and adds how many families those sources come from, how many heirs the language has, and how many families the heirs belong to.
'''

MD["rq2_read"] = r'''
**Reading.** **Rust, Python and Julia** tie at the top with 10 direct sources each, followed by **S** (9) and, at 8, **Swift** and **Scala**. The three leaders are not alike. All 10 of Rust's ties come from a single page (the Rust Reference); Julia's come from three sources (8 from its own founding essay); Python's come from five, which makes its number the best documented. Across all languages, the rank correlation between in-degree and the number of ties from a single source is 0.94: in-degree also measures how thoroughly a language documents its own influences, and S, C++ and Rust show it most clearly. Python and Rust stay in the top five under all five specifications of section 13; Julia does in four.

**Ancestry** grows with how recent a language is, since a recent language can inherit the whole ancestry of its parents. Swift and Rust (50 ancestors each) lead, followed by Dart, Kotlin and TypeScript. The rankings are less secure than for direct borrowing: TypeScript's ancestry rests on few ties and drops out of the top five under four of five specifications.

**Python is the one that also passes it on.** Of the nine languages with seven or more sources, six have at most one heir: Rust, Julia, S, Swift, Scala and Go took much and have, so far, given little. Three combine many sources with many heirs: **Python** (10 sources, 7 heirs), **C#** (7 and 8) and **C++** (7 and 7), and the same three are the first three on betweenness (section 8). Python has the widest spread. Its sources come from six of the nine families and its heirs belong to six, and it is the only language at the maximum on both counts (C# and Rust match it on sources, LISP and Haskell on heirs).

Two qualifications. What Python takes and gives is mostly single features: 7 of its 10 sources and all 7 of its heirs are weak ties, and several date from later versions (Haskell's list comprehensions in Python 2.0, the two ties through pandas). With strong ties only it has 3 sources and no heir; at first release it has 7 and 3. That is what synthesis looks like in this record, many small borrowings in both directions, and it means the picture rests on the weak ties. Second, the trio is secure but its order is not: in the perturbed networks C#, C++ and Python are each among the top three on the smaller of their two counts in 97% to 99% of the copies.

**Answer to RQ2.** **Rust, Python and Julia are the three biggest borrowers of the record**, in no meaningful order, and the count reflects documentation as well as design. **Python is the network's synthesizer**: no other language draws on as many traditions and also feeds as many. Rust and Julia borrow as widely, but whatever they pass on is still to come. Python's synthesis is made of small borrowings, so it shows in the full record and not among the strong ties.
'''

MD["rq3"] = r'''
<a id="sec-8"></a>

## 8. RQ3: Which languages sit between others?

**Betweenness** counts, for every pair of languages with a chain of influence between them, the share of their shortest chains that pass through a given language. A high score means that influence between other languages often travels through it. With time order respected, a chain through a language counts only if what it passed on was already there. This is a statement about position in the record, not about importance: a language can sit on many chains simply because it has many ties on both sides.
'''

MD["rq3_read"] = r'''
**Reading.** **Python** (181.8) comes first, followed by **C++** (168.5), **C#** (145.0), **C** (129.1) and **Java** (99.3). The positions of the five differ in how secure they are. **C++, C and Java** stay in the top five under every specification of section 13, and C++ and C in at least 90% of the perturbed copies. **C#** stays in four specifications of five. **Python** does in three: its betweenness rests heavily on its weak and later-version ties (library ties through pandas, features added in Python 2.0, and the ties from Python to C#, JavaScript, F# and Scala that were added in later versions). Counting only strong ties, Python falls from first to 39th; counting only ties present at first release, to 10th.

**Answer to RQ3.** **C++ and C are the languages that most reliably sit between others**, with Java close behind. Python's position as a connector is real in the full record but depends on ties that are weak or date from later versions, so it should not be stated without that qualification. The sociological reading is simple: the languages that connect are those with many ancestors and many heirs, which are the large, long-lived languages of the C line and of the object-oriented tradition.
'''

MD["rq4"] = r'''
<a id="sec-9"></a>

## 9. RQ4: Do weak ties connect separate traditions?

Granovetter (1973) argued that weak ties, not strong ones, link otherwise separate social circles, because strong ties tend to form among people who already share contacts. Two checks translate the idea to this data:

- **Crossing family lines.** Does a weak tie more often join two different families than a strong tie does?
- **Structural bridging.** Granovetter's own idea is structural: a bridge is a tie whose two ends have no contacts in common. Does a weak tie more often have *no shared neighbor* (in the undirected graph) than a strong one?

Because every tie of a non-design kind is coded weak, and partly supported ties are more often weak, the comparison is repeated on design, syntax and type ties only, on supported ties only, and on both. "Shuffles as extreme" says how often shuffling the strength labels among ties at random gave a difference as large as the observed one, out of 2,000 shuffles. It is a baseline for the size of the difference, not a test on a sample.
'''

MD["rq4_triangles"] = r'''
### Which shared neighbors do weak ties have?

The second check shows that weak ties are the more embedded ones. To see why, the shared neighbor can be split by its role. For a tie A → C and a third language X tied to both, there are three ways (leaving aside the rare case in which the three ties form a loop):

- **a detour**: A → X → C, so that C also receives A's influence through X, and the tie A → C is a shortcut;
- **a common source**: X → A and X → C, so that A and C both draw on X;
- **a common heir**: A → X and C → X, so that both feed into X.

The table gives the share of strong and of weak ties with at least one shared neighbor of each kind, among design, syntax and type ties, with the same shuffle baseline as above.
'''

MD["rq4_read"] = r'''
**Reading.** The two checks give different answers, and the third explains the second.

- **Weak ties do cross family lines**: 78% of weak ties against 37% of strong ones, in all four versions of the comparison, and none of 2,000 shuffles gets close. Strong influence mostly stays within a tradition; weak influence mostly connects traditions.
- **Weak ties are not bridges in the structural sense.** They are *less* often without a shared neighbor than strong ties (31% against 53% among design, syntax and type ties; 5 of 2,000 shuffles are as extreme). A weak tie typically goes from a language to one that is already close to it in the network.
- **The shared neighbor is a common source.** 37% of weak ties join two languages that both borrowed from some third language, against 16% of strong ties (1 of 2,000 shuffles is as extreme). The other two kinds of shared neighbor do not separate weak ties from strong ones: detours exist for 30% of weak and 22% of strong ties, a gap that about one shuffle in five matches, and common heirs are equally frequent (25% and 26%). So weak ties are not mainly shortcuts past an intermediate language. They run between languages that already have part of their heritage in common: a language takes its main design from one parent (a strong tie) and a single feature from another descendant of the same stock (a weak tie).

**Answer to RQ4.** In this network, **weak ties cross traditions but do not bridge them**: they carry secondary borrowings between languages that already share a source, not the first link between separate parts of the network. The cross-family result is partly a coding pattern (an influence from outside a language's own tradition is, almost by definition, a secondary one), and the structural result is the opposite of what Granovetter's analogy would predict, so the analogy to his theory should be kept loose.
'''

MD["rq5"] = r'''
<a id="sec-10"></a>

## 10. RQ5: Do the language families hold together?

The nine families on the map are curated display groups, mostly by domain of use, not groups found by the network. Do they still hold together more than chance would produce? Two baselines answer it, both from 1,000 random reassignments of the family labels to the languages (keeping the family sizes):

- the **share of ties that cross a family line**, which is high by construction when labels are random;
- **modularity** (Newman and Girvan 2004), which compares the share of ties inside families with the share expected if ties ignored family membership.

For each family, Krackhardt and Stern's (1988) **E-I index** compares ties to other families with ties inside: −1 means all ties stay inside the family, +1 means all go outside. The reference range is what the same family would show under random labels, which for small families is close to +1, so raw E-I values must not be read on their own.

The comparison is deliberately limited to the curated families. Algorithms that look for communities in the network (such as Louvain) would find groups of languages that borrow from each other, but those groups would follow lineages by construction, since lineages are what the ties are made of. A better fit than the families would say little.
'''

MD["rq5_read"] = r'''
**Reading.** **The families are more cohesive than chance would produce, but most of the influence still crosses them.**

- In Figure 7 (right) the colored dot is a family as recorded and the gray marker is where random labels would put it; the dotted line between the two is the gap that chance does not explain.
- 58% of ties cross a family line; with random labels it would be about 87% (and never below 78% in 1,000 shuffles).
- The families' modularity is 0.26; random labels give −0.01 on average and never more than 0.06.
- **Eight of the nine families are more inward-looking than 95% of the random reassignments** (Figure 7, right). The ninth, "Other lineages", is a residual group, not a tradition, and sits inside the range, as it should. The most inward-looking are **Data & BI** (E-I 0.17, SQL and its dialects), **Teaching & visual** (0.20) and **C & systems** (0.27, with 32 ties inside the family, the heaviest cell in the matrix).

**Answer to RQ5.** The curated families are real groupings in the network: they hold together far more than random groups would. They are not closed worlds, however: even the C family, the largest and most self-contained, sends 11 ties to scripting and 6 to arrays and statistics.
'''

MD["rq6"] = r'''
<a id="sec-11"></a>

## 11. RQ6: Is influence just a matter of being early?

An early language has more later languages that could borrow from it, so a large influence domain may simply reflect age. Two descriptive checks: how much of the variation in reach is explained by the year of creation alone (a regression of log(1 + influence domain) on year, then also on the number of direct heirs), and the **share of later languages reached**, which divides reach by the number of languages that could have been reached. These are descriptions of this record, not tests.
'''

MD["rq6_read"] = r'''
**Reading.** Age explains much of the reach: the rank correlation of influence domain with age is 0.69, and **the year of creation alone explains 46% of the variation** in log(1 + influence domain), rising to **80% once the number of direct heirs is added**. This is the sense in which "most influential" lists favor the past.

Looking at the *share* of later languages reached removes much of that advantage (its rank correlation with age falls to 0.29). **Fortran and ALGOL 60 still lead (70% each)**, ahead of **Java** (65%) and **C#** (58%), then COBOL, F#, Haskell and ALGOL 68 (about 50%). Java's and C#'s shares are high partly because few languages came after them (26 and 19), so a handful of heirs make a large share. At the other end, **APL** and **SQL** are old and have several direct heirs but reach a smaller share of the later languages than most languages of their era; their heirs stayed in their own niches.

**Answer to RQ6.** **Part of a language's reach is simply being early, but not all of it.** Fortran and ALGOL 60 lead on reach even after adjusting for time, while the apparent reach of young languages such as Java and C# comes largely from a small denominator. Reach accumulates over the whole history, though. The next section looks at the single act of borrowing, where age works the other way.
'''

MD["rq7"] = r'''
<a id="sec-12"></a>

## 12. RQ7: When a new language borrows, whom does it choose?

The sections so far describe positions in the finished network. This one looks at how the network grew. Every tie is treated as a **choice**: at the date of the tie, the borrowing language picks one source out of all the languages that exist by then. A conditional logit model (McFadden 1974) then asks which characteristics of a candidate make it more likely to be the one chosen. This is the standard way to model a growing network as a series of choices (Overgoor, Benson and Ugander 2019), and it is close to actor-oriented models for relational events (Butts 2008; Stadtfeld and Block 2017), with the borrower and the date of each tie taken as given.

Three characteristics of a candidate source enter the model:

- whether it belongs to the **same family** as the borrower;
- how many **heirs it already has** at that date, as the base-2 logarithm of one plus their number, so that the coefficient reads as the effect of a doubling. This is cumulative advantage (Price 1976): success in being borrowed from breeds more of it;
- its **age** at that date, in four bands (0 to 5, 6 to 15, 16 to 30, over 30 years), to see whether borrowers look to old or to recent languages.

The results are odds ratios: 2 means that a candidate with the characteristic is twice as likely to be chosen as one without it, other things equal. The model is fitted on all 218 ties and again on each of the four reduced networks. Its intervals come from resampling whole borrowing languages 500 times, since the ties of one language are not independent choices. As everywhere in this notebook, the intervals describe sensitivity (here, to which borrowing languages happen to be in the record), not sampling error from a population.
'''

MD["rq7_read"] = r'''
**Reading.**

- **Borrowers look to the recent past.** The median source was 15 years old when it was borrowed from (the middle half, 9 to 23 years), against 20 years for the candidates as a whole. In the model, a language aged 6 to 15 is the most likely source. One older than 30 is about eight times less likely to be chosen (odds ratio 0.13, interval 0.07 to 0.23), and a very young one (0 to 5 years) about half as likely (0.53): a language needs a few years to become known, and after thirty it is rarely a direct source any more.
- **Family matters most.** A candidate of the borrower's own family is about five times as likely to be chosen (5.48, interval 4.28 to 7.35): 42% of ties stay inside a family, though only 13% of the candidates are family members. For strong ties the ratio is 17, in line with RQ4.
- **Heirs attract heirs.** Each doubling of one plus the number of heirs a language already has multiplies its odds of being chosen by 1.78 (interval 1.55 to 2.01). That is cumulative advantage, a little short of proportional (a ratio of 2 would mean that twice the heirs bring twice the odds).
- **The pattern is stable, and modest.** All five effects have the same direction in all five versions of the network, with similar sizes apart from the family effect among strong ties. But the model explains little of who borrows from whom: the chosen source is among its ten most likely candidates for 54% of the ties (24% when picking at random), and McFadden's pseudo-R² is 0.12. Most of the choice lies in the particular ideas a language had to offer, which the model does not see.

**Two limits on the reading.** The effect of existing heirs cannot be separated from quality: a language with good ideas attracts borrowers at every date, with or without any pull from its earlier heirs. And the families were drawn for the map by someone who knew the histories, so part of the family effect is built into the labels.

**Answer to RQ7.** **A new language borrows mostly from languages that are 6 to 15 years old, from its own family, and from those that others have already borrowed from.** Set beside RQ6, this separates two things that "influence" mixes. The oldest languages have the largest reach, yet they are rarely borrowed from once they are old. Their reach is carried forward by chains of descendants, each of which borrowed from the recent past of its own day.
'''

MD["robust"] = r'''
<a id="sec-13"></a>

## 13. Robustness: do the results depend on how the network is drawn?

### Five ways of drawing the network

The headline uses all ties. Each alternative removes something that might distort the picture:

| Specification | Ties | What it removes |
|---|---|---|
| **All ties** (headline) | 218 | nothing |
| **Design, syntax, type** | 206 | library, implementation, platform and organizational ties, which are not design borrowing |
| **Strong only** | 104 | every weak tie |
| **First release only** | 186 | ties added in later versions, which are the ones that make chains run through features added decades later |
| **Supported only** | 200 | ties whose quoted sentence only partly supports them |

Figure 10 shows how the headline top eight on each measure fare under each version. Dark cells are high ranks. Languages with no ties at all in a version share a very low rank, hence large numbers.
'''

MD["fortran"] = r'''
### The Fortran → ALGOL 60 tie

This tie is the busiest in the network (58% of the chains of strong ties, and half of all chains when weak ties are included). In version 3 it is coded strong and supported, resting on Perlis's statement in the HOPL history of ALGOL that "ALGOL 58 was based on a model strongly derived from FORTRAN and its contemporaries". That sentence is about ALGOL 58 and names Fortran together with its contemporaries; Perlis also says that Fortran itself was unacceptable as a universal language. The tie is therefore well supported but not unambiguous, and it is worth knowing what depends on it. Below: Fortran's and ALGOL 60's positions with and without it.
'''

MD["frontier"] = r'''
### The undominated languages

Section 6 found that Fortran, ALGOL 60 and LISP are the only languages that no other is ahead of at every distance. The first table repeats that comparison on each version of the network and without the Fortran → ALGOL 60 tie. The second gives, for each setting of section 4, the share of the 1,000 perturbed networks in which a language is undominated (languages that reach 10% in some setting).
'''

MD["stress"] = r'''
### Which results hold everywhere?

For every measure, the table takes the languages in the headline top five and records:

- in how many of the five specifications they stay in the top five (and which ones drop them);
- in what share of the perturbed copies they are in the top five, under the three settings of section 4.

A result is treated as **robust** when it holds in all five specifications and in at least 90% of the copies under the moderate setting.
'''

MD["robust_read"] = r'''
**Reading.** Three groups of results emerge.

**Robust (all five specifications, 90% or more of the moderate copies):**
- **Fortran, ALGOL 60 and LISP as the undominated languages**: the same three in all five specifications. ALGOL 60 is undominated in 98% of the moderate copies, LISP in 91% and Fortran in 88%, just short of the rule; without its tie to ALGOL 60, Fortran is dominated, and it then falls to third on reach and seventh on status. C is undominated in about a fifth of the copies, which is how close it comes to the leading three;
- **LISP, C and ALGOL 60** in the top five for direct influence;
- **Fortran, ALGOL 60 and LISP** in the top five for influence domain and for status;
- **Python and Rust** in the top five for direct borrowing, and **Rust** in the top five by ancestry;
- **C++ and C** in the top five for betweenness.

**Close, but short of the rule:** Smalltalk (direct influence), Java (betweenness) and Kotlin (ancestry) hold in all five specifications but in fewer than 90% of the copies. Julia (borrowing), COBOL and ALGOL 68 (reach), and Swift and Dart (ancestry) each drop out under one specification; S and Swift (borrowing) under two; Scala under three.

**Fragile:**
- **Python and C#** among the top connectors: both drop out when only strong ties are used, and Python also when later-version ties are left out.
- **TypeScript** by ancestry, in the top five in only one specification.
- Any ranking *within* the groups above. The leading groups are stable; the order inside them is not.

**Which specification matters most.** Counting strong ties only changes the rankings most (rank correlation with the headline between 0.66 and 0.81, lowest for betweenness), while the other three versions stay between 0.89 and 1.00. The weak ties matter, but the leaders on the influence measures are strong-tie languages.

**Which kind of error matters most.** The severe setting (twice as many wrong ties and two and a half times as many missing ones) widens the intervals but does not move the robust results out of the top five in most copies. Letting whole sources fail changes little for the influence measures, whose leaders are documented by many separate sources. It matters for the languages whose ties come from one document. Rust stays in the top five for borrowing in 88% of the copies instead of 98%, and by ancestry likewise (Python and Julia, with five and eight ties from one source, also fall just below 90% for borrowing); C++, whose seven recorded influences come from one paper, stays in the top five for betweenness in 89% instead of 99%. Intervals that assume independent errors are too narrow for exactly these languages.
'''

MD["conclusions"] = r'''
<a id="sec-14"></a>

## 14. Conclusions

1. **Fortran, ALGOL 60 and LISP are the most influential languages of the record, whatever index is used.** They are the only languages that no other is ahead of at every distance, in every specification, and they take the first three places on status. Their own order depends on how much indirect influence counts: LISP has the most direct heirs (with C), ALGOL 60 reaches the most languages within three steps, Fortran has the largest reach. Fortran's place rests on its tie to ALGOL 60 (strong, supported by a historian's statement about ALGOL 58 and "its contemporaries"); without it, ALGOL 60 and LISP stand alone.
2. **The backbone runs from Fortran to Java.** The main line of descent is Fortran → ALGOL 60 → CPL → BCPL → B → C → C++ → Java, which then fans out to C#, Scala, Kotlin and Dart. Fortran → ALGOL 60 alone lies on 58% of the chains of strong ties.
3. **Python is the network's synthesizer.** Rust, Python and Julia are the biggest borrowers (10 sources each, in no meaningful order, and the count partly reflects how thoroughly each language documents its influences). Python alone combines that with passing on: 7 heirs, sources from six families and heirs in six, the widest spread on both sides. Its synthesis consists of single features, so it shows in the full record and not among the strong ties.
4. **C++ and C are the most reliable connectors** (Java is close). Python and C# connect more in the full record than they do when weak ties or later-version ties are set aside.
5. **Weak ties cross traditions but are not bridges.** 78% of weak ties cross a family line, against 37% of strong ones; but weak ties are *more* embedded than strong ties, not less, and what they share is a common source. They are secondary borrowings between languages that already have part of their heritage in common.
6. **The curated families hold together, but most influence crosses them.** Their modularity (0.26) is well above chance (−0.01), and eight of nine are more inward-looking than random labels would be; still, 58% of ties cross a family line.
7. **Part of reach is simply being early.** Year alone explains 46% of the variation in influence domain (80% with the number of direct heirs); relative to the number of later languages, Fortran and ALGOL 60 still lead, while Java's and C#'s high shares come from a small denominator.
8. **Borrowing itself favors the recent past.** A new language is most likely to borrow from a language 6 to 15 years old, about five times as likely from its own family as from outside, and more likely from languages that already have heirs. Old languages keep their reach through their descendants, not through new borrowers.

**What changed from the analysis of version 2.** Fortran → ALGOL 60 is now documented rather than contested, so the caution that kept Fortran from being named as a top influence is relaxed, though it remains the single tie that most results hang on. Python is no longer alone at the top of borrowing, and its place among the connectors depends on weak ties, but it remains the one language that borrows from and passes on to the most traditions. And the earlier conclusion that families "are not communities" is reversed once chance is taken into account.
'''

MD["caveats"] = r'''
<a id="sec-15"></a>

## 15. Caveats

- **Curation.** The 90 languages and 218 ties are a selection, made by a written rule. Languages left out, and intermediaries not drawn as nodes (ALGOL W, SASL, Alef), would change paths and rankings. Drawn intermediaries such as CPL, BCPL and B lengthen chains and add to the reach of early languages.
- **Ties are documented claims, and documentation is uneven.** Each tie rests on a cited source, but languages whose designers wrote detailed histories (Rust, Julia, C++, Python) have more recorded ties than languages that did not. In-degree and anything computed from it should be read with that in mind (section 7).
- **Languages change, nodes do not.** A language is one node over its whole life. Later-version ties and time order go a long way toward handling this, but a language's position is still the position of a language of 20 or 30 years, not of its first release.
- **Strength is a judgment about how substantial a borrowing was**, made with AI assistance, checked against the quoted sources, and with disputed cases decided by a human, plus a fixed rule for non-design ties. It is not frequency of contact, as in Granovetter's theory.
- **Uncertainty settings are assumptions.** The probabilities of wrong and missing ties are stated, not estimated. Missing ties are added at random between older and younger languages; real missing ties are not random (they are more likely among languages with sparse documentation).
- **Reach profiles count, they do not weigh.** Comparing positions by the number of languages reached at each distance treats every heir as equally important. An index that valued some heirs above others could order languages differently.
- **The model of tie formation describes, it does not explain.** It has three characteristics, takes each borrower and each date as given, and cannot tell the pull of existing heirs from the quality of a language's ideas. Its age bands are a choice; a smooth curve in age, fitted as a check, gives the same picture.
- **Families are display categories**, drawn for the map, mostly by domain of use. "Other lineages" is a residual group.
- **No sampling inference.** The data are a record, not a sample; the shuffles describe what chance alone would produce, and the intervals describe uncertainty about which ties exist or which languages are in the record.
- **A small network.** With 90 nodes, one tie can move a rank a long way; only large and repeated differences are interpreted.
- **Influence is not quality or popularity.** A language can be widely used and rarely borrowed from, or the reverse. The health and outlook ratings that the map also shows are AI judgments and are deliberately not part of this analysis.
'''

MD["references"] = r'''
<a id="references"></a>

## References

- Batagelj, V. (2003). Efficient algorithms for citation network analysis. arXiv:cs/0309023.
- Bonacich, P. (1987). Power and centrality: A family of measures. *American Journal of Sociology*, 92(5), 1170–1182.
- Borgatti, S. P., Carley, K. M., & Krackhardt, D. (2006). On the robustness of centrality measures under conditions of imperfect data. *Social Networks*, 28(2), 124–136.
- Brandes, U. (2001). A faster algorithm for betweenness centrality. *The Journal of Mathematical Sociology*, 25(2), 163–177.
- Brandes, U. (2008). On variants of shortest-path betweenness centrality and their generic computation. *Social Networks*, 30(2), 136–145.
- Brandes, U. (2016). Network positions. *Methodological Innovations*, 9, Article 2059799116630650.
- Brandes, U., Robins, G., McCranie, A., & Wasserman, S. (2013). What is network science? *Network Science*, 1(1), 1–15.
- Brin, S., & Page, L. (1998). The anatomy of a large-scale hypertextual Web search engine. *Computer Networks and ISDN Systems*, 30(1–7), 107–117.
- Buß, S., Molter, H., Niedermeier, R., & Rymar, M. (2020). Algorithmic aspects of temporal betweenness. In *Proceedings of the 26th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining (KDD '20)*, 2084–2092.
- Butts, C. T. (2008). A relational event framework for social action. *Sociological Methodology*, 38(1), 155–200.
- Freeman, L. C. (1977). A set of measures of centrality based on betweenness. *Sociometry*, 40(1), 35–41.
- Granovetter, M. S. (1973). The strength of weak ties. *American Journal of Sociology*, 78(6), 1360–1380.
- Holme, P., & Saramäki, J. (2012). Temporal networks. *Physics Reports*, 519(3), 97–125.
- Hummon, N. P., & Doreian, P. (1989). Connectivity in a citation network: The development of DNA theory. *Social Networks*, 11(1), 39–63.
- Katz, L. (1953). A new status index derived from sociometric analysis. *Psychometrika*, 18(1), 39–43.
- Kempe, D., Kleinberg, J., & Kumar, A. (2002). Connectivity and inference problems for temporal networks. *Journal of Computer and System Sciences*, 64(4), 820–842.
- Krackhardt, D., & Stern, R. N. (1988). Informal networks and organizational crises: An experimental simulation. *Social Psychology Quarterly*, 51(2), 123–140.
- Liu, J. S., & Lu, L. Y. Y. (2012). An integrated approach for main path analysis: Development of the Hirsch index as an example. *Journal of the American Society for Information Science and Technology*, 63(3), 528–542.
- McFadden, D. (1974). Conditional logit analysis of qualitative choice behavior. In P. Zarembka (Ed.), *Frontiers in Econometrics* (pp. 105–142). Academic Press.
- Newman, M. E. J., & Girvan, M. (2004). Finding and evaluating community structure in networks. *Physical Review E*, 69(2), 026113.
- Overgoor, J., Benson, A. R., & Ugander, J. (2019). Choosing to grow a graph: Modeling network formation as discrete choice. In *The World Wide Web Conference (WWW '19)*, 1409–1420.
- Perlis, A. J. (1981). The American side of the development of ALGOL. In R. L. Wexelblat (Ed.), *History of Programming Languages* (pp. 75–91). Academic Press.
- Price, D. de S. (1976). A general theory of bibliometric and other cumulative advantage processes. *Journal of the American Society for Information Science*, 27(5), 292–306.
- Schoch, D., & Brandes, U. (2016). Re-conceptualizing centrality in social networks. *European Journal of Applied Mathematics*, 27(6), 971–985.
- Stadtfeld, C., & Block, P. (2017). Interactions, actors, and time: Dynamic network actor models for relational events. *Sociological Science*, 4, 318–352.
- Wang, D. J., Shi, X., McFarland, D. A., & Leskovec, J. (2012). Measurement error in network data: A re-classification. *Social Networks*, 34(4), 396–409.
- Wasserman, S., & Faust, K. (1994). *Social Network Analysis: Methods and Applications*. Cambridge University Press.

*Software versions used for the results above:*
'''
