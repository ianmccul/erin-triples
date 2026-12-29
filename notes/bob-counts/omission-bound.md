# At least 198 bobs in a true round 5,004

For any 5,004 of Erin Triples with plains and bobs, an
[earlier calculation](near-bobs.md#a-short-calculation-for-5004-and-5010)
gives at least 195 bobs. Here we exclude exactly 195. By the
[omission test](../other-designs/near-extent.md#5004) the number of bobs is a multiple
of three, so this gives **at least 198**. Whether a 5,004 is possible
at all remains open.

## A group for the omissions

Assume there are $b=195$ bobs. Form the $b$ overlapping
[groups of two successive runs](adjacent-runs.md#which-pairs-occur).
Each used suffix occurs in exactly two groups. For the group of type
$a=(i,j)$ count $\ell_a=(i+j)/2$ sixes. The sum is 834.

There are two possible lists of missing suffixes, up to even relabelling.

~~~text
1234 2536 4623 5137 6753 7413
1234 2537 4723 5136 6413 7653
~~~

Add a **single extra group** of length zero. Its type is the list,
its start the even relabelling taking the list to the actual omissions.
It includes each missing suffix twice. This gives 35 types in all.

For each type $a$ the table below supplies a constant $h_a$, a
function $w_a$ summing to zero on suffixes, a function $u_a$ on
even starts and run lengths, and an integer vector $v_a$ of dimension
four at each even row. Read the data for $S$ in the labelling taking
the start of $R$ to rounds. If $R$ is of type $a$, set

$$
\begin{aligned}
 F_R(S)&=h_a+\sum_{s\in S}w_a(s)+u_a(y,i)-u_a(z,j)
           &&\text{for an ordinary group},\\
 F_R(S)&=-195 h_a+2\sum_{s\text{ missing}} w_a(s)
           &&\text{for the extra group}.
\end{aligned}
$$

Here $(y,i)$ and $(z,j)$ are the starts and lengths of the two runs
of $S$. For each fixed $R$ we have $\sum_S F_R(S)=0$. The constants
cancel because exactly 195 groups are ordinary. All suffixes occur
twice and each run occurs in both positions.

As in the [sum of squares](adjacent-runs.md#cancelling-terms-and-squares),
put
$$
 K_R(S)=\sum_{t\text{ even}} v_a(yt)\cdot v_c(t),\qquad
 V_R(S)=K_R(S)+F_R(S)+F_S(R)
$$
for $S$ of type $c$ and relative start $y$. The total of $V$ is the
total of $K$, the squared length of a sum of vectors, so is nonnegative.

## The integer checks

Use $D=100{,}000^2$. For an ordinary group $R$ at rounds compare
all ordinary groups $S$ at every even start. Keep those that agree
on all shared requirements, including the preceding and following
starts. There are 2,568,627 such ordered comparisons with $S\ne R$.

For a given $R$ take the 194 largest **positive** scores $V_R(S)$,
padding with zeros as needed. Call their sum $U_R$. There are at
most 194 other ordinary groups in the proposed block, all distinct.
This bounds their total even if the highest scores would require
mutually incompatible groups.

For the extra group $M$ at rounds, compare with each ordinary group
whose requirements avoid all six missing suffixes. The two cases
give 157,272 comparisons in total. The verified bounds are

$$
\begin{aligned}
 2(V_R(R)+U_R)+2D\ell_a &\le 85{,}488{,}423{,}578,\\
                 V_M(R)&\le 220{,}305,\\
                 V_M(M)&\le -276{,}506{,}764 .
\end{aligned}
$$

The last two diagonal values in list order are $-276{,}506{,}764$ and
$-287{,}608{,}480$. Sum the inequalities, counting $V_M(R)=V_R(M)$
in both directions, to obtain

$$
\begin{aligned}
 2D\cdot834
 &\le 2D\cdot834+2\sum_{R,S}V_R(S)\\
 &\le 195(85{,}488{,}423{,}578+4\cdot220{,}305)-2\cdot276{,}506{,}764\\
 &=16{,}669{,}861{,}422{,}082<16{,}680{,}000{,}000{,}000=2D\cdot834 .
\end{aligned}
$$

Thus the upper bound is only 833.4930711041 sixes, a contradiction.

## Reproduction

Run [omission_bound.py](../../python/omission_bound.py) with the
[compressed table](../../data/omission-weights.xz). The first two commands
check the earlier bound and the third checks the strengthened one. Use Python
3.10 or later with NumPy, or add `--standard` to the last command
for the slower standard-library calculation.

~~~sh
python3 -B python/square_bound.py
python3 -B python/near_bobs.py
python3 -B python/omission_bound.py
~~~

The table is xz-compressed plain text. Within each line use the 33
ordinary types in lexicographic order followed by the two lists above.
The first line gives $\sqrt D$, the divisor $L=10^7$, then the 35
constants. Each suffix line gives its name and 35 weights. Each even
row line gives its name, 35 lists of seven potentials in order of
run length and 35 vectors of dimension four. Multiply the constants,
weights and potentials by $D/L$ before use. Use the vectors as given.
The search for the table used numerical optimization. Verification
uses integers throughout.
