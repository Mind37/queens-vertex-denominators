---
title: "Counterexamples to the Fibonacci conjecture for vertex denominators of nonattacking queens"
author: '`Bill Parker\\[2pt]\small Mind37`{=latex}'
date: "December 11, 2026; revised December 12, 2026"
documentclass: article
classoption: [11pt]
geometry: margin=1in
numbersections: true
colorlinks: true
linkcolor: blue
urlcolor: blue
header-includes: |
  \usepackage{amsmath,amssymb,amsthm}
  \usepackage{booktabs}
  \usepackage{needspace}
  \usepackage{tikz}
  \newtheorem{theorem}{Theorem}
  \newtheorem{proposition}[theorem]{Proposition}
  \newtheorem{lemma}[theorem]{Lemma}
  \newtheorem{corollary}[theorem]{Corollary}
  \theoremstyle{definition}
  \newtheorem{definition}[theorem]{Definition}
  \theoremstyle{remark}
  \newtheorem{remark}[theorem]{Remark}
abstract: |
  The number of ways to place $q$ nonattacking queens on an $n \times n$ board is a quasipolynomial in $n$, and
  Chaiken, Hanusa and Zaslavsky showed that its denominator is governed by the vertices of an inside-out polytope.
  They constructed vertices with denominator $F_q$, the Fibonacci number, and conjectured that no vertex has a larger
  denominator (Conjecture 6.1 of their Part IV), and that the denominator of the inside-out polytope is
  $\operatorname{lcm}(1, 2, \dots, F_q)$ (Conjecture 6.5). We give vertex configurations of $9$, $10$ and $11$
  queens with denominators $37 > F_9 = 34$, $56 > F_{10} = 55$ and $109 > F_{11} = 89$. Each is the unique solution of
  an integer linear system whose determinant is, up to sign, exactly the denominator; for nine queens the system
  reduces by hand to a $2 \times 2$ determinant equal to $-37$. The $9$- and $11$-queen cases are also checked in
  Lean. So Conjecture 6.1 fails for $q = 9, 10, 11$ and Conjecture 6.5 for $q = 9$ and $11$. All three
  configurations, like the Fibonacci spiral, are determined by their attack relations up to translation and
  scaling. In the other direction we prove that every vertex denominator is the least common multiple of
  denominators of points cut out from connected flats of dimension $3$ or $4$, and an exhaustive computation over
  those flats, in exact integer arithmetic, shows that the largest vertex denominator is exactly $F_q$ for every
  $q \le 8$. Nine is therefore the smallest number of queens for which the Fibonacci bound fails. Kotěšovec's conjecture that the period of the
  counting quasipolynomial is $\operatorname{lcm}(1, \dots, F_q)$ is not settled by these examples, since a period
  can be smaller than the denominator.
---

# Introduction

The eight queens puzzle asks for a way to place eight queens on a chessboard so that no two attack each other, that
is, no two share a row, a column or a diagonal. Max Bezzel posed it in 1848; Franz Nauck published all 92 solutions
in 1850 and asked the same question for $n$ queens on an $n \times n$ board [2]. The number of solutions of that
problem is known exactly only for small $n$ (OEIS A000170 [11]), and its rate of growth was determined only in 2021
[14].

A second line of work fixes the number of queens and lets the board grow. Let $a_q(n)$ be the number of ways to
place $q$ mutually nonattacking queens on an $n \times n$ board. Lucas found $a_2(n)$ in 1891 and Landau $a_3(n)$
in 1896. Formulas for four, five and six queens were found by computer, by Kotěšovec and Karavaev, between 1992 and
2010 [8], and the cases $q = 7$ and $q = 8$ were settled recently [12, 13]. Each formula is a *quasipolynomial*: a
polynomial in $n$ whose coefficients depend on $n$ modulo a *period*. The periods grow quickly, and Kotěšovec
noticed a pattern in them. For $q = 1, \dots, 7$ they are $1, 1, 2, 6, 60, 840, 360360$, which is
$\operatorname{lcm}(1, 2, \dots, F_q)$, where $F_q$ is the Fibonacci number ($F_1 = F_2 = 1$,
$F_{q+1} = F_q + F_{q-1}$). He conjectured that this holds for every $q$ [8]. For $q = 8$ the period is indeed
$232{,}792{,}560 = \operatorname{lcm}(1, \dots, 21)$ [13].

