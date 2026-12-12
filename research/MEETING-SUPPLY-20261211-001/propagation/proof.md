# One later component collects most of the observed origins

**Standard statement.** Fix a stage $n$. At a later, finitely observed stage distinguish $b$ actual knots born after $n$, each with its own intact fresh group of six. These groups must belong to one tracked collection inside a complete menu of $c_0\le C_0 b$ available names. Continue the collection by the [physical group updates](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words). At a split follow the child menu containing its surviving groups. A local draw means one actual birth from this continuing complete menu. Use either uniform eligible first names followed by uniform partners, or uniform legal unordered pairs.

For any $C_0<\infty$ and $A>0$ there are constants $L,b_0$ such that, conditionally on the observed starting history whenever $b\ge b_0$, the probability of the following joint event is at most $e^{-Ab}$:

* the indicated menu makes $2\lceil Lb\rceil$ local draws along its continuation, and
* by the last draw, every connected component formed by knots **born after $n$** contains at most $2b/3$ of the distinguished knots.

The estimate permits an additional adapted stop, by intersecting the event with completion before that stop. For every fixed $\eta\in(0,1/3]$, the bound also holds with $2b/3$ replaced by $(1-\eta)b$, with constants allowed to depend on $\eta$. If each distinguished knot already consumed two names available at $n$, a component containing $k$ distinguished knots consumed at least $2k$ distinct names from that stage. An available name is spent only once. This conclusion uses only physical links between later knots. It permits other, untracked births in the same component.

