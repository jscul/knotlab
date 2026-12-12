# What an actual release permits at either side

**Setting.** Use the eight-place odd-or-constant table and require a binding on the once-used letters after each birth. The claims here are deterministic. Fix any finite stage and **any** missing word on its available list. At each step an old assignment extends by choosing the parity of the fresh names, so earlier physical projections survive.

Consider a tracked fresh six, made at one knot $v$, shortened four times by single uses. When its two remaining names separate, their missing words are the mixed pair $01,10$ independently of the other missing letters. This is a product of **missing** sets by the [exact update](../EIGHT-MAKERS-20261211-001/proof/identities.md). A pair at this release can first be used only together. When it is used it starts a separate six with missing weights two and four. At all later writes the active names descended from the release stay separate from the remaining available names. To see why, the two missing factors each have fixed parity. No legal two-letter change can use one letter of each. A write within one factor leaves the other factor unchanged and gives a new fixed-parity missing factor in its place. This argument applies inductively even after further divisions.

The first use and all subsequent births on that side are joined to the rest of the physical knots by precisely the two released names. The entire younger side is connected, since it has one first knot and every later one on that side takes two inputs made there. The remaining older side, including any subsequent writes there, is also connected. A portion begun at one such use and with several disjoint descendant sides removed remains connected for the same reason. The assertion is about the actual physical history. A product of missing sets on its own would not identify which physical names are shared.

## Equal here, mixed there

Cut at a used release. Keep the prescribed exterior word. Read at the two shared names the assignments attainable on each of the two sides. The older side permits exactly $00,11$ and the younger side exactly $01,10$. Both statements hold even if **only odd rows** are used on the side under consideration.

To prove it, temporarily drop all writes on the younger side. The other writes, in their original order, are legal: the missing factor for those choices evolves independently. The missing words of the remaining history include the fixed exterior on that side together with either $01$ or $10$ at the released pair. Indeed the final word restricts to a missing word of its factor, and the pair has remained detached in the shortened history. At the two shared names the older side thus forbids both mixed states. Either equal state must be possible by K2. The full prescribed word is impossible, so the younger side cannot permit an equal state.

On a connected set of knots consider just the equations requiring odd total at each knot. Fix all boundary letters. The internal names occur twice. The equations are solvable precisely when the total of the fixed boundary letters equals the number of knots modulo two. Necessity follows by summation. For sufficiency, set the non-tree links arbitrarily and solve toward a root on a spanning tree. At a two-name boundary left free this realizes both words of one parity. Applying this to the two sides proves the remaining assertions, including that there are no other parity possibilities on either side under the original law.

## One incoming pair and two outgoing pairs

Take a part begun by the first use of a released pair. Pick two further such releases **in that part**, with disjoint used descendant sides, neither contained in the other. Delete their younger sides. Write the three interface pairs at the resulting connected part as $(0,P),(0,L),(0,R)$ in any consistent chosen order. Keep all unselected branches and the pinned physical exterior. The odd equations on this part are soluble exactly when
$$
 P+L+R=1\pmod 2.
$$
Indeed its full incoming side requires odd boundary parity at its pair after accounting for all its fixed exterior letters. Subtract the same equations for the two deleted younger sides. Each contributed one, giving the displayed requirement.

We can realize the following four cases with actual hidden letters.

| $L$ | $R$ | $P=LR$ | Rows used |
| --- | --- | --- | --- |
| 0 | 0 | 0 | One constant zero row, the rest odd |
| 0 | 1 | 0 | All odd |
| 1 | 0 | 0 | All odd |
| 1 | 1 | 1 | All odd |

For $000$ use the constant at the maker $a$ of the left release. It has no pinned exterior positions. Its two incoming names and the four names it supplied singly lead to knots in the remaining part. The other two are its outgoing pair, held at zero. It cannot be the first knot of this part, since the first further birth there had to take both names from the first knot, whereas $a$ supplied four singles and its final pair together. In particular the first knot has a double use even if that birth started a further part.

Deleting $a$ leaves this part connected. Every other knot after the first still has an earlier neighbor: a single use of $a$ took the other name elsewhere, and its only double use began the deleted younger side. The claim includes later growth and other branches since a birth outside a separated side never took a name made in it. Set all slots of $a$ to zero. The original odd equations missed their total by exactly one. Replacing this one odd demand by zero corrects that total. Solving the remaining connected system by the tree argument therefore gives a physical assignment.

Each of these choices can be fixed separately for each of the four pairs of input bits. A physical hidden letter in this part is thus a Boolean function of $L,R$. Over any field it agrees on Boolean inputs with a linear combination of $1,L,R,LR$. This is a calculation about assignments to existing names. No product table or additional rule has been inserted into the history.

## What happens at the ends

The part outside the top release has an all-odd filling at interface $00$. At a bottom part the input $(0,t)$ with $t=1$ permits a pure odd solution. For $t=0$ there is no solution. If the part contains a fully spent holder $w$ of a further used release, delete $w$'s odd demand, keep every other demand odd and solve toward $w$ using a spanning tree. Its eight positions must then give a forbidden row, including under the original table with constants, since otherwise we would have a solution at $00$. This fixes a particular failure for that part and that word. The same argument at the top part works for an inconsistent choice of its three pairs provided the two child sides can actually fill their corresponding inputs. In particular it applies at $(P,L,R)=(0,1,1)$, the only failed top row needed below.

These statements concern the **specified** charges and the chosen hierarchy inside the observed prefix. They hold again for any later prefix and any new missing exterior word. The auxiliary assignments can change when the observed word changes.