Chaiken, Hanusa and Zaslavsky (CHZ) explained where such periods come from in a series of papers [3--7], using the
inside-out polytopes of Beck and Zaslavsky [1]. The number of ordered placements, $q!\,a_q(n)$, counts the lattice
points in the open dilate of the cube $[0,1]^{2q}$ by $n+1$ that avoid the hyperplanes on which two queens attack
each other. So $a_q(n)$ is a quasipolynomial, and its period divides the *denominator* $D_q$ of the inside-out
polytope: the least common multiple of the denominators of its vertices. A vertex is a *vertex configuration*:
queens forced into a single position by attacks among themselves and by the edges of the board. Although the count
concerns placements in which no two queens attack, its arithmetic is controlled by these configurations in which
many queens attack one another: the vertices lie on the forbidden attack hyperplanes. The denominator of a vertex is
the least dilation factor $N$ of the unit square for which the configuration has integer coordinates, that is, lies
on the integer points of $[0, N]^2$. So the question becomes how large $N$ must be for such forced configurations.

In Part IV [6] CHZ answered half of it. They constructed, for every $q$, a vertex configuration called the
*discrete Fibonacci spiral*, built by adding queens one at a time on two lines through earlier ones, whose
denominator is $F_q$. This explains the Fibonacci numbers in Kotěšovec's periods. They also showed that the
denominators of every piece with three or more moves grow at least exponentially in $q$ [6, Theorem 5.6], and gave
exact formulas for pieces with one move and for pieces with two moves, one of them horizontal. For the queen they
made three conjectures:

> **Conjecture 6.1 of [6].** The largest denominator that appears in any vertex configuration for $q$ queens is
> $F_q$.

> **Conjecture 6.2 of [6].** For every integer $\delta$ between $1$ and $F_q$ there is a vertex configuration of
> $q$ queens with denominator $\delta$.

> **Conjecture 6.5 of [6].** The denominator of the inside-out polytope for $q$ queens is exactly
> $\operatorname{lcm}(1, 2, \dots, F_q)$.

Conjecture 6.5 is the denominator analogue of Kotěšovec's period conjecture (Conjecture 6.4 of [6]). The two need
not agree: in Ehrhart theory the period of a quasipolynomial can be a proper divisor of the denominator [9],
although CHZ observed that for the pieces they computed the period equals the denominator [6, Section 2.2]. In Part V
[7] they wrote that a proof of Kotěšovec's denominators "seems to call for a new theoretical leap forward".

Our computations of the exact generating functions for seven and eight queens [12, 13] confirmed Kotěšovec's
denominators for those two values of $q$. The eight-queens computation also found the vertices of every polytope in
its inclusion--exclusion, and their largest denominator was $21 = F_8$, as Conjecture 6.1 predicts. The present work
began as an attempt to prove the upper bound of Conjecture 6.1 for every $q$, as a step toward Kotěšovec's
conjecture.

**Results.** The bound fails.

\begin{theorem}\label{thm:main}
For $q = 9$, $10$ and $11$ the inside-out polytope of $q$ queens has a vertex with denominator $37$, $56$ and
$109$ respectively. These exceed $F_9 = 34$, $F_{10} = 55$ and $F_{11} = 89$.
\end{theorem}

\begin{corollary}\label{cor:conj}
Conjecture 6.1 of [6] is false for $q = 9, 10, 11$. Conjecture 6.5 is false for $q = 9$ and $q = 11$. Moreover
$37 \mid D_q$ for every $q \ge 9$ and $109 \mid D_q$ for every $q \ge 11$.
\end{corollary}

