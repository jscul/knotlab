# Six works once positions can have different jobs

**Standard statement.** Drop invariance of the primitive under all permutations, keeping common complementation, two exchangeable inputs, four fresh outputs, the same relation at every step and existential elimination of both inputs. At arity six two separated factors of excluded words can each support unbounded complete sets of permitted pairs on a single legal order. Six is least for the local test below even allowing arbitrary output roles.

**Nearest known result.** The [symmetric six-name result](../SIX-CHOICES-20261211-001/proof/proof.md) bounds all but one growing family. Here a different relation and a consistent choice of roles remove that bound. This is an exploratory countermodel to dropping the symmetry hypothesis in the [arity comparison](arity/proof.md). The proof uses no probabilities.

## Law and first split

Write a copy as two inputs x,y and four outputs U. Write p for parity. Let S(U) exclude just 0001 and 1110. The **missing** words have
\[
                x+y+p(U)=0\pmod 2,\qquad S(U).
\]
All names of the first copy are initially available. A new copy may use any old pair for its two inputs, never old names as outputs. The last output is distinguished. The missing set is nonempty, of fixed parity, with common reversal symmetry. It has 28 words, so no renaming or independent bit flips can turn it into the symmetric six-name rule with 30. Indeed it is the symmetric rule's *two-input behavior* that merits care, since primitive cardinality alone would not distinguish two future kernels.

For each U satisfying S, both missing input pairs of the appropriate parity are present. Both parities occur. Thus an attachment is legal exactly if two old missing words differ on the proposed pair. In a new missing word S(U) holds and both old fillings of parity 1+p(U) were missing. Total missing parity flips. These assertions follow by [covering four fillings](composition.md). Each described nonempty missing set therefore passes K1–K3.

First pay the two initial input names. The missing words are two S groups of four with odd total parity. Twice use one name in each of those groups, first their first names and then their distinguished names. Each time attach a new four. In a cross both values of each removed letter must work in its old group. S says exactly that the four are mixed after reversing their last letter. Thus each old remainder must be mixed in that same coding. The remaining two ordinary letters in each group must now be opposite. They give two separate factors, each with missing set {01,10}. The other two groups of four obey S and together have odd parity. Both steps are possible since one can choose mixed remainders and fill the new group to either parity. Separate factors cannot meet across the split by the [general counting argument](../SIX-CHOICES-20261211-001/memory.md). They are factors of the restrictions on **missing** words within a single relation.

## Renewing partners without bound

Work inside one separated pair. Spending it gives a four whose missing words are **all** even words, since both exceptions to S are odd. Pay two of that four, leaving a free two-letter remainder R₀ subject only to p(R₀)+p(U₁)=1, where the next four U₁ obey S. Repeatedly pay the first two ordinary letters of the newest four. Let Rᵢ be the remaining two of Uᵢ after such a step. Let pᵢ denote the total parity required of Uᵢ before it was shortened. With Uₜ the newest intact issue, the missing words are given exactly by
\[
 S(U_t),\quad p_t=p(U_t),\quad
 p(R_0)=1+p_1,\quad
 p_i=p(R_i)+1+p_{i+1}\pmod 2,\quad
 (p_i,p_{i+1})\ne(1,1)\quad(1\le i<t).
\]
Indeed when the two required fillings are opposite they both satisfy S with every remainder. When they are equal, both satisfy S exactly when the remaining ordinary and distinguished letters agree, so p(Rᵢ)=0. By the parity recursion this excludes exactly the transition (1,1). The earlier conditions use Uᵢ only through its parity. This proves the description by induction, including the case t=1 with no transitions.

Every pair of living names in this factor is eligible. A pair within a remainder can flip together. Within Uₜ choose parity zero, where every word is available in the missing set. For two different groups indexed i<j, with indices 0 through t, choose the string p₁,…,pₜ zero off the interval i+1,…,j and alternating on it. Toggling exactly that interval preserves the ban on consecutive ones. It toggles only the two required group parities, including the last if j=t. Choose the remainder bits accordingly and flip the two designated letters. If the last group is affected, there is an S word of each required parity that survives the designated flip. Choose any allowed odd member of S and its even neighbor. If unaffected choose any compatible S word. This constructs the two missing words. All parts of the recursion thus have actual fillings.

Alternate this order in the two separated factors. Each gains two names per local payment and retains the complete choice of partners. This gives the local test too. A pair spends itself, the next payment leaves two of those four, and every one of them can meet every name of the second four. No almost-sure assertion or eventual spending of every name in this prescribed order follows.

At five, two old inputs would issue three. In a rule invariant under common reversal, a two-name factor of the missing set is itself invariant under reversal. If it can pay, its successor on three names is a nonempty reversal-invariant set with no one-letter differences. It has only two opposite words. Indeed any third word is one flip from one of them. No pair of names can then be paid within this factor as doing so would require two words differing in exactly two places. Positive gain rules out smaller arities. Thus six is sharp for this **local** test once fixed input and output roles are allowed.

## Control on changes of letters

Change S to exclude 0000 and 1111 instead. The same two crosses still release opposite pairs. Spending either now gives exactly the six balanced words on four. Paying within that four leaves a mixed pair and a separate balanced four. No cross is offered at the first opportunity. The two primitive tables by themselves are equivalent by flipping the last output and one input. Performing those flips independently at every copy can instruct the same shared name to change coding at just one occurrence. That changes the rule for identifying the letters. The two histories' different menus disprove equivalence under one consistent recoding of each shared name with the same roles and payments. No claim of two distinct primitive classes rests on those two tables.

[Literal filling check](checks/roles.py) · [results](checks/roles.json). The two isolated factors show 15 versus 7 offered pairs after the first internal payment and 91 versus 11 after the fifth. The one-step pilot with both choices took about a second, including the two canonical primitive checks and three-name sections. Five steps require at most 16,384 living words per factor with repeated three-letter sections checked only once, estimated under a minute and run in about a second. The uniform statement rests on the recursion.