**Nearest known result.** The [growth proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#drift-at-a-surviving-launch) controls one collection through loss of groups and physical menu splits. The [small part detecting proof width](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#a-small-part-witnessing-the-whole-difficulty) may connect through knots older than the chosen stage. Here colors follow only fresh names made by later knots. The estimates below give a meeting for every balanced division using one observed list of origins.

## A color follows actual fresh names

Fix any division of the $b$ origins into red and blue, with at least $b/3$ of each. For each color keep its own subset of the tracked groups. At the start these are just the intact sixes of that color. Shorten colored groups according to the actual draw. When a shortening leaves a pair, drop that pair from the color. When two names in the same colored group act together, drop the whole group and give its color no fresh group at this draw. When a colored name meets any name outside its group, give the new six that color. A draw without a colored endpoint adds nothing to this color. These rules can be run for each color even after a red-blue meeting. Before the first such meeting the two lists are disjoint.

These subsets stay inside the continuing tracked collection. A draw in distinct groups of the collection shortens them and adds its fresh six to the collection. A cross from a group to a name outside the collection also adds the fresh six to the continuing or combined collection. A same-group draw removes the old group, and a pair separated by shortening no longer contributes. The surviving groups still offer every pair of their names, hence they all lie in a single child at any split of the complete menu. These are exact [group and offer identities](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-offers-and-the-changes-in-weight). If the whole tracked collection disappears, a continuation requiring it may stop. As long as a color has positive weight, that collection has surviving groups.

Every colored group has a physical connection from its maker to an origin of its color using only knots born after $n$. This holds for the original sixes. When a cross produces a new colored six its maker takes an actual name of an older colored maker, extending that connection by the new knot. Dropping or shortening groups leaves the witness for every retained name intact. Consequently a draw using one name of each color puts an origin of each color in the same later component. Other untracked meetings can also connect origins.

Conditional on the current menu acting, its unordered pair is uniform. For uniform first names every member has exactly $c-1$ partners in this menu, where $c$ is the current menu size. For uniform unordered pairs all its pairs have the same weight directly. Different complete menus are disjoint factors and cannot rejoin. While the menu waits, outside draws preserve its names and offers. To use local estimates without conditioning on future activity, one may expose which menu acts before drawing its uniform pair. Generate the next pair of the followed menu independently of the outside draws made while it waits. If the draw never occurs, or the experiment stops, discard its unexposed pair. Thus a nonnegative estimate on continuing local paths applies to the intersection with actual completion of those paths. Equivalently, sum the uniform within-menu estimate over the possible histories up to selection of this menu, assigning zero to paths stopped before selection. Counts and weights of its tracked groups stay fixed during the wait. After $j$ of its draws,

$$
                          c_j\le c_0+4j .                                      \tag{1}
$$

Each birth replaces two names by six, and a split may discard part of that resulting menu. No outside draw adds names to it.

## Growth and losses for a specified color

Let $X_s$ be its number of groups of size $s$, for $3\le s\le6$. Write $g=\sum_s sX_s$ and $W=\sum_s(s-2)X_s$. Thus $3W/2\le g\le3W$. At one local draw $\Delta=W'-W$ is $3$ if just one endpoint is colored, $2$ if both are colored and in different groups, $-(s-2)$ if they belong to the same colored group of size $s$, and zero otherwise. Both colors can be accounted for separately in this calculation on their meeting draw. In particular $-4\le\Delta\le3$.

Temporarily count every double colored endpoint as a gain of two. For a same-group pair of size $s$ its actual increment is smaller by $s$. The ordered-pair count gives

$$
 \mathbb E\Delta=
 \frac{6g(c-g)+2g(g-1)-\sum_s s^2(s-1)X_s}{c(c-1)} .                        \tag{2}
$$

The sum subtracted is at most $30g$. For $c\ge17$ it follows that

$$
 \mathbb E\Delta\ \ge\
       \left(3-\frac{45}{c-1}\right)\frac{W}{c},
 \qquad
 \mathbb E\Delta^2\ \le\ 16\,\Pr(\text{at least one colored endpoint})
                 \ \le\ 96\frac{W}{c}.                                        \tag{3}
$$

All these are conditional single-draw quantities. Two consequences are needed because the loss of an entire group can occur repeatedly.

First fix any $K>0$. At a draw hitting this color, the relative probability of a same-group pair is at most $5/(c-1)$. Indeed its unconditional chance is at most $5g/[c(c-1)]$, while the first of two uniformly ordered endpoints alone hits the color with chance $g/c$. Every other hit increases $W$ by at least two. The expected multiplier of $e^{-KW}$ conditional on a hit is at most

$$
                  e^{-2K}+\frac5{c-1}(e^{4K}-e^{-2K}).
$$

This is at most one for all sufficiently large $c$, with the threshold depending only on $K$. For $W\ge b/2$ one has $c\ge3b/4$. Starting with $W_{\rm in}\ge h\ge b/2$, the probability of an actual first crossing to $W<h$ before any prescribed finite local horizon is at most

$$
                           e^{-K(W_{\rm in}-h)} .                               \tag{4}
$$

To see this, iterate the nonnegative potential up to the first crossing, freezing it on a crossing and dropping paths that otherwise stop. Each crossing contributes at least $e^{-Kh}$. The threshold on $c$ is needed only before the crossing. In particular from the starting $W_0\ge4b/3$ a crossing below $b/2$ costs at most $e^{-5Kb/6}$.

Second choose an absolute small $\theta>0$ and put $q=\theta b$. While $W\ge b/2$, for all sufficiently large $b$,

$$
                  \mathbb E(1+\Delta/W)^{-q}\le 1-\frac{2.8q}{c}.              \tag{5}
$$

Here is the uniform Taylor bound. For $b\ge16$ and $|x|\le8/b$, the second derivative of $(1+x)^{-q}$ in absolute value is at most $q(q+1)e^{16\theta+32/b}$, since $-\log(1-8/b)\le16/b$. Use $x=\Delta/W$ and (3). The possible loss in the coefficient of $q/c$ beyond the leading $3$ is at most

$$
                   \frac{45}{c-1}
                   +48 e^{16\theta+32/b}\frac{q+1}{W}.
$$

Taking, for example, $\theta=10^{-4}$ makes this less than $0.2$ for all sufficiently large $b$, since $(q+1)/W\le2\theta+2/b$. In (5) the right side is positive in this range. The inverse moment applies to the degree of growth in a finite number of local draws.

## Two consecutive intervals of local draws

Put $J=\lceil Lb\rceil$ with $L\ge\max(1,C_0)$. In the first interval discard paths when $W<b/2$, or when the followed menu or the experiment stops. Iterating (5) on the surviving paths and using (1) gives

$$
 \begin{aligned}
 \mathbb E\!\left[W_J^{-q}\mathbf1_{\rm surviving}\right]
 &\le W_0^{-q}\prod_{j=0}^{J-1}
                   \left(1-\frac{2.8q}{C_0b+4j}\right)\\
 &\le W_0^{-q}\left(1+\frac{4J}{C_0 b}\right)^{-0.7q}.
 \end{aligned}                                                                  \tag{6}
$$

The sum of $(C_0 b+4j)^{-1}$ is at least its integral from $0$ to $J$. Thus at $H=b L^{0.6}$ the probability of actually reaching $J$ without crossing the lower barrier and still having $W_J<H$ is at most

$$
           \left[\tfrac34 L^{0.6}(1+4L/C_0)^{-0.7}\right]^{\theta b}.           \tag{7}
$$

Its exponential rate in $b$ can be made arbitrarily large by increasing the fixed $L$. From a successful first interval with $W_J\ge H$, (4) bounds the chance of an actual crossing below $H/2$ in the next $J$ draws by $e^{-KH/2}$.

Apply these bounds to both colors. Whenever both weights are at least $H/2$ and a red-blue draw has yet to occur, the two lists have at least $3H/4$ names apiece and are disjoint. For $J\le j<2J$, (1) gives $c_j\le10Lb$ for all sufficiently large $b$. The probability of a red-blue pair on this local draw is consequently at least

$$
       \frac{2g_{\rm red}g_{\rm blue}}{c_j(c_j-1)}
                     \ \ge\ \frac{L^{-0.8}}{100}.                              \tag{8}
$$

Iterate the chance of avoiding this specified event at each of the next $J$ actions, dropping paths as soon as a barrier or stop is reached. The probability of avoidance with both weights sustained and all these draws completed is at most $\exp(-bL^{0.2}/100)$. Independence between successive draws or between the two color-growth estimates is unnecessary.

For this one balanced division, the probability of completing $2J$ draws with no later component containing both colors is therefore bounded by

$$
  2e^{-5Kb/6}
  +2\left[\tfrac34 L^{0.6}(1+4L/C_0)^{-0.7}\right]^{\theta b}
  +2e^{-K b L^{0.6}/2}+\exp(-bL^{0.2}/100).                                  \tag{9}
$$

Choose $K$, then $L$, so each exponential rate exceeds $A+\log 2+1$ and then take $b$ sufficiently large. These constants depend on the requested rate and initial menu bound. They need not give practical finite-size thresholds.

At the final stage the partition into actual later components partitions the $b$ origins. If none contains more than $2b/3$, some union contains between $b/3$ and $2b/3$. Choose one such component if there is one in that interval. Otherwise all have fewer than $b/3$ origins, and the first union reaching $b/3$ is small enough. Color that union red and its complement blue. This is one of at most $2^b$ divisions of the previously distinguished knots, and no later component mixes its two colors. Summing (9) over these divisions proves the theorem.

For the last strengthening, if every component has at most $(1-\eta)b$ origins, the same accumulation supplies a division with at least $\eta b$ of each color. When every component falls below $\eta b$, the accumulated part has fewer than $2\eta b\le(1-\eta)b$. In the single-division estimates use $b'=3\eta b$ as the scale, so that $W_0\ge4b'/3$ and $c_0\le (C_0/(3\eta))b'$. Only the integer draw counts need rounding. Choose a rate in $b'$ large enough to beat $(A+\log 2)b$, and sum over the same $2^b$ divisions. Enlarging the constant local horizon in units of $b$ preserves the conclusion since existing connections persist. These estimates refer to the finite number of local draws. Converting that horizon into a bound on all physical births requires the separate supply and menu-activity estimates.
