# Probability of any direct successor of the two-double cross

**Result.** For the fixed prepayment type of birth 35, let $p$ be the probability that withholding this payment restores any later actual loss on a surviving pair of names. Under uniform eligible first name and uniform legal partner,
$$
       p\ \le\ \frac{114281}{1590680}+
                \frac{75569447}{10781205435}
          =\frac{22346422313}{283391685720}<0.078854.
$$
The first term covers the sixteen-name daughter and every part subsequently derived from it. The second covers the opposite pair and all its descendants. The initial part was a whole fourteen at the even entrance. Its two issued sixes are crossed and its two old names are put aside. Every other part already separate before that payment is unaffected by its omission. The bound is conditional on an observed start with this full prepayment table and the specified pair, up to one naming. The two daughters share the same physical deadline. A union bound suffices. [Exact entrance and exterior guard](proof.md#what-35-changes-in-each-part) · [Earlier mean-count bound](price.md#every-direct-target-in-the-two-daughters)

## Two original lists that prevent any restored meeting

The paid sixteen has one total and the three separate mixing requirements on the fives $A,B$ and the source's six $W$. Any retained use of $W$ makes the literal omission undefined. Let $r,s$ be the numbers of **original** $A,B$ names still loose on the family roster. As long as $r,s\ge3$ **after** a proposed losing payment, the omitted history cannot restore any surviving meeting anywhere in this family.

To check this, start with the two omitted after-words for a proposed common pair. Keep their new names as in those two words. The names still loose from $A,B$ have been used in no intervening payment, so changing them cannot spoil any later primitive condition on any backward lift. On each of the two loose lists make the words mixed while keeping exactly the indicated flip. With no watched name there choose one mixed word. With one watched name keep two other letters opposite. With both watched names on the same list, set them opposite and interchange them. The two resulting words have the same parity because the physical test flips two bits. Choose one mixed value of the intact $W$ to fit the actual total. At every backward orientation the initial $A,B$ lists are mixed already on their unspent names, $W$ is mixed, and every backward step changes the total by a known one. Thus both words belong to the actual after relation. Other actual daughters are independent at the source cut. Further restrictions in the omission can only remove candidate witnesses. This proof does not require all subsequently issued suppliers to have three names left.

Also, while $r,s\ge3$, all those loose originals and the six $W$ belong to a single complete menu. For one original letter choose a supporting actual word and hold two of its loose companions opposite. Choose the other original list mixed on its loose names. The letter can now flip with a chosen $W$-letter, keeping the new names fixed and fitting the starting total with the other five $W$-letters, which can stay mixed. The same backward argument proves both rows. Completeness then gives the common menu. Other descendants might already be in different parts. [Separate complete menus and exact two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

Allow success immediately when $r$ or $s$ first reaches two or fewer. Write $H_{r,s}=1$ at that boundary. Otherwise the current menu contains $r+s+6+z$ names. At the first touch of the two lists or $W$, a use of $W$ ends the attempt. The safe original doubles and crosses have multiplicities $\binom r2,\binom s2,rs$. Singles against the other names have multiplicities $rz,sz$. Divide by $\binom{r+s+6}{2}+(r+s+6)z$, the number of touching pairs. The ratio is linear over linear in $z$. Its supremum is attained at zero or approached at infinity. This gives the uniform upper recurrence
$$
 H_{r,s}=\max\left\{
 \frac{\binom r2 H_{r-2,s}+\binom s2 H_{r,s-2}+rs H_{r-1,s-1}}
      {\binom{r+s+6}2},
 \quad \frac{rH_{r-1,s}+sH_{r,s-1}}{r+s+6}\right\}.
$$
The comparison applies at each observed waiting prefix. All intervening draws avoiding the lists and $W$ can change $z$. The same maximum still applies. If no touch occurs there is no success. The values for $(r,s)=(3,3),(3,4),(3,5),(4,4),(4,5),(5,5)$ are respectively $1/2,5/13,32/91,20/91,76/455,19/182$.

The first two payments of the sixteen avoiding $W$ preserve one complete menu, including their new names. This holds even for two doubles on the same original five. Neither can lose a surviving old meeting. If a third payment spends $W$, that payment and all later ones fail the literal test. Thus average over three safe services before applying $H$. At populations $16,20,24$ all unordered pairs are uniform. With $r,s$ old names and $o=m-6-r-s$ others outside $W$, the unconditional mass for taking $i,j$ of the two lists and no $W$ is
$$
 \binom ri\binom sj\binom o{2-i-j}/\binom m2,\qquad i,j\ge0,\quad i+j\le2 .
$$
Start at $(5,5)$, replace it by $(r-i,s-j)$ at each service, and apply $H$ at the third cut. The three-service surviving mass is $13923/139840$. Its weighted upper price for ever seeing the loss is $114281/1590680<0.071845$. In particular we allow success already at the third draw whenever an original count is at most two, even if it crossed that threshold at a prior lossless double. No meeting between a newly separated six and $W$ is assumed after that threshold. [Proof for the first two services](../../FIRST-DEPARTURE-20261213-001/restart/after.md#when-can-the-sixteen-first-lose-an-old-meeting)

## The opposite pair and its exterior

Use independent rate-one first-name clocks. Inside the pair family, the earliest possible effect requires redemption to a six and then at least three further services. If the third of those services is outside the physical losing classes, even that one cannot qualify, and at least a fourth service is needed. The losing classes have total share $q=128/455$ among the three-service histories after redemption. Specifically the second draw has classes of $6,15,24$ out of 45, with respectively $60,0,33$ possible losses out of 91 at the third. All intervening paid choices stay in the checked family. At fixed original exterior only the odd entrance section can improve on the actual full mixed-even section. [Three-service classification](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws)

Let $T_*$ be the time to redemption and those first three further services, plus the wait to one further service on the complement of the stated classes. The physical first target time is at least $T_*$. The entire pair-family rate depends only on its service count and its waiting times are independent of the ranked choices. Consequently
$$
  J(b)=\mathbb E e^{-bT_*}
       =\left(\prod_{v=2,6,10,14}\frac{v}{v+b}\right)
          \left(q+(1-q)\frac{18}{18+b}\right).
$$

In the sixteen, label the two original fives by $A,B$, with every subsequent within-label payment assigning its label to its six. A cross of these two labels or any use of $W$ destroys the exterior support for an odd redemption. The proposed loss inside the pair family cannot occur after this. Initially only the twenty same-five doubles among 120 pairs avoid those outcomes. After such a double the complete twenty contains nine names of that label (three original and six new), five of the other label, and $W$. A second service keeps the test alive only on $\binom92+\binom52=46$ of the 190 pairs. After that second safe service, use only the effective ending rate of at least eight. This is an exterior stop for the entire pair family even if the sixteen divides later. [Why a cross kills the odd option](proof.md#what-35-changes-in-each-part) · [Effective ending](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate)

After the first successful double the resulting upper survival function is
$$
 S_2(t)=e^{-20t}+\frac{92}{19}\int_0^t e^{-20u}e^{-8(t-u)}\,du
       =\frac{34}{57}e^{-20t}+\frac{23}{57}e^{-8t}.
$$
At the source the upper survival function is therefore
$$
 S(t)=e^{-16t}+\frac83\int_0^t e^{-16u}S_2(t-u)\,du
     =\frac{24}{19}e^{-16t}+\frac{23}{171}e^{-8t}
                         -\frac{68}{171}e^{-20t}.
$$
The stopping experiment represented by the integrals makes $S$ nonincreasing. The clocks in the pair family are independent of this actual exterior. Thus the probability of any direct target there is at most $\mathbb E S(T_*)$. Evaluate all three transforms at the **same** lower time $T_*$, including the term with negative coefficient. This gives
$$
 \frac{24}{19}J(16)+\frac{23}{171}J(8)-\frac{68}{171}J(20)
       =\frac{75569447}{10781205435}<0.007010 .
$$
An arbitrary amount of outside activity may intervene on the whole physical tape. The calculation bounds the chance of one or more genuine direct children. Converting it to a mean number of children, or multiplying it once per node of a family chosen in hindsight, would require a separate count.

The [exact check](first.py) evaluates the six small race states, the three draws and the three clock transforms. From the repository root:

~~~sh
timeout 4s prlimit --as=134217728 -- python3 -IB research/CARRY-CAUSES-20261213-001/turnover/first.py
~~~