\begin{proof}
The first statement is Theorem \ref{thm:main}. The primes $37$ and $109$ do not divide
$\operatorname{lcm}(1, \dots, 34)$ and $\operatorname{lcm}(1, \dots, 89)$, but they divide $D_9$ and $D_{11}$.
By [6, Proposition 2.2], $D_q \mid D_{q'}$ whenever $q < q'$.
\end{proof}

The ten-queen example does not contradict Conjecture 6.5 on its own: $56 = 7 \cdot 8$ already divides
$\operatorname{lcm}(1, \dots, 55)$. Table \ref{tab:summary} summarises.

\begin{table}[ht]
\centering
\begin{tabular}{rrrcc}
\toprule
$q$ & $F_q$ & vertex denominator & contradicts 6.1 & contradicts 6.5 \\
\midrule
$9$ & $34$ & $37$ & yes & yes \\
$10$ & $55$ & $56$ & yes & no \\
$11$ & $89$ & $109$ & yes & yes \\
\bottomrule
\end{tabular}
\caption{The three counterexamples.}
\label{tab:summary}
\end{table}

\begin{theorem}\label{thm:small}
For every $q \le 8$ the largest denominator of a vertex of the inside-out polytope of $q$ queens is $F_q$.
\end{theorem}

Theorem \ref{thm:small} rests on a reduction (Lemma \ref{lem:twovalue}): every vertex denominator is the least
common multiple of denominators of points, each cut out from a connected flat of dimension $3$ or $4$ by at most four
coordinates fixed at $0$ or $1$, or integral. An
exhaustive computation over these flats, using the classification of flats from our earlier work on eight queens
[12, 13], then gives the maximum. Together the two theorems show that nine is the smallest number of queens for which
the Fibonacci bound fails.

Theorem \ref{thm:main} does not decide Kotěšovec's conjecture. The period of $a_q(n)$ divides $D_q$ but may be a
proper divisor, so the prime $37$ might cancel from the period of $a_9(n)$. We return to this in Section
\ref{sec:open}.

**Organisation.** Section 2 recalls the setting. Section 3 gives the three configurations and proves Theorem
\ref{thm:main}. Section 4 proves the reduction and Theorem \ref{thm:small}. Section 5 describes how the
configurations were found, and Section 6 lists open questions.

# The setting

Place queen $P_i$ at $z_i = (x_i, y_i) \in [0,1]^2$, $i = 0, \dots, q-1$, and write $z = (x_0, \dots, x_{q-1},
y_0, \dots, y_{q-1}) \in [0,1]^{2q}$. Two queens attack each other along a column, a row, a diagonal or an
antidiagonal, so the *attack arrangement* $\mathcal{A}_q$ consists of the hyperplanes
$$
x_i = x_j, \qquad y_i = y_j, \qquad x_i - y_i = x_j - y_j, \qquad x_i + y_i = x_j + y_j \qquad (i < j).
$$
We call these equations *column*, *row*, *diagonal* and *antidiagonal* relations between $P_i$ and $P_j$. The
facets of the cube lie in the hyperplanes $x_i = 0$, $x_i = 1$, $y_i = 0$, $y_i = 1$, the *fixations*.

A *vertex* of the inside-out polytope $([0,1]^{2q}, \mathcal{A}_q)$ is a point of $[0,1]^{2q}$ that is the only
point of some intersection of hyperplanes of $\mathcal{A}_q$ and fixation hyperplanes [6, Section 2.1]. Its
*denominator* is the least $N \ge 1$ such that $Nz$ is integral. Equivalently [6, Lemma 2.1], it is the least $N$
for which the same relations, with fixations $x_i, y_i \in \{0, N\}$, have an integral solution: the *integral
form* of the configuration on $[0, N]^2$. A *flat* of $\mathcal{A}_q$ is an intersection of its hyperplanes; every
flat contains the translations $z_i \mapsto z_i + (s, t)$ of all queens together.

# Three configurations {#sec:configs}

Table \ref{tab:nine} and Figure \ref{fig:nine} give the $9$-queen configuration in integral form on $[0, 37]^2$.
It satisfies the $15$ relations
\begin{align*}
&\text{column: } P_0P_3,\ P_4P_5,\ P_6P_7; \qquad
\text{row: } P_0P_6,\ P_1P_4,\ P_2P_8,\ P_3P_5;\\
&\text{diagonal: } P_0P_8,\ P_1P_5,\ P_2P_7,\ P_4P_6; \qquad
\text{antidiagonal: } P_0P_5,\ P_1P_7,\ P_2P_3,\ P_6P_8,
\end{align*}
and the $3$ fixations $x_1 = 0$, $x_2 = N$, $y_3 = N$.

\begin{table}[ht]
\centering
\begin{tabular}{l|rrrrrrrrr}
queen & $P_0$ & $P_1$ & $P_2$ & $P_3$ & $P_4$ & $P_5$ & $P_6$ & $P_7$ & $P_8$ \\
\hline
$x$ & 24 & 0 & 37 & 24 & 14 & 14 & 18 & 18 & 21 \\
$y$ & 27 & 23 & 24 & 37 & 23 & 37 & 27 & 5 & 24 \\
\end{tabular}
\caption{The 9-queen vertex configuration, integral form on $[0,37]^2$.}
\label{tab:nine}
\end{table}

\begin{figure}[ht]
\centering
\input{figure_nine.tex}
\caption{The 9-queen configuration of Table \ref{tab:nine} on $[0,37]^2$. Column relations are blue, row
relations orange, diagonal relations green and antidiagonal relations violet.}
\label{fig:nine}
\end{figure}

\begin{proposition}\label{prop:nine}
The $15$ relations and the fixations $x_1 = 0$, $x_2 = 1$, $y_3 = 1$ have exactly one solution in
$\mathbb{R}^{18}$, namely Table \ref{tab:nine} divided by $37$. It lies in $[0,1]^{18}$, its queens are on $9$
distinct squares, and its denominator is $37$.
\end{proposition}

\begin{proof}
Each relation can be read off Table \ref{tab:nine}: for example $P_0$ and $P_8$ lie on a diagonal because
$24 - 27 = 21 - 24$, and $P_2$ and $P_3$ on an antidiagonal because $37 + 24 = 24 + 37$. For uniqueness, solve the
system by hand. Put $a = x_0 = x_3$ and $b = x_4 = x_5$ (columns $P_0P_3$, $P_4P_5$), with $x_1 = 0$, $x_2 = 1$ and
$y_3 = 1$. Then, relation by relation,
\begin{align*}
y_5 &= 1 && \text{row } P_3P_5,\\
y_0 = y_6 &= 1 + b - a && \text{antidiagonal } P_0P_5,\ \text{row } P_0P_6,\\
y_1 = y_4 &= 1 - b && \text{diagonal } P_1P_5,\ \text{row } P_1P_4,\\
y_2 = y_8 &= a && \text{antidiagonal } P_2P_3,\ \text{row } P_2P_8,\\
x_6 = x_7 &= 3b - a && \text{diagonal } P_4P_6,\ \text{column } P_6P_7,\\
y_7 &= 1 - 4b + a && \text{antidiagonal } P_1P_7,\\
x_8 &= 3a - 1 - b && \text{diagonal } P_0P_8.
\end{align*}
The two remaining relations, diagonal $P_2P_7$ and antidiagonal $P_6P_8$, become
$$
-a + 7b = 2, \qquad 6a - 5b = 2, \qquad\text{with}\qquad
\det\begin{pmatrix} -1 & 7 \\ 6 & -5 \end{pmatrix} = 5 - 42 = -37 .
$$
So $a = 24/37$, $b = 14/37$, and every coordinate is determined: the solution is unique, with denominator
dividing $37$, and since $37$ is prime and $a = 24/37$ it is exactly $37$. Substituting gives Table
\ref{tab:nine}; the remaining claims are visible there. (The full $18 \times 18$ system has determinant $\pm 37$.)
\end{proof}

The $10$- and $11$-queen configurations are given in Table \ref{tab:ten-eleven}. Their relations and fixations are
\begin{align*}
q = 10:\quad &\text{column } P_0P_1,\ P_2P_3,\ P_5P_6,\ P_7P_8; \quad \text{row } P_1P_7,\ P_2P_5,\ P_3P_9,\ P_4P_6;\\
&\text{diagonal } P_0P_4,\ P_1P_9,\ P_2P_6,\ P_3P_8,\ P_5P_7; \quad
 \text{antidiagonal } P_0P_3,\ P_1P_6,\ P_2P_8,\ P_7P_9;\\
&\text{fixations } x_2 = 0,\ x_4 = N,\ y_0 = 0;\\[4pt]
q = 11:\quad &\text{column } P_0P_1,\ P_2P_3,\ P_4P_5,\ P_6P_7,\ P_8P_9; \quad \text{row } P_1P_8,\ P_2P_6,\ P_3P_9,\ P_4P_{10};\\
&\text{diagonal } P_0P_5,\ P_1P_{10},\ P_2P_7,\ P_4P_9,\ P_6P_8;\\
&\text{antidiagonal } P_0P_4,\ P_1P_7,\ P_2P_9,\ P_3P_5,\ P_8P_{10};\\
&\text{fixations } x_0 = 0,\ y_5 = N,\ y_7 = 0.
\end{align*}

\begin{table}[ht]
\centering
\small
\begin{tabular}{l|rrrrrrrrrrr}
queen & $P_0$ & $P_1$ & $P_2$ & $P_3$ & $P_4$ & $P_5$ & $P_6$ & $P_7$ & $P_8$ & $P_9$ & $P_{10}$ \\
\hline
$x$ ($q = 10$, $N = 56$) & 19 & 19 & 0 & 0 & 56 & 8 & 8 & 5 & 5 & 12 & \\
$y$ ($q = 10$, $N = 56$) & 0 & 26 & 29 & 19 & 37 & 29 & 37 & 26 & 24 & 19 & \\
\hline
$x$ ($q = 11$, $N = 109$) & 0 & 0 & 70 & 70 & 27 & 27 & 36 & 36 & 38 & 38 & 19 \\
$y$ ($q = 11$, $N = 109$) & 82 & 36 & 34 & 66 & 55 & 109 & 34 & 0 & 36 & 66 & 55 \\
\end{tabular}
\caption{The 10-queen configuration on $[0,56]^2$ and the 11-queen configuration on $[0,109]^2$.}
\label{tab:ten-eleven}
\end{table}

\begin{proposition}\label{prop:ten-eleven}
For $q = 10$ ($17$ relations, $3$ fixations) and $q = 11$ ($19$ relations, $3$ fixations) the systems above have
exactly one solution, Table \ref{tab:ten-eleven} divided by $56$, respectively $109$. Each lies in the unit cube,
has its queens on distinct squares, and has denominator $56$, respectively $109$.
\end{proposition}

\begin{proof}
As for Proposition \ref{prop:nine}. The determinants are $\pm 56$ and $\pm 109$. For $q = 10$ the coordinate
$y_2 = 29/56$ shows that the denominator is $56$; for $q = 11$, $x_2 = 70/109$ does.
\end{proof}

\begin{proof}[Proof of Theorem \ref{thm:main}]
In each case the solution lies in the cube and is the only point of an intersection of hyperplanes of
$\mathcal{A}_q$ and fixation hyperplanes, so it is a vertex; Propositions \ref{prop:nine} and
\ref{prop:ten-eleven} give its denominator.
\end{proof}

**Verification.** The relations, the fixations, the determinants and the denominators were checked by two separate
exact-arithmetic programs, one using only substitution and a rank computation, the other solving every system from
scratch (Section \ref{sec:code}). For $q = 9$ and $q = 11$ we also proved, in Lean 4 with Mathlib [10], that the
system has exactly the stated solution (by linear arithmetic over $\mathbb{R}$), that it lies in the unit cube, and
that its denominator is $37$, respectively $109$.

**All three are rigid.** The listed relations are all the attack relations each configuration satisfies, and in
each case they cut out a flat of dimension $3$: the relations alone determine the configuration up to translation
and scaling, and the three fixations normalise both. (An earlier version of this paper presented the $10$- and
$11$-queen configurations with two fixations in place of one column relation, on a flat of dimension $4$; the
points and determinants are the same.) So the counterexamples lie in the same dimensional class as the discrete
Fibonacci spiral, the smaller of the two cases allowed by Lemma \ref{lem:twovalue} below.

# Eight or fewer queens

\begin{lemma}[two values]\label{lem:twovalue}
Let $z$ be a vertex of $([0,1]^{2q}, \mathcal{A}_q)$. Then the denominator of $z$ is the least common multiple of
denominators of vertices $w$ for $q_1, \dots, q_r$ queens, $q_1 + \dots + q_r \le q$, each of which is the only
point of $G \cap \{w_T = b\}$ for a flat $G$ whose relations link all its queens, which forces no two queens onto
one square, and which has dimension $3$ or $4$, with $|T| = \dim G$ and $b \in \{0,1\}^T$; or which is integral.
\end{lemma}

\begin{proof}
Let $L$ be the intersection of all hyperplanes of $\mathcal{A}_q$ containing $z$, and $T$ the set of coordinates of
$z$ equal to $0$ or $1$. Since $z$ is a vertex, $\{z\} = L \cap \{w_T = z_T\}$.

\emph{Components.} The relations defining $L$ form a graph on the queens; $L$ is the product of the flats of its
connected components, and $z$ splits accordingly into points $z^{(c)}$, each the only point of its component's flat
with its own fixations. The denominator of $z$ is the least common multiple of theirs. A component that forces two
queens onto one square is a flat for one queen fewer, with the same point. So we may assume $L$ connected without
forced coincidences.

\emph{Two values.} Group the coordinates in $T$ by axis and value. Two $x$-coordinates fixed to the same value put two
queens in one column, which is a hyperplane of $\mathcal{A}_q$; likewise for $y$. Since $L$ already lies in every
hyperplane of $\mathcal{A}_q$ through $z$, these column and row relations hold on $L$, and $z$ is the only point of
$L \cap \{w_t = z_t : t \in T'\}$ where $T'$ keeps one coordinate of each group. There are at most four groups
($x$ or $y$, value $0$ or $1$), so $\dim L \le |T'| \le 4$. Every flat contains the two translations, so
$\dim L \ge 2$, and $\dim L = 2$ means that all queens of the component are on one square, which we excluded unless
the component has one queen, in which case $z^{(c)}$ is integral. Finally $\dim L = |T'|$ after dropping redundant
fixations.
\end{proof}

\begin{lemma}\label{lem:product}
$F_a F_b \le F_{a+b}$ for all $a, b \ge 1$ (with $F_0 = 0$).
\end{lemma}

\begin{proof}
$F_{a+b} = F_a F_{b+1} + F_{a-1} F_b \ge F_a F_b$, since $F_{b+1} \ge F_b$ and $F_{a-1} \ge 0$.
\end{proof}

\begin{proof}[Proof of Theorem \ref{thm:small}]
The spiral of [6, Section 6] is a vertex with denominator $F_q$, so it remains to bound every vertex. Suppose that
for each $k \le 8$ every point $G \cap \{w_T = b\}$ as in Lemma \ref{lem:twovalue}, with $G$ a flat for $k$ queens,
has denominator at most $F_k$. (This point need not lie in the cube, so the statement checked is slightly stronger
than needed.) Let $z$ be a vertex for $q \le 8$ queens. By Lemma \ref{lem:twovalue} its denominator is the least
common multiple of denominators $d_1, \dots, d_r$ of such points for $q_1, \dots, q_r$ queens, with
$q_1 + \dots + q_r \le q$ (an integral component contributes $d_i = 1 \le F_{q_i}$). Then, by Lemma
\ref{lem:product},
$$
\operatorname{den}(z) = \operatorname{lcm}(d_1, \dots, d_r) \le \prod_i d_i \le \prod_i F_{q_i}
\le F_{q_1 + \dots + q_r} \le F_q .
$$
It remains to check the supposition.

The flats of $\mathcal{A}_k$ come in classes under the group generated by permuting the queens, exchanging the
axes and reflecting one axis. Each element acts as $w \mapsto Aw + c$ with $A$ a signed permutation matrix and
$c$ integral (a reflection is $x \mapsto 1 - x$), and maps fixations at $0$ or $1$ to fixations at $0$ or $1$,
because flats are invariant under translation. So it suffices to treat one flat per class. The classes, with their
partitions of the queens by column, row, diagonal and antidiagonal, were computed in our work on seven and eight
queens [12, 13] (program \texttt{canon\_flats.cpp}). For each class that links all queens, forces no coincidence and has
dimension $3$ or $4$, we computed an integer basis $N$ of the flat (by exact rational elimination), and for every
set $T$ of $d = \dim G$ coordinates and every $b \in \{0,1\}^T$ the point $z = N\,\operatorname{adj}(N_T)\,b /
\det N_T$ and its denominator. All of this is integer arithmetic: the $d \times d$ determinants and adjugates are
computed by the permutation expansion, the program checks $N_T \operatorname{adj}(N_T) = \det(N_T)\,I$, and it
verifies before each flat that $d \cdot d! \cdot (\max |N|)^d < 2^{62}$, so that no 64-bit integer overflows. Table
\ref{tab:computation} gives the results.
\end{proof}

**Completeness of the enumeration.** The argument above needs every class of connected flats of dimension at most
$4$. The flats of $\mathcal{A}_k$ form a geometric lattice, in which every flat of rank $r \ge 1$ covers a flat of
rank $r - 1$, and the upper covers of a flat $x$ are the flats $x \cap h$ for the hyperplanes $h \not\supseteq x$.
The program \texttt{canon\_flats.cpp} of [13] therefore reaches every class rank by rank from the whole space,
taking upper covers of one representative per class. It stores a flat by its four partitions of the queens, computes
its closure (all hyperplanes containing it) exactly, and identifies equivalent flats by a canonical form, the least
encoding of the four partitions over all relabellings of the queens and the symmetries of the square; the same
search gives the size of each class [13, Sections 5 and 6]. A missing class would therefore require an error in this
implementation, which was checked in three ways: against a brute-force enumeration of the labelled lattice for
$k \le 4$ (independently, our own enumeration of all labelled connected flats without coincidences gives $4$, $64$
and $2{,}200$ for $k = 2, 3, 4$, which equals the sum of the class sizes); against a separate Python
implementation for $k \le 6$; and through the counts themselves. Every flat of a geometric lattice has a nonzero
Möbius value, so every class contributes to the inclusion--exclusion of [13], and a missing class would change the
counts unless its contribution happened to cancel against another error; the counts agree with the OEIS for
$q \le 8$ and with direct counts for eight queens up to $n = 21$. The class lists for $k \le 7$ and the dimension
$\le 4$ part of the list for $k = 8$ are in the repository of Section \ref{sec:code}, and \texttt{canon\_flats.cpp}
regenerates them. Disconnected flats and flats forcing two queens onto one square are discarded because Lemma
\ref{lem:twovalue} reduces them to fewer queens.

\begin{table}[ht]
\centering
\begin{tabular}{rrrrc}
\toprule
$k$ & connected classes, no coincidence & of dimension 3 or 4 & largest denominator & $F_k$ \\
\midrule
$5$ & $363$ & $172$ & $5$ & $5$ \\
$6$ & $5{,}364$ & $2{,}094$ & $8$ & $8$ \\
$7$ & $107{,}219$ & $37{,}179$ & $13$ & $13$ \\
$8$ & --- & $910{,}864$ & $21$ & $21$ \\
\bottomrule
\end{tabular}
\caption{The exhaustive computation, in exact integer arithmetic. For $k \le 4$ the maxima are $1, 1, 2, 3$. As a
cross-check, for $k \le 7$ all connected classes were also run with every coordinate set $T$, without the
reduction, by an earlier program whose determinants are rounded floating-point values; it gives the same maxima
($2.07$ billion flats at $k = 7$ before the symmetry reduction).}
\label{tab:computation}
\end{table}

For $k = 8$ the computation agrees with our eight-queens computation [13], which found the vertices of all the
polytopes in the inclusion–exclusion and reported $21$ as the largest vertex denominator.

# How the configurations were found {#sec:search}

We set out to prove the Fibonacci bound. By Lemma \ref{lem:twovalue} it suffices to bound, for each connected flat
$G$ and coordinate set $T$, the minor $|\det N_T|$ of a basis $N$ of the lattice $G \cap \mathbb{Z}^{2k}$, which is
the index of the projection of that lattice to the coordinates in $T$. This bound holds, with equality, for every
$k \le 7$. Expanding $\det[B; e_T]$ for a set $B$ of relations by the Laplace rule splits it into pairs of spanning
trees, one on the $x$-side and one on the $y$-side. That suggested a purely combinatorial bound on the number of
such pairs, but it is false: a $k = 11$ instance has $90 > F_{11}$ pairs. In that instance the lattice spanned by
the relations has index $3$ in its saturation, and the true minor is only $30$.

Searching on the minor itself then found the counterexamples. A beam search that adds one queen at a time on two
lines, in the manner of the discrete Fibonacci spiral, reaches exactly $F_k$ for every $k \le 12$ and never more.
Hill-climbing from the $90$-pair configuration, changing one relation at a time among flats of dimension at most
$4$, found the $11$-queen flat with minor $109$. An exhaustive search of its neighbourhood one queen down (delete a
queen, then add every one or two relations) found the $10$-queen configuration, and the same search from that
configuration found the $9$-queen one. Each candidate was then checked exactly, with the strict definition of a
vertex (fixations at $0$ or $1$, point in the cube).

Our beam searches found no counterexample through spiral-like growth; all three counterexamples were obtained by
modifying existing configurations.

# Open questions {#sec:open}

1. **Kotěšovec's conjecture at $q = 9$.** Does the period of $a_9(n)$ have the factor $37$? Equivalently, does the
   generating function $\sum_n a_9(n) x^n$ have a pole at a root of unity whose order is divisible by $37$? A pole
   at a primitive $37$th root of unity would settle the question positively, but its absence alone would not
   settle it negatively, since a pole at a primitive $74$th root, for instance, would also do. Only the polytopes of
   the inclusion–exclusion with a face whose index is divisible by $37$ can contribute such poles, so this may be
   decidable without computing $a_9$, which is out of reach.
2. **The largest vertex denominator** $\Delta_q$ for $q \ge 9$. We know $\Delta_9 \ge 37$, $\Delta_{10} \ge 56$,
   $\Delta_{11} \ge 109$. Is $\Delta_q > F_q$ for every $q \ge 9$, and how fast does $\Delta_q$ grow?
3. **Conjecture 6.2 of [6]** asks whether every integer between $1$ and $F_q$ is a vertex denominator for $q$
   queens. [6, Example 6.3] reports configurations of seven or fewer queens with every denominator up to $13$, and
   of eight queens with denominators $14$ to $20$. Does it hold for every $q$, and which integers above $F_q$ occur
   for $q \ge 9$?
4. **Structure.** The discrete Fibonacci spiral and all three counterexamples lie on attack flats of dimension $3$:
   each is determined by its attack relations up to translation and scaling. What structural features distinguish
   the configurations that exceed the Fibonacci bound?

# Code availability {#sec:code}

The programs, their outputs, the Lean proofs and the source of this paper are archived at Zenodo and maintained on
GitHub under the MIT license:

- archive (the DOI resolves to the latest version): `\url{https://doi.org/10.5281/zenodo.25109041}`{=latex}
- repository: `\url{https://github.com/Mind37/queens-vertex-denominators}`{=latex}

The check of Theorem \ref{thm:main} needs only Python 3 and runs in a second (the hand computation of Proposition
\ref{prop:nine} needs nothing); the Lean proofs need Lean 4 and
Mathlib. The computation for Theorem \ref{thm:small} needs NumPy and takes about 12 minutes for $k = 8$ on ten
cores.

# Acknowledgments {.unnumbered}

The conjectures and the theory they live in are Seth Chaiken's, Christopher Hanusa's and Thomas Zaslavsky's, and
the problem goes back to Václav Kotěšovec. The software, computations and drafting of this paper were carried out
with some assistance from Anthropic Claude Opus 5.5, and the starting configuration of Section \ref{sec:search} came
from a review of the work with a second AI system. The author reviewed the work and takes full responsibility for
it.

# References {.unnumbered}

\small

[1] M. Beck and T. Zaslavsky, Inside-out polytopes, *Adv. Math.* 205 (2006), 134--162.

[2] J. Bell and B. Stevens, A survey of known results and research areas for $n$-queens, *Discrete Math.* 309(1)
(2009), 1--31.

[3] S. Chaiken, C. R. H. Hanusa and T. Zaslavsky, A $q$-queens problem. I. General theory, *Electron. J. Combin.*
21(3) (2014), P3.33. arXiv:1303.1879.

[4] S. Chaiken, C. R. H. Hanusa and T. Zaslavsky, A $q$-queens problem. II. The square board, *J. Algebraic Combin.*
41 (2015), 619--642. arXiv:1402.4880.

[5] S. Chaiken, C. R. H. Hanusa and T. Zaslavsky, A $q$-queens problem. III. Nonattacking partial queens,
*Australas. J. Combin.* 74 (2019), 305--331.

[6] S. Chaiken, C. R. H. Hanusa and T. Zaslavsky, A $q$-queens problem. IV. Attacking configurations and their
denominators, *Discrete Math.* 343(2) (2020), 111649. arXiv:1807.04741.

[7] S. Chaiken, C. R. H. Hanusa and T. Zaslavsky, A $q$-queens problem. V. Some of our favorite pieces: queens,
bishops, rooks, and nightriders, *J. Korean Math. Soc.* 57(6) (2020), 1407--1433. arXiv:1609.00853.

[8] V. Kotěšovec, *Non-attacking chess pieces (chess and mathematics)*, 6th ed., 2013. Available at
<https://oeis.org/wiki/User:Vaclav_Kotesovec>.

[9] T. B. McAllister and K. M. Woods, The minimum period of the Ehrhart quasi-polynomial of a rational polytope,
*J. Combin. Theory Ser. A* 109 (2005), 345--352.

[10] The mathlib Community, The Lean mathematical library, in *Proceedings of the 9th ACM SIGPLAN International
Conference on Certified Programs and Proofs (CPP 2020)*, 2020, 367--381.

[11] OEIS Foundation Inc., *The On-Line Encyclopedia of Integer Sequences*, <https://oeis.org>: A000170 ($n$ queens
on the $n \times n$ board), A178721 (seven queens) and A252593 (eight queens).

[12] B. Parker, Seven nonattacking queens on an $n \times n$ board: the exact generating function and a minimal
recurrence of order 197, Zenodo, 2026, doi:10.5281/zenodo.24911089.

[13] B. Parker, Eight nonattacking queens on an $n \times n$ board: the exact generating function and a minimal
recurrence of order 477, Zenodo, 2026, doi:10.5281/zenodo.24991427.

[14] M. Simkin, The number of $n$-queens configurations, *Adv. Math.* 427 (2023), 109127. arXiv:2107.13460.

\normalsize
