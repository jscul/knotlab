# Common Verbiage

These are guarded working definitions. A proof artifact may strengthen them
inside a frozen model, but may not weaken their required contact-first gates.

The single reference for the program's words is the glossary of the Intuitions
guide ([INTUITIONS.md](../INTUITIONS.md#glossary) in knotlab, written in the
workspace as `publication/knotlab/INTUITIONS.md`), kept with
`.codex/skills/common-verbiage/SKILL.md`. This page keeps the guarded
foundational definitions, and a word defined in both has one meaning. Since
2026-11-11 the program gives each word one meaning and each meaning one word,
and it does not name its own objects with words from a space of two or three
dimensions, since space is what it is trying to build: the glossary's table
"Words for space" gives the literature's name for each object, and its table
"One word, one meaning" the words earlier records used in two senses.

For growth studies, use the glossary entries Reading, Original input, Paying pair and Transfer. Say which distinction is introduced, retained or replaced, and use “holder step” for the established step between knots.

| Term | Working definition |
| --- | --- |
| Substrate | The declared objects, states, native laws, observations, restrictions, transports, and recodings available to a model. |
| Native formation | Construction by the substrate's declared objects and native operations, with the required witness internally available. It is stronger than describing, encoding, or recognizing an object. |
| Faithful external presentation | An analyst-facing structure that preserves a declared native object or relation without claiming to originate it. |
| Solution-only encoding | A representation preserving selected solutions or answers while making no claim to preserve native formation, intervention, recurrence, or contact structure. |
| Serialization | A finite record of an already specified object or witness. The ability to serialize a knot does not give the record-producing language a native knot mechanism. |
| Native continuation | A substrate operation or relation specifying which logical role or compatible state follows another. It is not physical time or motion unless separately constructed. |
| Recurrence witness | The substrate-native data and law showing that a continuation closes and can continue again. A host loop, drawing, or observer's periodic record is not such a witness. |
| Native recurrence | A nontrivial closed continuation structure that returns to the same logical role with the compatibility required to continue again. A drawn cycle or syntactic cycle is only a candidate. |
| Independent recurrences | Two native recurrences separately witnessed so that neither is merely a renamed, duplicated, or observer-partitioned presentation of the other. |
| Recurrence/topology mnemonic | “A recurrence is an atom of persistence; a complete logical knot is an atom of intrinsic relation” is explanatory shorthand only. A recurrence closes under its own native continuation and supplies no relative existence by itself. In a complete knot, the contact qua contact—not the independent recurrence witnesses—is jointly dependent on both recurrence roles and is lost when either role is erased. This does not weaken any contact gate. |
| Shared identity | The claim that both recurrences use one and the same substrate object or interface, not two objects with equal labels, values, or behavior. |
| Touch / touch point | Informal language for shared contact. It names identity-level common participation, not a point or meeting location in prior space. |
| Irreducible joint contact | One native relation involving both distinct recurrence roles and their one contact object such that the relation cannot be replaced by independent `A-k` and `B-k` attachments while preserving contact. Erasing either recurrence destroys the contact qua contact. |
| Common hub | A shared object `k` attached independently to `A` and `B`. Shared identity may hold, but this decomposable structure is not the one irreducibly joint touch between the loops. |
| Persistent contact | One identity-shared, irreducibly joint object/interface relation that participates in both recurrence laws and remains identifiable under every admitted recurrence, restriction, transport, and recoding. |
| Contact intervention | A source-bound typed native action used to probe an already formed contact or topology witness. In Proof 0052, disable and split actions carry an exact source, a typed `InterventionState` target, a native domain, and primitive support exactly equal to their writes; role erasure is separately role-local. An intervention may destroy a witness but does not originate one. |
| Primitive action support / observation dependency support | Primitive action support is the exact finite family of native fields an action writes. Observation dependency support is the exact family read by one native evaluator. They are distinct: a one-field local action may change a composite observation whose dependency support contains that field. |
| Native finite first variation | Proof 0052's record \((O(S),O(T),\mathsf{Changed}\mid\mathsf{Unchanged})\) for one formed source-bound action \(S\to T\), carrying the corresponding native inequality or equality witness. It is not subtraction, magnitude, a derivative, or a gradient. |
| Native mixed-variation square | Proof 0052's four-corner record for two same-source actions, including both terminal orders. Disjoint primitive supports commute only when both residual-action domains remain stable; overlap may form an explicit undefined-square obstruction. It is an action theorem, not a numeric second difference or second derivative. |
| Retained-support restriction / support-erasure obstruction | A Proof 0052 action commutes with native restriction only when its support, domain, and required source records survive. If restriction erases the support, no restricted action is formed; the result is an obstruction, never an inert variation. |
| Guarded logical-unknotting action contract | Proof 0054's frozen finite typed elementary-action alphabet with exact source, codomain, effect, positive native finite cost, recurrence/identity/contact preservation requirements, intermediate admissibility, and a declared target-predicate type. It is the contract needed before minimizing action costs; it is not itself an unknotting number. |
| Empty-sequence zero / `NoAdmittedSequence` | Empty-sequence cost zero is formed only when the declared target already holds at the source. `NoAdmittedSequence` is a complete finite certificate that none of the frozen admitted sequences reaches that target. The latter is not a numeric or rational infinity. |
| Two-sided essentiality | A paired intervention result: splitting, deleting, disabling, or independently varying the contact changes a declared native consequence of each recurrence separately. |
| First emergence | Formation of one persistent, identity-shared, two-sided-essential, irreducibly joint contact between two independently witnessed native recurrences, with contact lost when either recurrence is erased. This first intrinsic relational event is also the first atomic logical topology. |
| Logical knot | The complete package of the two recurrences, their persistent irreducibly joint essential contact, loop-erasure contact loss, and native coupling laws. The term is project-specific and does not assert a classical knot or link. Since 2026-10-19 the contact conditions are decided on allowed states by the knot test K1–K3; whether the loops are native recurrences is decided separately. |
| Knot test (K1–K3) | The canonical test, adopted on 2026-10-19, for a relation over the open distinctions of loops and one contact variable. Erasing a loop forgets it. K1 binding: the relation is constrained as a whole. K2 loss on erasure: forgetting any one variable, a loop or the contact, leaves the rest unconstrained. K3 coexistence: some state is allowed. In short, constrained as a whole and unconstrained in every part. Witnesses are quantified away, no executor supplies an input, and the verdict depends only on the allowed states. For two loops 34 relations pass, in five shapes from the atom `¬A ∨ ¬B ∨ c` to parity. No 2-CNF with witnesses passes. Three-literal clauses with named intermediates define every knot (`KNOT-FOUNDATION-20261019-001E-P001`). An earlier reading treated erasure as setting a presence variable to absent; it keeps only the atom (`KNOT-FOUNDATION-20261019-001A-P001`). Check with `tools/knotlab`. |
| Native knot-emergence rate | A guarded structural scaling profile for complete logical knots in registered, source-bound finite instances. Its primary datum is a certificate-independent atomic-knot census, and at a fixed external syntax budget `(V,C,L,H,N)` it is generally an attainable spectrum rather than a byte-extensional function, because native formation authority is not determined by formula bytes. Ratios or all-size laws require explicit presentation controls and proof. The term does not mean XOR count, graph incidence, witness multiplicity, transcript effort, runtime, minimal contact-distance magnitude, or a complexity-class result. |
| Emergence--complexity nonidentification theorem | The proved `JOINTNESS-COMPLEXITY-001Z-P001` result that native emergence authority and computational resource complexity are different typed properties at the declared interface. Native emergence is a source-bound formation judgment requiring retained complete-contact evidence; computational complexity quantifies resources for a frozen byte-extensional task and machine or proof model. A byte-identical registered/bare counterpair prevents ordinary byte-extensional tasks or resource functions from reflecting native authority, while read-twice and direct-scan controls show that a restricted-model lower bound is not an intrinsic emergence magnitude. The theorem does not forbid a future separately proved task-essential bridge and proves neither `P != NP` nor `P = NP`. |
| Entwined | A guarded informal description of two recurrences coupled through a proved shared contact. It does not mean linked, crossed, wound, or embedded in ambient space. |
| Atomic logical topology | The first nontrivial spatial structure: one complete logical knot in which each of two distinct native recurrences exists intrinsically relative to the other through their one genuine contact. It is premetric and does not presuppose an ambient topological space. |
| Loop-relative position | Information carried by proved contact: from the native context of one recurrence, another distinct recurrence exists relative to it through the same contact. For multiple loops, a relational profile records the complete contacts and native composition roles involving that loop. This is not an observer viewpoint or coordinate. |
| Indirect loop-relative position | Relative presence established by a proved native path through one or more intermediate recurrences and complete contacts. It does not create direct endpoint contact, a coordinate, numerical length, connectivity theorem, separation, or metric. |
| Logical topology | The contact-first family of intrinsic relative structures. It begins atomically with one complete logical knot and extends compositionally through coherent networks of complete contacts. It is not raw incidence, a quotient, a parity field, or automatically a classical topology. |
| Composed logical topology | A coherent same-substrate organization of at least two complete contacts under proved composition, restriction, transport, and recoding laws. It is downstream of atomic logical topology and upstream of native routes, reachability, separation, and possible metric enrichment. |
| Contact network | Complete contacts that coexist in one declared native substrate, preserve compatible endpoint identities without collapse, and compose by substrate-native laws persistent under admitted restrictions, transports, and recodings. A finite carrier may contain several disconnected qualified pieces, but their coexistence supplies no cross-piece route or connectedness. A larger common hub, observer-drawn graph, or externally imposed composition does not qualify. |
| Minimal contact-distance | The primitive qualitative or premetric distinction-in-relation realized only after the complete contact gate: two native recurrences, shared identity, two-sided essentiality, irreducible jointness, loop-erasure contact loss, and persistence. Then `A` remains `A`, `B` remains `B`, `A != B`, and the genuine touch relates them without collapse. It is one indivisible contact unit—the smallest available qualitative measure of relative existence—but has no independently supplied magnitude, direction, coordinate, path length, or metric axioms. |
| Intrinsic adjacency | The operational relation carried by the same genuine touch that realizes minimal contact-distance. Proof 0009 first forms this complete witness; Proof 0006 retains only a pre-jointness proxy-relation theorem. It is not an analyst-inserted edge or neighborhood. |
| Path | A substrate-native composition of proved minimal contact-distances/intrinsic adjacencies within a proved composed logical topology. A path in an analyst-supplied graph is not automatically native. |
| Native route | A typed substrate-formed carrier with source and target identities. An identity route contains no contact, an oriented direct route contains one complete contact, and a multi-contact route contains a native successor trace. Endpoint-matched concatenation is partial. Route orientation is distinct from bilateral atomic contact. |
| Directed reachability | `A` natively reaches `B` exactly when the declared substrate forms an admitted native route from `A` to `B` and internally closes the relevant route relation. Identity routes support reflexivity and native concatenation supports the transitivity available in a composition-complete carrier. Host graph closure has no formation authority. |
| Mutual-reachability component | An identity-preserving membership class formed when native reachability holds in both directions. Members remain distinct recurrence identities; the component is not automatically an external quotient or weakly connected component. |
| Native disconnection | A relation certified by a completed native route relation containing neither orientation between the selected identities or components. A missing drawn edge or failed search is insufficient. |
| Native separation | A declared role/contact intervention that meets every admitted native route state between selected recurrence sets, together with pre-intervention reachability and an internally completed post-intervention route relation proving absence. It is relational and nonnumeric. |
| Separation | Use `native separation` for the proved intervention-and-complete-route-absence structure. Broader topological, geometric, or quantitative separation notions require separate definitions and proofs. |
| Relative-information profile | A typed record of the contact, route-orientation, reachability, component, disconnection, intervention, or separator information available relative to one recurrence. The selected fields and their authority must be explicit; equal profiles need not determine equal native carriers. |
| Faithful relational signature | The smallest explicitly typed field family proved sufficient, within a declared carrier contract, to preserve and reflect that carrier up to admitted recoding. In the current finite contract it retains recurrence records, bilateral contact incidence, orientation, route successors, native operations, and composition completeness. It remains a faithful external presentation. |
| Faithful relational reconstruction | Preservation and reflection of a declared native carrier, up to admitted recoding, from an explicitly typed relational signature. Exact reconstruction of a presentation does not make the signature the native formation mechanism. |
| Derived neighborhood | A loop-relative family computed from proved contact, route, reachability, component, or intervention data. Its exact relation and authority must be named. A derived neighborhood does not originate adjacency or atomic topology. |
| Derived finite topology | A finite open-set structure proved from a selected loop-relative preorder or equivalence neighborhood. It is a faithful derived classical topology, not the first atomic logical topology, not composed logical topology, and not a native cut operation. |
| Finite native restriction | The carrier produced by a declared finite role-erasure or contact-disable intervention. Relative profiles and derived topology are recomputed on the target carrier; they are not generally obtained by intersecting the source presentation. |
| Combinatorial space | A nonmetric derived structure built only after the relevant native carrier or faithful relational signature supports proved neighborhood, finite-topology, separation, invariant, or refinement operations. Counts, ranks, coordinates, metrics, and continua remain separate constructions. |
| Contact-native logical program | A typed source or target object with declared input, initialization, internally represented state, native execution semantics, termination or productivity behavior, and typed output. Program formation and execution do not by themselves form a logical knot; every emergence claim still requires the complete contact gate in the target substrate. |
| Proof-carrying logical computation toolchain | The planned umbrella containing a target-language runner, independent trace and contact checker, source-to-target compiler, and their exact correspondence contracts. The parts have separate authority: execution can be studied without a compiler, while compilation correctness is stated only relative to the frozen runner semantics and checker. |
| Proof-carrying logical program runner | A planned executor for one frozen target language that loads typed input, preserves declared state identities, applies only registered native transition rules, returns typed output or a declared nonterminal outcome, and emits a trace for an independent checker. Running or accepting a target does not originate emergence. |
| Proof-carrying logical emergence compiler | A guarded name for a source-to-target translation that emits checkable lowering, program, and contact certificates and is proved to preserve and reflect exactly the claimed runner and contact-first semantics. The compiler does not confer emergence on an encoding: the target must natively form every claimed recurrence, contact, composition, and output witness. |
| Native execution step | One declared program-state transition or continuation in a proved operational semantics. It is not minimal contact-distance. A native finite step count requires the finite arithmetic interface, while route magnitude or distance-valued execution cost requires a separate downstream valuation or metric theorem. |
| Certified program minimum | A program proved smallest relative to one frozen source language, target, input domain, operational equivalence, and size or execution-cost measure. “Maximally minified” is informal shorthand only at that exact scope; shortest found, fewest clauses, or shortest source text is not a certificate. |
| Guarded logical unknotting number | For one declared substrate, admitted action family, preservation contract, target predicate, and native finite action-cost rule, the minimum certified cost of reaching the target from a formed logical knot or composed contact network, when such a minimum exists. Proof 0054's permissive direct deletion is a cost-one success, but it becomes value one only after a separate complete minimization/lower-bound proof. This is not classical knot-theoretic unknotting number, minimal contact-distance, path distance, runtime, or a complexity-class result. |
| Logical formation/repair number | The corresponding minimum certified cost of forming or restoring a declared complete contact or target network under one frozen action and preservation contract. It may support a guarded dual comparison with logical unknotting, but no equality or inverse law is presumed. |
| Learned logical-program candidate | A learner-produced object that parses in a frozen program grammar and is submitted to the independent execution, equivalence, compiler, restriction, recoding, and intervention checks promised by its task. Prediction accuracy or verifier acceptance does not show that the learner's latent mechanism is the same program or a logical knot. |
| Diagrammatic knot crossing | An over/under feature in a classical knot diagram or another supplied projection. It may motivate fixtures or presentation questions, but it is not shared contact identity, a complete logical knot, atomic topology, native composition, or a program operation. |
| Abstract crossover record | A typed local record over already formed atomic-knot or program occurrences, with explicit incident roles, order or orientation fields where available, and a formation or presentation authority tag. It is a candidate representation and cannot create a missing contact, composition law, path, embedding, or equivalence theorem. |
| Knot-local credit assignment | A scoped attribution of a declared output or objective change to registered atomic-knot occurrences, composition roles, or crossover fields through exact interventions or a proved reverse trace. It is distinct from saliency, contact formation, and a derivative or gradient. |
| Knot-local gradient | A derivative-derived local covector or its gradient representative associated with registered knot occurrences only after the parameter and scalar carriers, admitted variations, derivative, composition/chain rule, recoding behavior, and any required dual or inner-product structure are formed. Until then use `intervention relevance`, `finite difference`, or `reverse credit`. |
| Knot-structured learning implementation strategy | An optional family of learning techniques using static knot-structured records, incremental growth histories, knot-local interventions, reverse credit, or combinations of them. It must be compared with non-knot baselines and may be retained, revised, or retired. It is not the definition of learning, a contact-formation mechanism, or a required learner architecture. |
| General-intelligence promotion contract | A separately frozen operational standard for any artificial-general-intelligence claim, including novel task-family transfer, new-task acquisition, causal memory, program composition, tool or verifier use, robustness, resource accounting, and alternative narrow-system controls. Synthetic pattern learning or success on a fixed benchmark suite does not close it. |
| Native finite numeral | A zero/successor term formed by the declared finite-numeral operations and carried by a validated internal constructor trace. In the proved finite bridge, zero is witnessed on a valid recurrence-bearing zero-contact carrier; it is not an empty universe. |
| Native complete-contact cardinality | The native finite numeral formed by folding successor over every registered complete contact atom exactly once. Its numeral is invariant under contact enumeration and admitted recoding and is recomputed after native restriction. Host collection length, copied atoms, and observer counts have no formation authority. |
| Native addition | A closed operation on native finite numerals whose witness records the full finite successor-stage trace for the particular inputs. This certificate is not a general primitive-recursion operator. |
| Native multiplication | The conservative finite derivation extension generated by `Mul(a,0,0)` and by `Mul(a,S(b),q)` from a predecessor product `Mul(a,b,p)` plus a complete native-addition witness `Add(p,a,q)`. A formed rule source and the entire derivation are required; operation labels, host repeated addition, and product tables are insufficient. `MulSucc` has specialized accumulator reentry but supplies no general induction or primitive-recursion scheme. |
| `Sigma_36` arithmetic reduct | The exact native finite-numeral, addition, order, minimization, and multiplication language inherited through Proof 0036, with its declared rule sources and laws but no added predicate-family/application/substitution authority or caller-parametric recursor. Proof 0037's obstruction is relative to this reduct. |
| Metatheoretic structural induction | External proof reasoning over the finite constructor syntax. It can establish theorems about every supplied finite numeral term, but it is not a substrate object, predicate-evidence family, application rule, substitution law, or native induction authority. |
| Native induction authority | A declared substrate-native indexed predicate/evidence family with formed base and successor evidence, application to supplied native numerals, substitution, closure, restriction, and recoding laws. Proof 0037 shows that `Sigma_36` does not entail such authority; this does not forbid a conservative additional native extension. |
| Caller-parametric primitive recursor | A declared native rule source accepting admitted caller-supplied base and step families, producing a unique complete derivation whose returned values reenter the promised native interface, with substitution, restriction, and recoding laws. Fixed `Add`/`Mul` rules are recursion-shaped controls, not this general authority. |
| Same-reduct discriminator | Two expansions with the identical inherited reduct that disagree on a proposed added structure. Such a pair proves that the added structure is not entailed or uniquely selected by that reduct; it does not prove that no conservative extension can add it. |
| Additive-complement order | The proved finite numeral relation `a <= b` witnessed by a native complement `c` and a complete addition certificate `a + c = b`. It is numerical order on the numeral carrier, not order or magnitude assigned to minimal contact-distance. |
| Native finite minimum | A witness for a nonempty finite named family consisting of one minimum numeral, a lower-bound certificate against every candidate, and every candidate identity tied at the minimum. It forms no canonical selector among ties. |
| Standard finite-natural presentation | The faithful external map from a native unary numeral to its standard finite natural value. It preserves and reflects the proved finite numeral, addition, multiplication, order, comparison, and minimum structure but does not originate them. |
| Conservative exact-scalar rule extension | A separately registered source over the Proof 0036 finite arithmetic reduct whose fixed rules form targetwise-finite signed differences, integer operations, divmod and Euclidean-GCD traces, normalized positive-denominator rationals, and exact-division domain certificates. Forgetting the new sorts, rules, judgments, and operation names recovers the inherited reduct. Proof 0040 constructs one such extension; neither contact nor `Sigma_36` entails or uniquely selects it. |
| Native signed integer | A finite signed-difference term `D(a,b)` of formed native numerals, equipped with source-bound cross-addition setoid equality and normalized to exactly one zero, positive-magnitude, or negative-magnitude case. The raw term retains formation identity; the equality judgment does not form a quotient carrier or an internal all-`Z` object. |
| Native finite divmod and Euclidean-GCD traces | Fixed finite derivations that, for formed `n` and positive `d`, witness `n = d q + r` with `0 <= r < d`, then, for a formed operand pair not both zero, apply strictly decreasing Euclidean remainder steps to form the unique positive GCD. The undefined input `(0,0)` is rejected. They are proof certificates for particular finite operands, not host division or gcd and not caller-parametric primitive recursion. |
| Partial exact integer division | A proof-carrying domain decision for a formed integer dividend and nonzero formed integer divisor. A zero certified remainder forms and verifies the unique signed quotient; a positive remainder certifies that no exact quotient is formed. Zero divisors are rejected, and floor or truncating division is not promoted. |
| Native normalized rational | A targetwise-finite term formed from a native signed numerator and a strictly positive native denominator, reduced by finite GCD and exact-division witnesses to a positive-denominator coprime normal form. Native equality is a source-bound cross-product setoid judgment. The raw interface has no signed denominator, and the normal form is not a quotient carrier or an internal all-`Q` object. |
| Exact rational division | The formed normalized-rational operation that uses a proved nonzero rational divisor, forms its admissible reciprocal, multiplies, renormalizes, and carries a reconstruction equality. It is exact on that nonzero-divisor domain and supplies no rounding, finite precision, float, or real completion. |
| Standard integer/rational presentation | The faithful external maps from already formed native signed integers and normalized rationals to standard `Z` and reduced `Q` values. They preserve and reflect the proved equalities, normal forms, operations, and exact-division domains but supply no native source, term, equality, gcd, quotient, or carrier. |
| Externally unbounded finite schema | A metatheoretic or operational rule able to produce one native finite witness for each externally requested finite numeral or finite restriction. The request quantifier and family of outputs remain metatheoretic. Proof 0038 classifies the current zero/successor interface this way; it does not by itself form one internal carrier containing all naturals or satisfy an internal infinity axiom. |
| Externally indexed finite system | A metatheoretic or faithfully presented family of finite stages with declared external indices and compatible inclusion, restriction, or bonding maps. Projective or directed consistency is useful evidence about the stages, but without a native index/diagram source and a formed limit, colimit, union, or closure law the family is not one substrate object. |
| Exact intermediate unbounded object | One stable substrate-native object with a formation witness, native indexing of every finite stage, native inclusions or restrictions, coherence, transport/recoding action, and the exact global closure or universal property claimed. A host tuple, generator, registry, union, quotient, or externally indexed compatible family does not qualify. Proof 0038 finds no such object in the frozen finite-arithmetic interface; Proof 0044 later forms an exact unbounded native index at its typed free-initial-carrier scope, not a set, generic sequence space, or completion. |
| Internal natural-number carrier | A single declared native carrier object with a native element or typing judgment, zero, closed successor, successor injectivity and zero disjointness, induction or initiality, no-junk/no-confusion controls, finite-stage laws, recoding covariance, and a proved standard-natural comparison at the exact claimed scope. It is stronger than an externally unbounded finite schema or externally indexed finite system. Proof 0038 shows that the frozen `Sigma_36` interface did not form or select one. Proof 0044 later forms one typed initial index carrier \(I\) through a separately registered conservative free-algebra source; that new carrier is not omega-as-a-set and imports no set membership. |
| Native initial index | The Proof 0044 free-initial carrier \(I\) with native typing, \(0_I\), total \(S_I\), no-junk/no-confusion, initiality relative to explicitly registered same-source algebras, and a caller-parametric nondependent recursor/application satisfying beta, totality, functionality, substitution, uniqueness, and acyclic lineage. Earlier finite numerals embed and faithful `StdN` comparison preserves and reflects the formed structure. This authority comes from the new conservative source, not contact, `Sigma_36`, or Proof 0043. |
| Substrate actual infinity | Formation of one substrate-native infinite carrier or object with the exact closure, totality, and observation laws claimed, rather than indefinitely extendable finite requests. This is a mathematical formation status, not physical actuality. Proof 0038 left it unformed in the frozen finite interface; Proof 0044 forms it only at the typed native-initial-index scope. It supplies neither omega-as-a-set nor an internal all-`Z`, all-`Q`, or real carrier. |
| Internal omega-as-set object | A substrate-formed set-like object with native membership and the exact empty/successor/least-inductive-set or ordinal laws claimed. A natural-shaped carrier, infinite trace, projective infinity branch, externally supplied standard `N`, or externally unbounded family of finite ordinals is not omega-as-set. Proof 0039 proves that the conservative hereditarily finite layer contains no inductive set; a future infinite-set extension remains open. |
| Conservative finite-set rule extension | A separately registered native source adding fixed empty, adjunction, membership, subset, extensional-equality, pairing, union, rank, finite-ordinal, and finite-powerset rules to the inherited finite arithmetic carrier. Forgetting the added sorts, judgments, rules, and operation names recovers the inherited reduct. Proof 0039 constructs one such contact-provenant extension; it is new structure, not something entailed or uniquely selected by contact alone. |
| Native finite set | A pure hereditarily finite set term formed by the registered `SetEmpty` and `SetAdjoin` rules with a complete finite source-bound constructor trace. Raw derivation records retain formation identity; a host list, tuple, dictionary, `frozenset`, registry, derived open family, component, or quotient is not a native finite set. |
| Native finite membership | A complete source-bound decision over one formed finite adjunction trace, carrying a recursively smaller equality or inequality derivation for every inspected candidate and returning either a witnessed match or complete absence. It is ordinary finite set membership, not contact, adjacency, topology, emergence, or route reachability. |
| Native finite subset | A complete source-bound coverage judgment carrying one native membership decision for every element in a formed candidate set. It holds exactly when all those decisions hold. It is not a host inclusion test, contact containment, or topology inclusion. |
| Native extensional set equality | The proof-carrying finite-set judgment that two formed terms cover one another's members under native membership. It ignores insertion order and duplicate adjunction while leaving raw formation tokens and every recurrence/contact identity uncollapsed. It is not a host quotient. |
| Native finite powerset | The complete formed set of all and only the extensional subsets of one particular formed native finite set, carried by a recursive `PowerEmpty`/`PowerAdjoin` derivation with predecessor, exclude, include, and result-adjunction evidence. It supplies no internal infinite base, powerset of omega, numerical exponentiation, continuum, or global subset family. |
| Externally unbounded finite-ordinal schema | The targetwise rule forming one finite von Neumann ordinal for every externally supplied native finite numeral. Each output has a finite trace and rank; the request quantifier and family remain metatheoretic. It is not one set containing all finite ordinals and not omega. |
| Effective subset code | An intensional program or proof record intended to decide membership in an externally supplied infinite carrier. Distinct codes may define the same extension. Without a native carrier, totality proof, extensional equality, and subset-formation theorem, codes do not form an effective powerset. |
| Native bounded fixed-point format | For fixed formed native numerals \(M\geq S\geq2\), the carrier \(\operatorname{FX}(M,S)=\{k/S:-M\leq k\leq M\}\) with all \(2M+1\) coefficient cells, source-bound formation, local comparison, rounding, flags, terminal outcomes, and declared finite-cell operations. Proof 0041 generically forms this family by constructor and Proof 0040 divmod cases. It is not an exponent-bearing format, arbitrary precision, a real completion, or a continuum. |
| Format-local coefficient order | The narrow source-bound comparisons among a fixed format's signed coefficients, bound, quotient, and remainder witnesses needed to select rounding and overflow outcomes. It is not a total order on every Proof 0040 signed integer or rational and supplies no route magnitude or metric. |
| Native fixed-point rounding certificate | A complete witness that forms \(|z|S=dq+r\), compares \(2r\) with \(d\), decides the parity of \(q\), applies one of `toward-zero`, `toward-positive`, `toward-negative`, or `nearest-ties-even`, restores the sign, and compares the selected coefficient with \(M\). Proof 0041 fixes exact \(r=0\) inputs, proves directed error below \(1/S\), and proves nearest error at most \(1/(2S)\) with even midpoint selection. A host floor, remainder, parity test, fraction, or float is not formation authority. |
| Tininess-before-rounding / finite underflow flag | For exact input quantization, `tiny-before-rounding` means \(q=0\) with \(r>0\), `inexact` means \(r>0\), and `underflow` means their conjunction. Underflow is a flag on a finite result, not a zero-output predicate or exceptional value; it may accompany zero or a one-quantum result. Exact zero and exact \(1/S\) are not underflow. |
| Terminal fixed-point outcome | A result outside the finite-cell input type: positive overflow, negative overflow, signed `divide-by-zero` for a nonzero numerator, or invalid `0/0`. Proof 0041 gives these tags no arithmetic reentry or propagation authority and does not identify them with infinity or NaN. |
| Native exact scalar order | Proof 0042's equality-respecting decidable total-order judgment on already formed, same-source, targetwise-finite Proof 0040 signed-integer or normalized-rational terms. It carries source-bound comparison evidence and the declared ordered-integral-domain or ordered-field compatibility; standard `Z`/`Q` order is a faithful external presentation. It is not Proof 0041's format-local order, route valuation, minimal contact-distance magnitude, a metric, or one internal all-scalar carrier. |
| Native exact absolute value | The Proof 0042 source-bound scalar operation and witness satisfying nonnegativity, zero reflection, negation invariance, multiplicativity, the triangle inequality, and the least-bound characterization modulo native setoid equality. It is scalar algebra on formed terms, not spatial length, path distance, normed geometry, or observer magnitude. |
| Native fixed finite scalar family | One homogeneous, same-source, explicitly named finite list of already formed scalar occurrences with distinct occurrence identities and complete coverage. Equal-valued occurrences retain distinct identities. Each theorem is a specialized finite derivation for that named family, not a generic indexed family, sequence, recursion principle, or internal infinite carrier. |
| Native permutation-invariant finite sum | A complete Proof 0042 aggregation derivation for one native fixed finite scalar family whose result is preserved under witnessed permutations and pointwise native setoid-equal substitution. A host fold, list sum, infinite series, or rounded Proof 0041 aggregation is not formation authority. |
| Tie-complete finite extrema | The nonempty-family minimum and maximum certificates whose value has a bound and attainment witness and whose tie record contains every and only occurrence identity attaining that value. The result does not collapse tied identities or canonically select one of them; a selector requires separately registered asymmetric choice structure. |
| Native fixed finite scalar prefix | One complete Proof 0043 `PrefixEmpty`/`PrefixAdjoin` derivation of an ordered finite list of already formed, same-source normalized rationals. It retains fresh position identities, constructor order, source identity, and complete predecessor coverage, including when equal rational values occur at distinct positions. It is not Proof 0042's permutation-invariant family, a generic indexed family, or a native global sequence. |
| Finite truncation tower | The complete source-bound chain \(P_0\leftarrow\cdots\leftarrow P_m=P\) of all predecessors of one supplied native fixed finite scalar prefix, together with identity, one-step drop, finite composite, and coherence witnesses. It is a finite projective fragment, not an all-stage index or diagram, compatible global thread, projective limit, or completed object. |
| Finite tail-bound fragment | Complete native comparison evidence for a fixed finite roster of supplied positive tolerances and cutoffs inside one finite prefix, optionally including supplied candidate-limit windows and exact finite counterevidence. It has no application rule for arbitrary precision and no all-stage quantifier. It is not Cauchy evidence, a total modulus, global convergence, or global divergence. |
| Native cofinal dyadic precision family | The single Proof 0044 evaluator \(\varepsilon:I\to Q\) defined by \(\varepsilon(0_I)=1\) and \(\varepsilon(S_I i)=\varepsilon(i)/2\), using Proof 0040 exact division by formed rational \(2\). It is total, positive, strictly decreasing, and cofinal below every formed positive rational; the embedded denominator \(b\) witnesses \(2^{-b}<1/b\leq a/b\) for normalized positive \(a/b\). It is one specific global family, not a generic sequence space, arbitrary family code, Cauchy carrier, or completion. |
| Native rational-family code/application interface | Proof 0045's separately registered conservative source of finite, typed, strongly normalizing first-order primitive-recursive codes \(\Gamma,i:I\vdash e:Q\). Every formed code, same-source environment, and native index has a total functional application returning a same-source normalized rational, with capture-avoiding substitution, rational-result reentry, and declared recoding and qualified fresh-restriction laws. The interface is generic exactly over this declared code grammar. Code formation identity and alpha-equivalent syntax remain intensional, and native output equality is available only at a supplied environment and index. It is not an internal exponential \(Q^I\), all rational sequences, complete global extensional code equality, a quotient, Cauchy evidence, null-equivalence, completion, contact, topology, or distance. |
| Native global scalar sequence interface | A source-bound all-stage code-and-application interface over a declared family class, with total functional evaluation at every native index, global code identity and coherence, substitution/reentry, and declared recoding plus qualified restriction laws. Proof 0045 forms this interface exactly for its strongly normalizing rational-family code class. “Global” quantifies application over the formed index; it does not mean that the class is the full exponential \(Q^I\), contains all rational sequences, or has complete global extensional equality. An externally indexed family, host stream, arbitrarily extendable finite schema, collection of finite prefixes, or Proof 0044's one distinguished dyadic evaluator does not form it. |
| Proof-carrying fast-Cauchy name | Proof 0046's source-bound record consisting of a closed same-source Proof 0045 code \(c\) and a proof \(F\) that for every native \(p,m,n\), \(p\leq m,n\) implies \(|c(m)-c(n)|\leq\varepsilon(p)\). Its canonical dyadic-basis modulus is the identity \(p\mapsto p\). For each separately formed positive normalized rational \(\delta=a/b\), Proof 0044 cofinality supplies the targetwise modulus \(N_\delta\) with \(\varepsilon(N_\delta)<\delta\). This is total at the declared targetwise-rational interface but forms no internal function over an all-rational carrier. |
| Native null-equivalence | Proof 0046's proof-relevant relation on formed fast-Cauchy names. A witness `Null_\ell(c,d;E)` carries one formed same-source lag \(\ell:I\) and a universal proof that \(p+\ell\leq m,n\) implies \(|c(m)-d(n)|\leq\varepsilon(p)\). The relation is reflexive at lag \(0\), symmetric at the same lag, and transitive at lag \(S(\max(\ell_1,\ell_2))\) using both premises at precision \(S p\). It is built from global `Apply` traces, is invariant under rationally equal alternate evaluations and admitted maps, and does not make \(c(i)\) and \(d(i)\) pointwise equal. |
| Native Cauchy-name setoid | The Proof 0046 carrier of proof-carrying canonical fast-Cauchy names equipped with native null-equivalence. Faithful additive rational constants, congruent negation, delay with \(\operatorname{Shift}(c)\sim c\), and one-step-resampled addition \((c\boxplus d)(n)=c(Sn)+d(Sn)\) satisfy the additive abelian-group setoid laws. The frozen Proof 0046 source has no multiplication, order, quotient completed-value carrier, completeness, or `StdR`; Proof 0047 conservatively extends this name setoid as described separately below. |
| Native Cauchy modulus | A source-bound total map from every admitted positive precision to a native cutoff, together with the globally quantified late-pair bound and its equality, restriction, and recoding laws. A successful finite query, fixed finite roster, cofinal precision family, or Proof 0045 total code application alone is not such a modulus. Proof 0046 forms the identity dyadic-basis modulus and a targetwise total positive-rational modulus for every separately formed positive rational tolerance, without forming an internal all-\(Q_{>0}\) function object. |
| Native fast-name magnitude bound and fixed resampling | Proof 0047 assigns every formed fast name \(c\) the same-source bound \(B_c=|c(0_I)|+1\), with \(|c(n)|\leq B_c\) for every native \(n\). For any formed fixed lag \(r\), the resampled name \(c^{[r]}(n)=c(n+_Ir)\) is fast and null-equivalent to \(c\). This is scalar control inside the Cauchy-name source, not contact magnitude, route valuation, metric distance, topology, or emergence. |
| Native resampled Cauchy-name ring | Proof 0047's conservative extension of the Proof 0046 name setoid. For \(c,d\), a formed lag \(r_{cd}\) satisfying \((B_c+B_d)\varepsilon(r_{cd})\leq1\) defines \((c\otimes d)(n)=c(n+_Ir_{cd})d(n+_Ir_{cd})\). Fastness, null congruence, and the commutative-ring setoid laws are proved. This is algebra on proof-carrying names, not a quotient completed-value carrier, total ordered field, semantic effective completion, or full real completion. |
| Eventual-separation certificate | Proof 0047's proof-relevant witness \(\operatorname{Sep}(c;a,k)\) with \(0<a\) and \(k\preceq n\Rightarrow |c(n)|\geq a\). Reciprocal is formed only on this certified domain, using a sufficiently delayed reciprocal name. Mere failure of a null proof, or even semantic non-nullness without a supplied certificate, does not construct `Sep`. |
| Eventual-positivity certificate and witnessed strict order | A proof-relevant witness that a formed name stays above a positive rational margin after a formed cutoff. Proof 0047 defines strict comparison through such a witness for a difference name and proves rational density only inside witnessed strict intervals. It does not form a total, tight, decidable, or complete order and does not turn the ring name setoid into an ordered field. |
| Native uniformly coded `OuterFast` family | Proof 0048's admitted sequential input: a finite typed strongly normalizing two-index rational kernel \(K(a,n)\), a separate uniform source-bound eliminator proving every row canonical-fast, a total same-source monotone native outer modulus \(\mu:I\to I\), and the universal cross-tail law comparing every outer \(a,b\succeq\mu(p)\) and inner \(m,n\succeq p\). Outer family position, inner name position, and precision remain distinct. A host list, callback, total kernel without row-fastness, nonmonotone selector, or row-fast family without `OuterFast` does not qualify. |
| Semantic fast-name equality / `TailSame` | Proof 0048's semantic relation on formed canonical-fast names: \(c\equiv_{\mathrm{sem}}d\) when some constant native lag \(\ell\) makes \(p+\ell\preceq m,n\Rightarrow|c(m)-d(n)|\leq\varepsilon(p)\) true for every native \(p,m,n\). It is a setoid relation and is exactly equivalent, inside the local index/rational-name semantics, to `TailSame`: \(\forall p\exists N\forall m,n\succeq N\), the same bound holds. The ordinary same-`StdR`-limit reading is external calibration only. The relation is neither decidable nor completely enumerable by finite evidence and forms no native standard-real map or quotient. |
| Effective/computable completion | Proof 0048's semantic effective sequential completion at one exact scope. Native substitution forms \(D_{K,\mu}(n)=K(\mu(n),n)\) for every admitted uniformly coded `OuterFast` family and proves diagonal fastness, convergence, constant-family embedding, semantic ring congruence, independence from valid moduli and admitted row representatives, uniqueness, and admitted-map laws. This closes `MATH-001R` only for the declared countable family-code class. It is not a conventional carrier of all computable reals, arbitrary host families, a categorical completion, a completed-value quotient, a full fast-thread carrier, or a native `StdR` interface. |
| Full-thread formation authority | The authority needed to form global thread identities not exhausted by finite descriptions. Proof 0049 shows that Stage 0048's countable semantic code extent and the uncountable external `TailSame` quotient of all canonical-fast rational threads have the same old reduct and finite projections but different global extents. Head/tail/cons, coordinate extensionality, or finality restricted to registered/effective coalgebras does not select the larger carrier. A full dependent product, Set-final coalgebra, all-cones limit, or productive-infinite derivation source must be declared as fresh infinitary authority and then audited for its map class and conservativity. |
| Full real completion | The full Cauchy-thread real-completion target owned by `MATH-001S`: a native carrier of all admitted fast threads, including noncomputable ones, with null setoid or quotient, total ordered-field operations, rational embedding and density, completeness, admitted-map laws, and a standard-real comparison that proves representative coverage as well as faithful structure preservation/reflection. Proof 0048's finite declared syntax and semantic classes remain countable while Proof 0047's binary-thread family gives uncountably many pairwise non-null full fast threads; Proof 0049 proves that the former source does not entail the latter carrier. Proof 0050 terminally audits that obstruction and exposes no positive completion interface. Identical finite projections do not prove global coverage, and a faithful injection into `StdR` is not the theorem that every standard real has a native representative. Downstream consumers needing positive full completion remain blocked. |
| Native exponent-bearing finite format | Proof 0061's separately supplied bounded radix/exponent descriptor and finite tagged carrier of canonical normal/subnormal data, distinct signed zeros, finite infinity and quiet/signaling NaN tags, local comparison, one-final-quantization operations, propagation, and flags. Its locally frozen interchange code is bijective on the complete carrier and covariant under admitted source renaming. Infinity/NaN tags are not mathematical infinity or real values; familiar layouts or names do not establish IEEE conformance, and outside conformance requires `EVIDENCE-001`. |
| Native exact-rational route valuation | Proof 0051's separately registered assignment of one strictly positive same-source targetwise-finite normalized rational to every exact registered complete contact, followed by Proof 0042 fixed finite sums over distinct route-occurrence identities \((r,i,k_i)\). The same inherited carrier admits different valid assignments, so contact and topology do not select a canonical weight. Numerical rational one in the unit-weight example is assigned downstream; it is not the qualitative contact unit. |
| Directed minimum route value | For reachable ordered endpoints \(x,y\), Proof 0051 forms the complete finite family \(R_{xy}\) of terminal-first native routes with no repeated oriented contact state \((u,k,v)\), sums each route's distinct contact occurrences, and defines \(d_{\mathcal V}(x,y)=\min_{r\in R_{xy}}\sum_i w(k_i)\). The tie-complete minimum retains every minimizing route identity and selects none. Strict-positive reduction proves equality with the minimum over all native routes. This directed value is not yet a standard metric. |
| Native finite component metric | Let \(C\) be a declared finite mutually route-connected component. Require the native orientation record and successor policy on \(C\) to be reversal-closed and one contact to have the same weight in both orientations. Then Proof 0051's \(d_{\mathcal V}\), modulo native rational setoid equality, is nonnegative, is zero exactly on equal endpoints, is symmetric, and satisfies the triangle inequality by finite immediate-return cancellation. It is undefined across components, forms no rational infinity, is recomputed after restriction, and is noncanonical because the same inherited carrier admits distinct positive weight sources. |
| Native metric-resolving dimension | Proof 0053's least native finite cardinality of a landmark family whose exact Proof 0051 distance profiles separate every distinct pair in one formed finite component metric. Every tied minimal landmark family is retained. The value is relative to the admitted metric source and may change when the same contact topology receives a different valid weight source; it is not intrinsic contact dimension or manifold dimension. |
| Distance-profile chart candidate / landmark gauge | For one ordered resolving landmark family, Proof 0053 maps each component identity to its exact-rational distance tuple and forms an inverse only on that finite image. Reordering landmarks acts by explicit coordinate permutation. No canonical landmark family, order, chart, gauge, atlas, or continuum is selected. |
| Native finite contact history | Proof 0055's targetwise-finite `HistoryEmpty`/`HistorySnoc` derivation carrying distinct state occurrences, exact typed actions and domains, source-target joins, and a complete constructor trace. Constructor position is formation order only, not physical time or an additional intrinsic event order. |
| Declared finite possibility/event base | A complete finite roster of every history admitted by one supplied finite action policy and horizon. It supports occurrence-wise decisions but is not an automatically selected sample space, global process, measure, or law. |
| Finite history cylinder / Boolean event | A cylinder is the roster-relative event of histories with one native prefix. Proof 0055's separate conservative event source closes `Empty`, `Full`, `Cylinder`, `Complement`, `Union`, and `Intersection` on a declared finite base. Event membership supplies no mass, normalization, probability, stochasticity, or actuality. |
| Field-language authority classification | Proof 0056's exact classification of the frozen candidates `activation`, `flow`, `pressure`, `reverberation`, `reach`, and `influence`. Activation is a native contact-status observable; ordered-action flow, observation-dependency reach, and Changed/Unchanged influence are derived measurements; reverberation is an external finite presentation; pressure is rejected before scalar-density and response authority is formed. The classification originates no contact, scalar field, derivative, metric, probability, or physics. |
| Native atomic guarded unknotting minimum | Proof 0057's minimum native finite cost relative to one complete frozen atomic action-family roster, preservation contract, target predicate, and cost source. The theorem forms already-satisfied value zero, direct-disable value one, a separately assigned value two, and complete nonnumeric `NoAdmittedSequence`. The same atomic knot has values one and two under distinct valid cost sources, so topology selects no intrinsic value. This is not minimal contact-distance magnitude, route length, runtime, proof length, or a finite-network minimum. |
| Native finite-network guarded unknotting minimum | Proof 0059's minimum native finite action cost over one complete declared finite sequence family and one frozen target/postcondition contract. Selected-contact, selected-route, native-separation, and all-knot targets remain distinct; every tied minimizing sequence identity and every native success certificate is retained. A complete locked family yields nonnumeric `NoAdmittedSequence`. The value is not intrinsic topology, minimal contact-distance magnitude, path length, runtime, proof length, or complexity. |
| Common-contract logical-unknotting covariance and bounds | Proof 0062's preservation and inverse reflection of Proof 0059 minima, minimizing identities, ties, and native certificates under an admitted recoding, together with qualified restriction/recomputation, frozen disjoint-additivity and overlap-subadditivity controls, same-contract action-family monotonicity, and transportable required-action-block lower bounds. Every equality or inequality names one common substrate/action/preservation/target/cost contract. These are not universal classical unknotting laws, runtime bounds, or complexity lower bounds. |
| Native finite contact formation/repair minimum | Proof 0065's minimum cost over one complete finite family of separately registered typed enable actions that may restore retained disabled contact records. Every successful repair reruns the complete contact gate and retains all tied minimizers. An enable is an inverse to a disable only under an exact typed inverse certificate; asymmetric costs, bulk actions, fresh absent identities, and split identities obstruct intrinsic repair/destruction duality. The value forms no runner, compiler, learning, runtime, complexity, or physical conclusion. |
| Native finite exact-rational probability law | Proof 0058's supplied nonnegative normalized exact-rational weight family on one complete declared finite history/event base. It forms exact event mass, positive-domain conditioning, zero-mass obstruction, finite marginals, deterministic pushforwards, and admitted recoding reflection. Uniform and biased laws coexist on the same base, so the base does not select an intrinsic law. |
| Supplied finite intervention protocol | Proof 0058's separately typed protocol that retains histories compatible with one native cylinder action and renormalizes a supplied law. Its result may equal a conditional weight vector, but its authority and provenance are not conditioning. It is not an intrinsic causal law, stochastic dynamics, selected history, actuality, or physics. |
| Finite probability-law provenance | Proof 0060's authority classification for a formed finite law: caller-supplied, selected relative to a supplied finite candidate roster and action, generated from supplied factors, or externally learned. Common support and normalization do not select a law. Provenance, epistemic evidence, law selection, history selection, and actuality remain distinct. |
| Finite observational nonidentifiability | Proof 0060's exact condition that two distinct finite laws have equal pushforwards under one declared observation. A finer observation may distinguish the same laws, so identifiability is observation-family-relative. Equal pushforwards do not make the underlying laws equal and do not form stochastic dynamics or actuality. |
| Supplied finite contextual-operational obstruction | Proof 0063's exact four-context rational protocol whose compatible uniform marginals are no-signaling while its declared parity constraints have no deterministic global support assignment. The Bell-style value-four/local-bound-two comparison is finite rational arithmetic over one supplied table and all sixteen supplied local deterministic vertices. It is not an intrinsic law, quantum mechanics, Born rule, a physical Bell experiment, or actuality. |
| Activated finite probability interface ledger | Proof 0066's exact terminal audit of the Proof 0055 history/event, Proof 0058 supplied-mass, Proof 0060 provenance/nonidentifiability, and Proof 0063 contextual-obstruction endpoints. Possibility, mass, epistemic evidence, law selection, history selection, and actuality remain distinct. The ledger forms no projective global law, stochastic dynamics, selected history, quantum mechanics, or physical probability. |
| Mathematical reconstruction interface ledger | Proof 0064's exact routing from each downstream use to a proved child interface: finite arithmetic, hereditarily finite sets, targetwise-finite exact scalars, bounded finite formats, one typed initial index, declared rational-family codes, proof-carrying fast-Cauchy algebra, scoped semantic effective completion, or the negative full-thread boundary. The ledger is an audit, not one merged mathematical universe or a foundation for all mathematics. |
| Standard complexity encoding and cost firewall | Proof 0067's frozen uniform multitape-machine and resource conventions, canonical strict-CNF binary grammar, and exact polynomial two-way translation to an adversarial quadratic-padding presentation. Formula and supplied assignment witnesses are preserved and reflected; an exact local proof reference only presents already registered native evidence, and a bare decoder cannot create it. Standard input size/time/space and source-bound native structural evidence are different typed ledgers. Padding, clause arity, satisfiability, and one contact witness form no runtime lower bound, NP-completeness transfer, class separation, or `P != NP`. |
| Activated finite logical-unknotting interface ledger | Proof 0068's exact terminal audit of the activated Proof 0054 action contract, Proof 0057 atomic boundary, Proof 0059 network minima, Proof 0062 covariance/bounds, and Proof 0065 retained-contact repair endpoints. Every value remains qualified by one substrate/action/preservation/target/cost fingerprint. The unactivated proof-search branch and conditional runner/compiler/learning handoffs are not counted as formed. |
| Activated finite quantitative-geometry interface ledger | Proof 0069's exact terminal audit of Proof 0051 source-relative component metrics and Proof 0053 metric-relative resolving dimensions and finite-image charts. Scalar provenance, all ties, recoding, restriction recomputation, gauge covariance, and nonselection remain visible. The ledger forms no canonical metric, dimension, chart, spectrum, continuum, manifold, or physical geometry. |
| Strict-CNF task-semantics separation | Proof 0070's typed distinction among decision, caller-supplied witness verification, finite search output, exact finite witness counting, and source-bound registered native formation. A yes bit neither identifies a witness nor determines its count; SAT semantics do not create contact authority. Finite exhaustive controls are not generic solvers, runtime theorems, class results, or `P != NP`. |
| Finite logical-unknotting task handoff | Proof 0071's five exact finite interfaces: threshold decision, caller-supplied action-sequence verification, search with complete threshold-no-witness evidence, exact tie-complete optimization, and lower-bound-certificate checking. It is not a polynomial-verifier, NP, or generic-algorithm theorem. |
| Finite topology-preserving reduction calculus | Proof 0072's category of registered strict-CNF topology instances and total bijective variable recodings preserving and inverse-reflecting satisfaction, complete contact, hub controls, interventions, and native-cost fingerprints. It is not generic many-one reduction theory or NP transfer. |
| Native residual information | Proof 0073's `ceil(log2 r)` for the compression-minimal exact future-behavior quotient size `r` of one registered finite native evolution. Duplicate presentations do not inflate it, and Proof 0072 recodings preserve and reflect it. It is not contact magnitude, distance, raw trace size, or an unconditional complexity lower bound. |
| Conditional online configuration lower bound | Proof 0073's theorem that an online future-faithful deterministic machine needs one distinct fixed-I/O-head cut configuration per residual class. The resulting standard-space capacity inequality is `r <= Q Gamma^S (S+1)^(3k)`. The online/task-faithful premise is mandatory. |
| Activated finite contact-variation interface ledger | Proof 0074's terminal audit of finite variations, field-language classification, guarded unknotting, the finite task handoff, and Proof 0073's resource nonpromotion boundary. It forms no new operator, observable, invariant, or machine theorem. |
| Externally uniform targetwise-finite residual-family schema | Proof 0075's one finite descriptor algorithm generating arbitrarily indexed finite registered evolution members. It is unbounded as an external schema, not an internal infinite carrier. |
| Decision countertransfer | Proof 0075's exact result that unbounded full future-behavior residual information does not force resources for a coarser reachability decision that discards those distinctions. The invariant remains valid for online future-faithful simulation; no generic decision lower bound follows. |
| Task-indexed shared-suffix residual | Proof 0076's equivalence on actual valid encoded prefixes: two prefixes agree exactly when every shared completing suffix gives the same selected decision. Its information is task- and access-contract-relative, not native contact or serialization size. |
| Input-access boundary | Proof 0076's exact distinction between an \(n\)-bit deterministic one-pass/one-way lower bound and an \(O(\log n)\)-work-space two-pass reread algorithm on the same restricted language. Never omit the pass, cut, interaction, error, or input-head-motion contract. |
| Deterministic cut-crossing transcript | Proof 0077's ordered record of the finite configurations in which one deterministic computation crosses the declared prefix/suffix cut. At most \(r\) crossings and \(C\) crossing configurations permit at most \((C+1)^r\) transcripts. It is access-contract data, not contact, topology, or primitive distance. |
| Space-crossing tradeoff | Proof 0077's exact equality-family consequence \((C+1)^r\ge 2^n\), or \(r\lceil\log_2(C+1)\rceil\ge n\), under the frozen deterministic bounded-crossing contract. Never shorten this to an unrestricted space lower bound. |
| Unbounded-crossing obstruction | Proof 0077's \(n\)-pass \(O(\log n)\)-work-space control on the same equality family. It identifies unbounded crossing count as the first failed quantifier for crossing-independent space transfer; it is not a generic upper bound or class theorem. |
| Concrete barrier/model-translation audit | Proof 0078's quantifier-by-quantifier classification of the Proof 0077 route under recoding, padding, exact compression, bounded error, nonuniform control, unrestricted access, and task coarsening. It is an audit of one route, not a generic barrier theorem. |
| Public-coin parity-fingerprint control | Proof 0078's bounded-error equality protocol: \(t\) public masks, \(t\) communicated parity bits, perfect acceptance on equal inputs, and false-accept probability exactly \(2^{-t}\) on unequal inputs. XOR is only Boolean parity here; the control forms no contact or topology. |
| Uncharged nonuniform-control obstruction | Proof 0078's length-specific finite-control family retaining \(2^n\) prefixes with zero work cells when its varying state capacity is omitted. It shows that uniform finite control or \(Q_n\) must remain charged; it is not an advice-based hardness theorem. |
| Not formed, not escaped | The required classification when a named barrier interface—such as all-oracle preservation, a large/constructive/useful circuit property, or an algebraic-extension interface—is absent. Absence supplies no evidence that the barrier was overcome. |
| Adaptive task-query residual | Proof 0079's exact residual decision map of a partial observation on essential input coordinates, quotienting duplicate maps. It measures input acquisition under adaptive queries, not internal computation after the input is known. |
| Adaptive input-information ceiling | Proof 0079's universal bounds \(D(f)\le e\), \(r(f)\le3^e\), and \(\lceil\log_2r(f)\rceil\le\lceil e\log_2 3\rceil\) for \(e\) essential binary coordinates. It is a no-go for superlinear lower bounds from input-context information alone. |
| Hardness-authority boundary | Proof 0079's current-workspace audit that no local proof forms a generic NP-hardness reduction and no external admission is active. It is a formation-status statement, not a denial of standard complexity theorems. |
| All-implementation resource spectrum | Proof 0080's external class of every correct uniform implementation of one fixed task, with transitions, work cells, reachable configurations, description/control, recomputation, memoization, certificate reads, randomness, and nonuniform control all charged. The carrier selects no algorithm but is not by itself a scalar or lower bound. |
| Aggregation representation boundary | Proof 0080's classification: member selection is implementation-relative, global infimum is the selected standard optimal resource by definition, supremum is unbounded under uniform task-preserving delay, expectation needs an external machine measure, and a Pareto spectrum is nonscalar without an objective. |
| Uniform delay obstruction | The task-preserving construction that adds any finite number of transitions before simulating a correct machine. It makes the all-implementation transition supremum unbounded even for a constant task; it is not a lower-bound theorem. |
| Non-tautological resource bridge | A separately proved simulation or adversary theorem connecting an independently formed task property to a declared standard resource with explicit quantifiers and overhead. Defining the property as minimum runtime, shortest program, minimum proof, or optimal search does not qualify. |
| Targetwise-finite prime source | Proof 0081's conservative rule source that, for each separately supplied formed finite numeral, constructs complete divmod-backed divisibility/nondivisibility evidence, complete proper-divisor prime/composite decisions, and bounded prime-power searches. It is not an internal all-primes carrier, prime sequence, or unique-factorization theorem. |
| Complete finite prime restriction | The bound-qualified family of all Proof 0081 prime decisions on \(0,\ldots,N\), retaining every decision and source identity. A displayed finite roster is faithful calibration only and does not form a global prime catalog. |
| Logarithmic-weight nonselection boundary | Proof 0081's same-reduct result that the inherited signature has no logarithm or adequate real/complex scalar carrier, while distinct rational prime-power weight expansions satisfy every currently formed weak law. It is non-entailment of standard logarithmic weights, not impossibility of every conservative extension or a claim about irrationality/transcendence. |
| Toolchain authority contract | Proof 0082's conservative typed universe of program, target, state, trace, output, certificate, checker, map, encoding, serialization, host, and observer artifacts with exact producer, consumer, and evidence authority. It is a shared interface, not a runner or compiler. |
| Byte-erasure noncollapse | Proof 0082's exact result that forgetting an artifact's kind, source, producer, parents, witness, and authority down to payload bytes is many-to-one. Equal bytes therefore do not entail equal artifact identity, formation, or authority. |
| Independent checker | A checker specification frozen by the checker role before producer certificates, with exact accepted claims, parents, and rejection behavior. Its verdict validates retained proof or formation evidence and does not originate the evidence it checks. |
| Preservation/reflection strength | The exact declared direction of a correspondence. Preservation carries named source properties forward; reflection requires a separately proved inverse direction. Neither direction follows from common bytes or matching outputs. |
| Native target loading | Proof 0083's source-bound relation that accepts a Proof 0082 formed target only with exact target kind, native formation witness, contract, ordered dependencies, source identity, and typed signature. Parser or deserializer success alone is not loading. |
| Native state-occurrence identity | Proof 0083's registered package of target load, typed input, source, state chain, occurrence, and identity token. Equal store values or host object identity do not recover it. |
| Output-channel descriptor | A formed declaration of which typed native output a future execution may produce. Proof 0083 forms the channel with no output value; a readout presentation does not fill it. |
| Parser/loading noncollapse | The exact Proof 0083 control in which a byte-identical serialized record parses successfully but cannot load because it lacks target kind and retained native formation authority. |
| Finite native execution kernel | Proof 0084's separately registered five-opcode source with target-owned program counter, source-bound successor steps, exact state joins, internal branching, terminal/productive outcomes, and typed output. It is finite operational structure, not a universal machine or physical process. |
| Native step witness | A Proof 0084 record retaining one formed program instruction, source and chain identity, distinct before/after occurrences, the exact join, branch decision where applicable, produced output where applicable, and internal observation. A host update or replayed record is not such a witness. |
| Productive outcome | Proof 0084's formed nonterminal status carrying produced output and a declared resume counter. It is not a theorem of infinite execution, liveness, fairness, or arbitrary recursion. |
| Capability-relative opcode set-minimality | Proof 0084's deletion result: each of five opcodes owns one of five frozen capabilities, so deleting it loses that capability. It is not a certified minimum over all instruction sets, languages, encodings, equivalences, or costs. |
| Proof-carrying execution trace | Proof 0085's one typed finite artifact retaining the program, load, source, state chain, initial/final states, ordered native step witnesses, exact joins, branches, outcome, produced outputs, and preexisting target-contact witness. Individual steps or a replayed host log are not this artifact. |
| Independently frozen trace checker | Proof 0085's checker-owned specification fixed before trace issuance, which authenticates native step witnesses and separately re-derives the five frozen transitions. Producer self-replay or a checker frozen after issuance is not independent checking. |
| First-invalid-step localization | A Proof 0085 rejection verdict naming the earliest zero-based step at which formation, identity, join, or transition semantics fails, or index `n` for a final outcome-boundary failure after `n` valid supplied steps. It is not fault diagnosis for arbitrary programs or machines. |
| Trace certificate units | Proof 0085's exact artifact-field accounting `12 + 6n + 2b + 3o` for a supplied finite trace. It is bounded by `12 + 11n`, but it is not minimal contact-distance, path length, standard machine time/space, bit complexity, or an asymptotic optimality theorem. |
| Native return artifact | Proof 0086's single-use typed record formed only from an independently accepted productive trace and retaining the exact trace, checker verdict, produced output, source, load, program, state chain, final occurrence, call nonce, type, and value. An equal copy, readout, memo, observer value, or host return is not this artifact. |
| Causal return handoff | Proof 0086's source-bound relation consuming one exact native return as a later caller input while retaining distinct caller/callee identities and one call nonce. A dataflow edge, function call, copied value, or replay does not supply this authority. |
| Bounded native reentry | Proof 0086's one-use checked call/carry/return composition in which a returned artifact enters one later formed execution and changes its branch or output. It is not recurrence, a call stack, primitive recursion, liveness, arbitrary iteration, or unbounded storage. |
| Stateful two-execution composition | Proof 0086's exact causal chain from checked productive callee trace through checker verdict, native return, handoff, and return-derived input to one checked caller trace. The two source and state-chain identities remain distinct. |
| Canonical tagged runner interpreter | Proof 0087's one declared uniform finite-description external interpreter for the frozen five-opcode runner. It charges parsing, fetch/decode, argument reads, execution, output-bit writes, commit, work cells, certificates, and bounded reentry. It is a selected faithful presentation, not a universal machine or native formation source. |
| Native-to-standard simulation segment | Proof 0087's delimited standard transition block for one exact native step, retaining the step identifier, opcode, before/after occurrences, program counters, state values, outputs, and status. The whole segment reflects one step; its administrative transitions do not individually equal native steps. |
| Selected-interpreter resource ledger | Proof 0087's exact machine-relative record of transition time, occupied work cells, description, input/output representation, certificate bits/checking, and return/handoff overhead for a supplied finite checked execution. It is not intrinsic execution magnitude, standard optimality, or an unrestricted lower bound. |
| Representation-relative runner cost boundary | Proof 0087's result that a fixed interpreter admits exact native-to-standard formulas, while equal native counts may have unequal time and padding or uniform delay changes standard resources without changing the native trace. Proof 0080's infimum, supremum, expectation, and Pareto obstruction remains. |
| Standard universal runner interpreter | Proof 0088's exact external `UDTM-v1`: one fixed finite-description uniform interpreter for canonical finite deterministic multitape descriptions with finitely supported tapes, exact target-step interpretation, halt/output laws, and explicit selected standard-resource bounds. It is standard presentation authority, not a native runner or formation source. |
| Native runner configuration/storage carrier | Proof 0090's separately formed runner result interface containing one source-bound carrier of arbitrarily large finite-support configurations, signed positions over the Proof 0044 index, canonical indexed storage read/write/update, storage-local head moves, and configuration identity. Closure under these storage-local operations is not closure under a total runner transition. A natural-valued serialization, host tape, externally unbounded family of bounded carriers, or Proof 0044 index alone is not this carrier. |
| Unbounded finite-support storage | A single formed storage carrier in which each individual normal form has finite nonblank support, while recursively formed members defeat every proposed carrier-wide finite support or span bound. It is not one infinite-support tape, a full index function space, an infinite powerset, or an externally indexed roster of bounded storage types. |
| Native total target-step application | Proof 0091's separately registered deterministic application from one formed same-source target program and configuration to exactly one typed result. Formed control and the current storage symbol select one instruction; a terminal control returns halt and a nonterminal missing key returns blocked. A host update, replayed trace, or standard-machine transition does not supply this application. |
| Native finite execution prefix | Proof 0091's Proof 0044-indexed total functional result retaining the requested index, exact object-identical step joins, reached configuration, ordered outputs, and any early halt or blocked outcome. It is a native finite construction, not one infinite execution stream or divergence witness. |
| Finite-prefix/infinitary execution boundary | The Proof 0091 boundary at which a continuing prefix forms for every formed finite index, while no coinductive carrier, stream destructor, native divergence judgment, infinite-productivity witness, fairness law, or full scheduler forms. A host loop or the family of all finite observations cannot cross this boundary. |
| Direct standard/native finite bridge | Proof 0092's exact bidirectional configuration, one-step, finite-prefix, halt, blocked, output, and selected-resource relation for the declared uniform one-tape `UDTM-v1` fragment with at most one output bit per target step. It is not coverage of the full multitape target class or a divergence theorem. |
| Native halt observation | The Proof 0092 distinction between a standard target entering a halting configuration after its last target step and the subsequent Proof 0091 native application returning typed `halt`. The observation is not an additional standard target transition. |
| Finite multitape macro-configuration bridge | Proof 0093's separately registered full finite bridge: coordinate-aligned compound columns encode every standard tape and head in one Proof 0090 store; finite scan/apply/resolve/trim/output phases preserve an explicit invariant; exact macro boundaries decode uniquely; and each whole finite nonempty native block preserves and reflects one standard target step. A host serialization, supplied tape tuple, finite fixture, or appeal to a classical simulation theorem is not this bridge. |
| Macro boundary | A Proof 0093 canonical native configuration with exactly one origin marker, one head per standard tape, no temporary move intents, the minimal active hull bracketed by sentinels, boundary control carrying the standard state, and an exact decoder. A transient phase state or arbitrary native configuration is not a macro boundary. |
| Bounded source-language authority | Proof 0094's separately registered finite `word`/`bool` language with typed expressions, finite store, sequencing, data-dependent branching, ordered output, and independently defined small-step and big-step semantics. It is not a target-opcode renaming, serialized target, formed lowering, compiler, unbounded language, or contact source. |
| Source structural termination | Proof 0094's strictly decreasing command-size-plus-continuation measure for its loop-free bounded source. It proves termination only for that syntax and is not a runner divergence result, general recursion theorem, complexity bound, or universality theorem. |
| Lowering-authority boundary | The Proof 0094 separation at which source syntax and source semantics are formed and frozen while target construction, lowering judgments, compiler certificates, independent checking, target execution, and compiler correctness remain distinct future authorities. Byte equality, copying, serialization, or observer interpretation cannot cross this boundary. |
| Positive-offset target invariant | Proof 0095's theorem for the Proof 0084 one-natural-field kernel: aligned positive inputs follow the same control/status trace, retain their fixed counter difference, and emit aligned values with that difference. It is target-relative, not a source semantics, intrinsic metric, runtime lower bound, or theorem about stronger targets. |
| Coherent word representation | One fixed faithful representation of a source word type used consistently for target input, state, and output. A program-dependent decoder that computes source semantics is solution-only interpretation, not a coherent target representation. |
| Monotone one-counter modular obstruction | Proof 0095's exact no-go: no coherent faithful `Z/8Z` representation in the Proof 0084 kernel can realize cyclic successor. With no zero code, one cycle gives `e(0)=e(0)+8c`; with `e(z)=0`, its positive predecessor gives `e(z)>0`. The result does not rule out a separately formed finite-word target or the stronger Proof 0090/0091 target. |
| Native finite-word capability layer | Proof 0096's separately registered fixed `W0` through `W7` and `B0`,`B1` representation, typed role layout, and finite Proof 0091 routine library for constants, reads, copies, reset, modular addition, predicates, assignments, branch control, and output. A tape alphabet, lookup table, or decoder alone is not this layer. |
| Value-indexed native continuation | Proof 0097's finite target-control interface through which a compiled word expression selects one of eight result continuations and a Boolean expression one of two. It is native finite control, not a host return value, observer state, stack, contact, topology, or path. |
| Structural proof-carrying lowering | Proof 0097's source-syntax recursion that forms a source-program-specific Proof 0091 target and local acyclic certificates for all thirteen Proof 0094 constructors without enumerating inputs, running source semantics during lowering, or accepting a supplied trace. It is target formation, not yet correctness by itself. |
| Well-formed terminal-reaching compiler reflection | Proof 0098's reverse correspondence from the unique terminating execution of a compiled, well-formed, source-related target configuration to the source terminal store and output. It is not arbitrary target-state equivalence, ill-typed-state reflection, divergence correspondence, or universality. |
| Directional CPS code-size boundary | Proof 0098's exact separation for the present compiler: right-nested addition has `R_(n+1)=11+8R_n`, left-nested addition has `L_(n+1)=L_n+88`, while either runtime expression path has `n+1` steps. It is generated program size, not runtime time, runtime storage, contact distance, topology, metric, or a class lower bound. |
| Program-specific native temporary source | Proof 0099's conservative target extension assigning one initialized, distinct, negative-coordinate native word cell to every syntactic `AddMod` occurrence, with explicit lifetime, nonaliasing, frame, map, and cost data. A host pointer, hash-cons table, serialized DAG, or shared label is not this source, and temporary identity is not contact. |
| Native continuation-sharing code-size boundary | Proof 0099's exact replacement of Proof 0098's directional specialization on the two nested addition families: both have `S_0=11` and `S_n=315n-77` for `n>=1`, certificates `K_n=2n+1`, and runtime expression cost `T_n=5n`. The result uses one program-specific native temporary per addition, so runtime storage is program-relative rather than fixed. It is not a class bound, topology, distance, or physical resource claim. |
| Native affine unit relocation | Proof 0100's capture-avoiding translation of one finite compiled unit's complete local coordinate interval by `delta_B=max(domain_A)-min(domain_B)+1`, together with injective unit-qualified control and certificate identities and covariance of every local instruction and dependency. A host dictionary rename, string prefix alone, serialized rewrite, or observer map is not the formed relocation. |
| Whole-unit formation certificate envelope | Proof 0100's exact binding shared by a relocated unit's certificates to that formed source-program identity and formed target identity. It is required because a changed literal can alter target instructions while inherited raw constructor-shape certificate records remain equal. The envelope gives safe unit-granular reuse/invalidation; it does not claim minimal sub-unit dependency analysis. |
| Proof-carrying native linker | Proof 0100's separately registered finite target construction combining disjoint relocated compiled units with one typed single-use native returned-word handoff, a composed certificate root, exact noninterference/correctness, and separate formation/runtime/storage ledgers. Concatenated records, cached outputs, source recompilation during linking, or stitched traces are not native linking. |
| Universality first-formation obstruction | Proof 0088's theorem that the standard-to-native universal simulation has no formed codomain because the native runner configuration/storage carrier is absent. Scheduler, divergence, output, and resource-preservation gates are downstream. The obstruction closes the selected route without proving that no future conservative source can form the carrier. |
| Activated runner interface ledger | Proof 0089's terminal audit table assigning loading/state identity, finite execution, independent finite checking, one-use reentry, selected standard resources, and the universality formation obstruction to Proofs 0083 through 0088 respectively. The ledger reconciles authority and scope; it adds no operational source. |
| Extended/path/metric distance | Any downstream comparison, magnitude, path length, separation value, coordinate, gauge, norm, or metric structure constructed from proved contact-supported paths or separation. Proof 0051 first forms it as an exact-rational metric on qualified finite symmetric components. It remains distinct from the primitive minimal contact-distance represented by one touch and from any global disconnected-carrier metric, continuum metric, or physical length. |
| Distance (unqualified) | Avoid when the scope is ambiguous. Say `minimal contact-distance` for one genuine touch and `extended/path/metric distance` for downstream quantitative or comparative structure. |
| XOR | The Boolean parity/equality-difference operation. Applied to values fixed elsewhere it is a classifier and forms no contact. A parity relation among open distinctions that passes K1–K3 is a parity knot, the knot that hides the most (one bit). An XOR value is never a magnitude, coordinate, or metric, so it supplies no extended/path/metric distance. |
| Quotient | An identification of objects under a declared equivalence. It may be useful mathematics, but it is not foundational topology without a separate contact-first construction. |
| Observer | A declared readout or interaction interface that distinguishes some substrate states and may identify others. An observer does not create the native structure it reads. |
| Projection | A declared map from a source state or history to a coarser representation. Stability or usefulness of a projection does not make it first emergence. |
| Fiber | The source states mapped to one projected value. A fiber is a representation class, not a contact or shared-identity witness. |
| Representation | A mapping that preserves declared information about another structure. Its soundness, coverage, and reflection properties must be named. |
| Task-relative logical statistic | A declared map (S) from formed mechanisms or states to retained codes, paired with a decoder for one frozen context family, behavior interface, and loss. It may be deterministic and need not be probabilistic or learned. It is a downstream representation, not native formation or first emergence. |
| Behavioral equivalence | For a declared behavior map (B) and context family (C), the relation (m\sim_C m') holding exactly when (B(m,c)=B(m',c)) for every (c\in C). Changing the task, observer, or context family may change the equivalence classes. |
| Exact / uniform / distributional task sufficiency | Exact sufficiency recovers every declared task behavior; uniform ε-sufficiency bounds declared loss for every context; distributional sufficiency bounds expected or high-probability loss under an explicitly supplied or separately formed branch-internal law. These are different contracts and must not be interchanged. |
| Mechanism discrepancy | A declared loss comparison between two mechanisms through their task behaviors. Worst-case discrepancy maximizes over all declared contexts; supplied-law statistical discrepancy averages under one declared law. Neither quantity recovers the generating mechanism unless a separate identifiability theorem proves it. |
| Synthesis--execution boundary | The distinction between finding or learning a task statistic, storing its code, answering a query from it, and verifying its sufficiency. A minimum representation size or cheap decoder does not imply a cheap synthesis or certification algorithm. |
| Task-resource ledger | The typed vector containing synthesis time, sample complexity, representation bits, query time, verification time, and task loss or regret. Unless a workload supplies an aggregation, compare ledgers by Pareto order rather than calling one scalar resource intrinsically optimal. |
| Proxy observable | A quantity computed from a presentation or partial witness and used to compare candidates. It has no native contact, topology, geometry, probability, or physical authority without a construction theorem. |
| Restriction | A declared operation selecting a smaller carrier, window, or witness while specifying which native laws survive. |
| Transport | A declared map carrying objects, operations, or witnesses between compatible carriers. |
| Recoding | A semantics-preserving change of presentation within an admitted class. |
| Recoding covariance | Preservation or transport of a witness under the declared semantics-preserving recodings. |
| Task congruence | The property that states identified by a representation remain identified under every operation relevant to a declared task. It is a representation condition, not foundational emergence. |
| Dynamic closure | The property that a projected state has a well-defined update independent of the hidden source representative. It does not supply a native source dynamics. |
| Semantic compression | Removal of distinctions irrelevant to a declared observer or task while preserving the specified behavior. Compression is not formation. |
| Operational equivalence | Indistinguishability under a declared family of preparations, operations, interventions, and observations. It is relative to that interface. |
| Full abstraction | Both preservation and reflection of a declared operational equivalence between source and target representations. Universal encodability alone is insufficient. |
| Finite observation | Information available in a declared finite window, restriction, precision, or transcript. It does not by itself determine a global object. |
| Projective consistency | Compatibility of finite-window objects or laws under restriction, so each smaller object is the declared image of every larger compatible one. It is a prerequisite, not by itself a global-existence theorem. |
| Admissible base | Declared primitives, native rules, semantics, admitted maps, and at least one nontrivial coherence witness relative to those semantics. In the protected modal-plurality interpretation, “all possible bases” means all coherent admissible bases, not arbitrary inconsistent combinations. Outside this page and the foundation, write it in full: in the Intuitions guide a bare base is a knot pattern that allows at least one state, the owner's “base reality” (2026-11-11), and such a base, once its semantics and admitted maps are declared, is an admissible base. |
| Contact-capable base | An admissible base with at least one complete-contact witness satisfying recurrence, shared identity, two-sided essentiality, irreducible jointness, loop-erasure contact loss, and persistence. Contact capability does not by itself form a world. |
| World-generating base | An admissible base that forms persistent composed structure plus a declared branch-state type and native update, transition, or history-construction law with a nontrivial evolution witness, closure and composition in its claimed domain, and persistence under admitted maps. Formation order is not physical time. It requires evidence beyond one complete contact or a static representation. |
| Mathematical-only base | An admissible base for which an obstruction to world generation has been established in the declared semantics. Without either a world-generation witness or such an obstruction, classify its capacity as unclassified. |
| World branch | One coherent law-and-history evolution formed within a world-generating admissible base. Under the protected interpretation, every coherently admitted branch of a co-real admissible base is co-real. Branches from different admissible bases need not share a space, time, contact relation, dimension, or containing world. |
| Physics-supporting branch | A world branch with typed laws, observables, units, and measurement interfaces. The label does not identify those laws with ours. |
| Our-observation-compatible branch | A physics-supporting branch with an admitted empirical bridge to our records. Compatibility narrows self-location; it does not establish exclusive or globally selected reality. |
| Life-pattern-capable branch | A lateral frontier-only branch classification for a demonstrated persistent propagating pattern. It requires suitable branch dynamics but does not imply compatibility with our observations. It is an exploratory structural example, not a biology, consciousness, or empirical-life claim. |
| Modal totality | The open-ended interpretive schema ranging over all coherent admissible bases and their coherently admitted world branches, without restriction to a fixed finite roster. It is not a formed native set, carrier, world, global ensemble, cardinality result, or infinity theorem. |
| Co-reality | The protected interpretive standing of every coherent admissible base. Co-reality is non-temporal: it is not physical simultaneity and does not imply a shared container or cross-base contact. |
| Branch-relative self-location | The restriction of an observer's equivalence class of compatible branches by admitted records. Observation neither creates the compatible branches nor globally selects one of them. |
| Global selector | A rule over the modal totality that privileges one admissible base or branch as uniquely real. The protected interpretation denies such a selector while permitting branch-internal laws, selectors, and measures. Mathematical nonselection alone does not prove that interpretive denial. |
| Branch-internal measure | A typed probability or other measure formed inside one declared branch. It need not, and without separate authority must not, extend to a measure over the modal totality. |
| Support | The states or histories permitted by a law or constraint. Support does not specify probability mass or actuality. |
| Probability measure | A normalized law assigning mass to declared events. Existence of a measure does not establish its native source, uniqueness, or actuality. |
| Actuality | A claim that one state or history occurs, rather than merely being permitted, represented, weighted, selected in a model, or observed through an interface. |
| Branch-relative actuality | A typed claim that a state, history, or continuation occurs inside one declared world branch. It may be governed by branch-local laws or selectors, but it neither globally selects that branch nor revokes the co-reality of other coherent branches. |
| Law provenance | The classification of a law as native, supplied, symmetry-selected, factor-generated, learned, nonunique, or obstructed. |
| Ambient structure | Any graph, coordinate system, metric, topology, drawing plane, clock, or simulator organization supplied by the analyst rather than constructed in the substrate. |
| Candidate | An object satisfying some visible features but not all required gates. Candidate status is not evidence of formation. |

## Usage rules

1. Never use `loop` without naming the substrate and recurrence witness.
2. Never use `shared` when only equality or synchronization has been shown.
3. Never infer one touch from a common hub. Require irreducible jointness and
   loss of contact when either recurrence is erased.
4. Never use `emergence` for a projection, classifier, quotient, or reusable
   output unless the text explicitly qualifies a different nonfoundational
   sense.
5. Reserve foundational `atomic logical topology` for one verified complete
   logical knot. Use `composed logical topology` only after multiple complete
   contacts pass the native composition and coherence gates.
6. Use `minimal contact-distance` only after two native recurrences, shared
   identity, two-sided essentiality, irreducible jointness, loop-erasure
   contact loss, and persistence have all been proved for the touch between
   distinct identities.
   Introduce `extended/path/metric distance` only after contact, adjacency,
   composed logical topology, path, and separation have been constructed in
   the claimed scope.
7. Keep observer-supplied graphs and conventional mathematical topology
   explicitly derived or external.
8. Treat `touch`, `entwined`, and `knot` as pre-spatial logical language:
   identify the exact shared object and native laws rather than relying on a
   picture.
9. State the evidence class: working definition, candidate witness, proved
   theorem, obstruction, or interpretation.
10. Preserve endpoint identity in minimal contact-distance: `A != B` before and
    after the touch. A quotient, equality of values, or identity collapse is not
    the primitive relation.
11. Classify projections, quotients, fibers, compression, and observers as
    representation or interpretation unless a separate native-formation
    theorem applies.
12. Keep support, probability mass, selected history, observation, and
    actuality type-distinct.
13. Treat activation, pressure, flow, reverberation, influence, and derivative
    fields as proxy observables until their native carrier and contact-based
    construction are proved.
14. State whether a language forms, faithfully presents, solution-encodes,
    serializes, or merely interprets a witness.
15. Never infer topology from one recurrence or an incomplete knot candidate.
    A complete logical knot is the first atomic logical topology by guarded
    identity, but it does not establish composed topology, a contact network,
    or a path. Use `dependency` here only for the irreducible,
    identity-shared, two-sided-essential, persistent dependence of contact qua
    contact on both recurrence roles; a causal dependency, function call,
    shared variable, dataflow edge, graph edge or cycle, or common hub is not
    a substitute. Never infer a contact network from two merely coexisting
    contacts or a path from adjacency.
16. Never infer intrinsic topology from an observer-supplied contact graph.
17. Distinguish direct loop-relative position through one atomic contact from
    indirect loop-relative position through a proved native path.
18. Keep bilateral contact, oriented direct routes, forward reachability,
    mutual components, disconnection, and native separation type-distinct.
19. Never infer reachability from host graph closure, components from weak
    symmetrization, or separation from a missing edge or incomplete search.
20. Never infer carrier isomorphism from equal reachability, component, or cut
    summaries. State which profile tier preserves and reflects which native
    fields.
21. Keep atomic logical topology, composed logical topology, and derived
    classical topology type-distinct. An open-set topology organizes already
    formed loop-relative information; it does not originate the contact.
22. Recompute routes, profiles, and derived operators after a native
    restriction. An induced subspace is valid only where a proved restriction
    law, such as the declared route-convex positive case, applies.
23. Distinguish one indivisible qualitative contact unit from numerical one.
    Numerical one is formed only when the native contact-cardinality fold
    applies successor to zero on a one-contact carrier.
24. Do not infer native multiplication from addition or multiplicative
    operation labels. Require the formed `MulZero`/`MulSucc` rule source and a
    complete derivation with its nested native-addition witnesses.
25. Keep the proved finite numeral arithmetic—including specialized
    multiplication—distinct from general induction or primitive recursion, an
    internally formed carrier of all naturals, route valuation, and every
    extended/path/metric-distance construction.
26. Do not promote metatheoretic structural induction, a fixed `Add` or `Mul`
    derivation, or host iteration to native induction or caller-parametric
    primitive recursion. Require the corresponding formed predicate/evidence
    or base/step authority and its application, substitution, restriction, and
    recoding laws.
27. Read Proof 0037 as an exact `Sigma_36` non-entailment result. Its
    same-reduct discriminator and `N ∪ {∞}` no-junk countermodel do
    not establish a universal impossibility theorem for conservative native
    extensions, and they do not form an internal natural-number carrier.
28. Read Proof 0038 as an exact classification of the current frozen
    interface. It proves targetwise potential unboundedness through an
    externally unbounded finite schema, not a substrate actual infinity.
    Externally coherent prefix systems and supplied standard-`N` semantic
    expansions remain presentations or models, not native carrier formation.
    The result neither constructs nor rules out every future conservative
    native extension. At that stage, omega-as-set remained behind native set
    and membership formation; Proof 0039 later constructs only the
    hereditarily finite layer and proves that it still contains no inductive
    set.
29. Read Proof 0039 as a conservative added hereditarily finite layer, not as
    evidence that `Sigma_36`, Proof 0038, or contact alone already entailed set
    theory. Forgetting the added source recovers the inherited reduct.
30. Keep raw finite-set formation identity distinct from native extensional
    set equality. Require recursively witnessed equality or inequality inside
    membership decisions and native membership coverage inside subset
    decisions. Do not use Python identity, a canonical host `frozenset`, or an
    external quotient as the equality authority.
31. Qualify powerset scope. Proof 0039 forms the complete powerset of each
    particular formed finite set through `PowerEmpty`/`PowerAdjoin` proof
    trees; it forms neither an internal omega nor an effective or full infinite
    powerset.
32. Do not identify empty set with native numeral zero or the
    recurrence-bearing zero-contact carrier. Do not identify set membership
    with contact, topology, emergence, adjacency, or reachability, and do not
    identify finite set rank with spatial dimension.
33. Keep program execution downstream of contact formation. Separate the
    runner, independent checker, and compiler authorities. A runner or
    compiler may preserve, reflect, or reject a complete witness, but emitted
    code, serialized certificates, recursion, and successful execution do not
    originate emergence unless the declared target semantics closes every
    contact gate.
34. Keep a native execution step distinct from minimal contact-distance,
    native route succession, numeric step count, route valuation, and
    extended/path/metric distance. State explicitly which relation and cost
    source are used.
35. Qualify every program-minimality claim by language, target, input domain,
    operational equivalence, and cost measure. Require a lower-bound
    certificate or record the result as shortest found rather than proved
    minimum.
36. Keep learned prediction, learned program candidates, verified program
    output, causal internal mechanism, and general intelligence type-distinct.
    AGI is a separately gated empirical promotion, not a synonym for
    synthetic pattern learning, program synthesis, or compiler validity.
37. Qualify every logical-unknotting or formation/repair number by its
    substrate, action family, preservation contract, target predicate, and
    cost rule. Include direct deletion as a negative control; if it is
    admitted, report the resulting trivial value rather than presenting it as
    structure. Do not identify these intervention minima with classical
    knot-theoretic invariants, minimal contact-distance, path or metric
    distance, runtime, or P-versus-NP evidence.
38. Read Proof 0040 as a conservative targetwise-finite setoid extension.
    Native equality is a source-bound judgment on signed differences or
    positive-denominator rational terms, not a quotient object or an internal
    all-`Z` or all-`Q` carrier.
39. Keep the rational input contract exact: a raw native rational has a signed
    numerator and strictly positive native denominator. Do not introduce raw
    signed denominators. Exact rational division admits only a nonzero rational
    divisor; exact integer division is partial and admits a quotient only when
    the certified remainder is zero.
40. Treat the fixed finite divmod and Euclidean-GCD rules as decreasing
    operand-specific traces, not caller-parametric recursion. Under admitted
    restriction, Proof 0040 reforms traces only for fixed admitted numeral
    operands. A contact-cardinality operand whose value changes must first be
    re-derived through Proof 0034 before its scalar witnesses are reformed.
    The GCD source requires operands not both zero; do not assign authority to
    an invented value for `gcd(0,0)`.
41. Do not promote Proof 0040 to signed/rational order beyond its implemented
    witnesses, raw signed-denominator arithmetic, a native quotient carrier,
    internal infinity, finite precision, reals or floats, route valuation,
    metric, probability, complexity, physics, actuality, or ontology.
42. Proof 0041's bounded fixed-point theorem uses formed
    \(M\geq S\geq2\), exact Proof 0040 intermediates, one
    final source-bound quantization, four explicit modes, tininess before
    rounding, and terminal outcomes with no reentry. Do not use host
    arithmetic to select a result, identify underflow with zero, mark exact
    zero or exact one quantum as underflow, collapse signed nonzero division
    `divide-by-zero` with invalid `0/0`, or promote local coefficient order to
    general exact-scalar order. Its generic proof is by constructor/divmod
    cases; machine native cases are representative, while the 812-record
    exhaustive sweep covers only the independent external
    `StdFX(3,2)` descriptor closure.
43. Keep Proof 0041 bounded fixed point distinct from Proof 0061 native
    exponent-bearing finite formats. Neither a locally frozen comparison or
    interchange reference nor familiar signed-zero, subnormal, infinity, or
    NaN terminology proves IEEE conformance. Admit an outside standard result
    only through `EVIDENCE-001`, and do not promote either finite-format target to
    arbitrary precision, internal infinity, real completion, route metric,
    probability, physics, actuality, or ontology.
44. Treat Proof 0042 as a sibling of Proof 0041 with Proof 0040 as its sole
    direct formation parent. Proof 0041's local coefficient comparisons and
    rounded cells are boundary controls, not exact-order or aggregation
    authority.
45. Say that exact scalar order is total over the already formed,
    same-source, targetwise-finite integer and rational terms. Do not shorten
    this to an internal ordered carrier of all integers or rationals, a
    quotient, or unrestricted global scalar formation.
46. Every fixed finite scalar-family result is specialized to one completely
    covered homogeneous named family with distinct occurrence identities.
    Do not convert these derivations into a generic indexed family, sequence,
    caller-parametric recursion, infinite sum, or host fold.
47. Preserve all tied occurrence identities in finite extrema. Proof 0042
    forms no canonical tie selector, and host iteration order, sorting, or
    object identity cannot supply one.
48. Under admitted recoding, require preservation and inverse reflection of
    order, absolute value, sums, extrema, and tie evidence. Under restriction,
    reform only fixed-operand derivations; if contact-cardinality changes,
    re-derive that operand through Proof 0034 first. Keep faithful `StdZ` and
    `StdQ` comparisons external, and do not promote exact scalar algebra to
    route valuation, minimal contact-distance magnitude,
    extended/path/metric distance, probability, physics, actuality, or
    ontology.
49. Read Proof 0043 as a conservative finite-prefix extension over Proof
    0042. Its positive result is targetwise finite: one supplied ordered
    rational prefix, its local position identities, complete finite
    truncation tower, coherent finite restrictions, finite tail-bound
    fragments, finite candidate-limit windows, and exact finite refutations.
50. Call the complete predecessor diagram of one supplied prefix a `finite
    truncation tower` or `finite projective fragment`. Do not call it an
    all-stage projective system, compatible thread, cone, inverse limit, or
    completed object.
51. Call a tail or candidate decision finite and state its supplied tolerance,
    cutoff, prefix, and comparison coverage. A successful finite query is not
    Cauchy evidence or global convergence; a fixed finite roster is not a
    total modulus; and a failed finite query is not global divergence.
52. Read Proof 0044 as a new conservative free-initial-index source, not as a
    consequence of contact, `Sigma_36`, or Proof 0043. Its carrier \(I\) is a
    genuine internal carrier and actual infinity only at the typed index
    scope; it is not omega-as-a-set and imports no `MATH-001F` set authority.
    Its one dyadic family is total, positive, strictly decreasing, and
    cofinal, but is not generic code and application for arbitrary rational
    families, a sequence space, Cauchy structure, or real completion.
53. Read Proof 0045 as the separately formed native rational-family
    code/application interface. Its declared finite typed
    first-order primitive-recursive grammar is strongly normalizing, and
    application is total and functional at every native index with
    substitution, rational-result reentry, global intensional identity and
    coherence, and admitted recoding and qualified fresh-restriction laws.
    This forms a native global scalar-sequence interface exactly over the
    declared code class. It forms neither the full exponential \(Q^I\) nor all
    rational sequences. Keep formation identity, alpha-equivalent syntax,
    native rational equality at one supplied index, and external pointwise
    semantic equality distinct; Proof 0045 forms no complete global
    extensional equality judgment or quotient. Stagewise surjectivity,
    identical finite projection images, and one distinguished evaluator do
    not supply the missing full-family or universal-property authority.
54. Require total application over every admitted positive precision and a
    global late-pair theorem before claiming a native Cauchy modulus. A host
    function, external program code, finite decision roster, cofinal precision
    evaluator, or Proof 0045 total family application supplies no such
    authority. Proof 0046 closes this gate for its declared proof-carrying
    name class through the identity dyadic-basis modulus and the targetwise
    total positive-rational modulus.
55. Use `proof-carrying fast-Cauchy name` only for a closed same-source Proof
    0045 code with the universal
    \(p\leq m,n\Rightarrow |c(m)-c(n)|\leq\varepsilon(p)\) proof. Use
    `native null-equivalence` only for the existence of a formed lag \(\ell\)
    carrying the universal
    \(p+\ell\leq m,n\Rightarrow |c(m)-d(n)|\leq\varepsilon(p)\) proof.
    Its transitivity uses both premises at \(S p\) and lag
    \(S(\max(\ell_1,\ell_2))\). Application compatibility means that these
    proofs are built from global application traces and survive rationally
    equal alternate evaluations and admitted maps; it never means pointwise
    descent to \(Q\). Keep name-setoid null equality distinct from
    completed-value equality. Proof 0046 forms the additive name setoid but no
    quotient, multiplication, order, field, completion, or `StdR`. Proof 0047
    conservatively adds the bound \(B_c=|c(0_I)|+1\), fixed-resampling
    invariance, congruent magnitude-resampled multiplication, and the
    commutative-ring setoid laws. It admits reciprocal only from an explicit
    eventual-separation certificate and strict order/density only from
    eventual-positivity witnesses; do not promote either interface to a total
    order or field.
56. Keep effective/computable completion distinct from both finite
    observations and full completion. Proof 0048 closes the semantic-effective
    gate only for finite strongly normalizing two-index kernels carrying a
    separate uniform row-fast witness, a total monotone native outer modulus,
    and the complete `OuterFast` law. Its diagonal is representative
    independent only for admitted `OuterFast` records, and its sequential
    completeness quantifies only over that declared code class. Use local
    `TailSame` adequacy as the equality theorem. The ordinary standard-real
    same-limit reading is external calibration only. Preserve Proof 0047's
    bounded-halting result: semantic equality is neither decidable nor
    completely enumerable by finite evidence.
57. Keep a global Cauchy name distinct from a completed real. Full real
    completion requires native global thread or equivalent limit authority,
    null-equivalence, a setoid or quotient carrier, congruent ordered-field
    operations, rational embedding and density, completeness, admitted-map
    laws, and faithful standard-real comparison. The external inverse limit
    of all rational-prefix stages is \(\mathbb Q^{\mathbb N}\), not
    \(\mathbb R\). Proof 0048's finite syntax and semantic classes remain
    countable while the full fast threads contain Proof 0047's uncountable
    binary-thread family. Identical finite projection images do not imply
    carrier coverage, and a faithful injection into `StdR` does not prove that
    every standard real has a native representative. Proof 0048 itself forms
    no native `StdR` map, injection, comparison, or coverage interface.
    Proof 0049 closes `MATH-001S1` by proving that the current finitary source
    does not select the full carrier, even after head/tail/cons,
    extensionality, or registered-coalgebra finality labels are added. A
    positive continuation must first register and prove a genuinely
    infinitary/fullness source. Route every downstream consumer needing
    positive full completion through a positive terminal `MATH-001S`
    interface; neither the restricted positive `MATH-001R` completion nor the
    `MATH-001S1` obstruction satisfies that dependency. Proof 0050 closes the
    terminal audit without changing this classification.
58. Keep a diagrammatic knot crossing distinct from an abstract crossover
    record and both distinct from a complete logical contact. Drawing,
    crossing metadata, or learned representation cannot originate contact.
59. Require every abstract crossover field to declare whether it is natively
    formed, faithfully presented, solution-only encoded, diagrammatically
    interpreted, or rejected. Adding metadata cannot supply a missing native
    composition or equivalence law.
60. Keep native finite first variation, scalar exact finite difference,
    reverse-trace credit, derivative, and knot-local gradient type-distinct.
    Proof 0052 forms only the first. Its direction is ordered source-to-target
    application, not a vector, tangent, route orientation, force, or spatial
    direction. Use `gradient` only after its scalar, variation, derivative,
    chain-rule, recoding, and representation structures have separately
    closed.
61. Use `native exact-rational route valuation`, `directed minimum route
    value`, and `native finite component metric` only with Proof 0051's exact
    source and scope. Require strictly positive same-source targetwise-finite
    normalized rational weights, occurrence-based finite sums, complete
    terminal-first state-reduced route families, and tie-complete minima.
    Require reversal of both orientation and successor policy plus
    orientation-independent weights before standard metric promotion.
    Recompute weights, routes, components, minima, and metric values after
    restriction. Never invent cross-component infinity, select a canonical
    weighting, or assign magnitude to primitive minimal contact-distance.
62. Treat knot-structured learning as an optional implementation strategy.
    Compare static crossover, knot-growth, and reverse-credit variants with
    appropriate non-knot baselines, and retain, revise, or retire them by
    declared task evidence. Neither success nor failure changes the protected
    meaning of learning, contact, logical knot, or topology.
63. Use `native metric-resolving dimension` and `distance-profile chart
    candidate` only relative to one formed finite Proof 0051 component
    metric. Retain every tied minimal landmark family; treat landmark order as
    explicit permutation gauge; and recompute the parent metric, profiles,
    dimension, ties, and charts after restriction. Never promote the result
    to intrinsic contact dimension, a canonical chart, a manifold atlas, or a
    continuum.
64. Use Proof 0054's guarded action contract without smuggling in the later
    minimization theorem. A cost-one direct-disable sequence is a successful
    witness, not a proved minimum. Keep empty-sequence zero distinct from a
    complete finite `NoAdmittedSequence` certificate, and never render that
    certificate as numerical infinity.
65. Use `native finite contact history`, `declared finite possibility/event
    base`, `cylinder`, and `finite Boolean event` only with Proof 0055's
    constructor and complete-roster authority. Constructor position is
    formation order, not physical time. Event membership is not sample-space
    selection, mass, normalization, probability, stochastic law, selected
    history, or actuality.
66. Apply Proof 0056's field-language classification exactly. Do not promote
    ordered action direction to a vector, dependency support to route
    reachability, Changed/Unchanged influence to a derivative, a finite
    presentation to recurrence, or pressure vocabulary to a formed scalar or
    physical field.
67. Use `native atomic guarded unknotting minimum` only with Proof 0057's
    complete frozen action-family coverage and native lower-bound evidence.
    Keep zero, positive finite minima, and nonnumeric `NoAdmittedSequence`
    distinct. Preserve cost-source nonselection and do not extrapolate to
    finite-network minima, intrinsic topology magnitude, runtime, proof
    length, or complexity.
68. Use `native finite exact-rational probability law`, `event mass`,
    `conditioning`, `supplied finite intervention protocol`, `marginal`, and
    `pushforward` only at Proof 0058's complete finite supplied-law scope.
    Keep support, mass, intervention provenance, stochastic dynamics,
    selection, actuality, and physics distinct; uniform counting is not
    intrinsic without a separate uniqueness theorem.
69. Use `native finite-network guarded unknotting minimum` only with its
    complete action-family, cost, target, and postcondition contract. Retain
    every tied minimizer and keep `NoAdmittedSequence` nonnumeric.
70. Use `finite probability-law provenance` and `finite observational
    nonidentifiability` only at Proof 0060's declared finite scope. A
    roster-relative symmetry selector is supplied authority, equal
    pushforwards are not equal laws, and neither selects an actual history.
71. Use `common-contract logical-unknotting covariance and bounds` only when
    the common substrate, actions, preservation contract, target, cost,
    restriction, and composition assumptions are named. Proof 0062 supplies
    no runtime, proof-length, or standard complexity inequality.
72. Use `supplied finite contextual-operational obstruction` for Proof 0063.
    Compatible marginals, no signaling, and failure of a deterministic global
    support assignment do not by themselves form an intrinsic probability
    law, quantum mechanics, Born rule, a physical Bell experiment, or
    actuality.
73. Use `mathematical reconstruction interface ledger` for Proof 0064's
    terminal audit. Cite the exact child proof used downstream; never cite
    `MATH-001` as one formed mathematical universe or claim a foundation for
    all mathematics.
74. Use `native finite contact formation/repair minimum` only with its
    retained-contact source, complete enable-action family, preservation
    contract, target, cost, and post-repair contact certificate. Never infer
    reversibility or equal repair/destruction cost from reversing a trace.
75. Use `activated finite probability interface ledger` for Proof 0066's
    terminal audit. It closes only the activated finite lineage; projective
    extension and stochastic enactment retain their separate prerequisites.
76. Use `standard complexity encoding and cost firewall` for Proof 0067.
    Always state the selected external encoding and machine resource, charge
    parsing/construction/certificate work, and keep native structural evidence
    separate. Serialization size or clause arity is not a runtime lower bound.
77. Use `activated finite logical-unknotting interface ledger` for Proof
    0068's exact activated endpoint audit. Do not include `CALC-002C5` or a
    toolchain/learning handoff without a fresh local artifact.
78. Use `activated finite quantitative-geometry interface ledger` for Proof
    0069. Preserve weight, component, landmark, tie, chart, and gauge
    provenance; the ledger selects no canonical geometry.
79. Use `strict-CNF task-semantics separation` for Proof 0070. Keep decision,
    supplied verification, search, counting, and native formation typed
    apart, and do not promote bounded enumeration to a complexity theorem.
80. Use `finite logical-unknotting task handoff` for Proof 0071 and keep its
    five task interfaces distinct.
81. Use `finite topology-preserving reduction calculus` for Proof 0072; do
    not call its registered bijective recodings generic many-one reductions.
82. Use `native residual information` for Proof 0073's compression-minimal
    future-behavior quotient information. Qualify the machine theorem as a
    `conditional online configuration lower bound` or `conditional standard-
    space capacity inequality`.
83. Use `activated finite contact-variation interface ledger` for Proof 0074;
    it is an audit and supplies no new resource authority.
84. Use `externally uniform targetwise-finite residual-family schema` and
    `decision countertransfer` for Proof 0075. Do not call the former an
    internal infinite carrier or the latter a generic lower bound.
85. Use `task-indexed shared-suffix residual` and `input-access boundary` for
    Proof 0076. Qualify every lower bound by its exact one-pass, one-way,
    deterministic, exact-answer contract.
86. Use `deterministic cut-crossing transcript`, `space-crossing tradeoff`,
    and `unbounded-crossing obstruction` for Proof 0077. State the crossing
    bound and machine model with every space claim; never report a generic or
    crossing-independent lower bound.
87. Use `concrete barrier/model-translation audit`, `public-coin parity-
    fingerprint control`, `uncharged nonuniform-control obstruction`, and
    `not formed, not escaped` for Proof 0078. Keep exact deterministic,
    bounded-error, uniform, nonuniform, restricted-access, and unrestricted-
    access claims typed apart.
88. Use `adaptive task-query residual`, `adaptive input-information ceiling`,
    and `hardness-authority boundary` for Proof 0079. Never call a linear
    input-query ceiling a computation lower bound or treat absent local
    admission as a theorem about ordinary complexity.
89. Use `all-implementation resource spectrum`, `aggregation representation
    boundary`, `uniform delay obstruction`, and `non-tautological resource
    bridge` for Proof 0080. An algorithm-independent carrier is not
    automatically a scalar, and minimizing over all correct algorithms is the
    standard optimal-resource problem rather than a new lower-bound method.
90. Use `targetwise-finite prime source`, `complete finite prime restriction`,
    and `logarithmic-weight nonselection boundary` for Proof 0081. Never call
    a bounded roster an all-primes carrier or a symbolic/rational weight a
    standard logarithm without a separately formed scalar source and faithful
    comparison.
91. Use `toolchain authority contract`, `byte-erasure noncollapse`,
    `independent checker`, and `preservation/reflection strength` for Proof
    0082. Never infer formation from bytes, execution from trace shape, state
    identity from equal values, or reflection from preservation.
92. Use `native target loading`, `native state-occurrence identity`,
    `output-channel descriptor`, and `parser/loading noncollapse` for Proof
    0083. Never infer loading from parsing, identity from equal stores, output
    from a channel declaration or readout, or execution from a replayed trace.
93. Use `finite native execution kernel`, `native step witness`, `productive
    outcome`, and `capability-relative opcode set-minimality` for Proof 0084.
    Never infer native execution from host replay, arbitrary recursion from
    one yield, or global minimality from the frozen deletion result.
94. Use `proof-carrying execution trace`, `independently frozen trace
    checker`, `first-invalid-step localization`, and `trace certificate
    units` for Proof 0085. Never infer independence from producer replay,
    contact formation from checker acceptance, universal execution from
    finite-scope completeness, or machine-resource complexity from artifact
    field counts.
95. Use `native return artifact`, `causal return handoff`, `bounded native
    reentry`, and `stateful two-execution composition` for Proof 0086. Never
    infer native return authority from equal values, recurrence or primitive
    recursion from one reentry, topology from call/carry/return dependency, or
    physical causation from finite later-use intervention.
96. Use `canonical tagged runner interpreter`, `native-to-standard simulation
    segment`, `selected-interpreter resource ledger`, and
    `representation-relative runner cost boundary` for Proof 0087. Never
    identify native steps, trace units, return/handoff records, standard
    transitions, work cells, descriptions, or certificate bits. The exact
    selected-interpreter theorem forms no intrinsic or route/distance cost,
    standard optimum, unrestricted lower bound, universality, or physical
    computation.
97. Use `standard universal runner interpreter`, `native runner
    configuration/storage carrier`, and `universality first-formation
    obstruction` for Proof 0088. The standard `UDTM-v1` side is an external
    presentation. The reverse simulation is untypable before the fresh native
    carrier forms; Proof 0044's index, a host tape, a scheduler, a finite test
    suite, or an externally unbounded finite runner family does not form it.
    Never promote the same-reduct fresh-source control to a constructed native
    runner or call the obstruction Turing completeness.
98. Use `activated runner interface ledger` for Proof 0089's terminal
    reconciliation of Proofs 0083 through 0088. Terminal closure does not
    merge native, proof, and standard-presentation authorities or form the
    planned `RUNNER-002` configuration/storage source.
99. Use `native runner configuration/storage carrier` and `unbounded
    finite-support storage` for Proof 0090. Every formed store remains finite
    support, while the one carrier has no global finite support or span bound.
    Storage-local write and head movement are not total runner transition
    application, scheduling, divergence, simulation, or universality.
100. Use `native total target-step application`, `native finite execution
     prefix`, and `finite-prefix/infinitary execution boundary` for Proof
     0091. A finite-prefix scheduler applies the step law for one requested
     formed index; it is not a coinductive infinite scheduler, native
     divergence, fairness, infinite productivity, simulation, or universality.
101. Use `direct standard/native finite bridge`, `native halt observation`,
     and `finite macro-configuration bridge` for Proof 0092's positive direct
     fragment and its then-open successor interface.
102. Use `finite multitape macro-configuration bridge` and `macro boundary`
     for Proof 0093's positive full finite theorem. Keep compound columns,
     phase controls, output events, and decoded standard configurations
     type-distinct. The finite bridge is not coinductive execution, native
     divergence, full universality, compiler correctness, or physical
     computation.
103. Use `bounded source-language authority`, `source structural
     termination`, and `lowering-authority boundary` for Proof 0094. Source
     execution is operational semantics, not target formation or contact.
     Structural termination is local to the loop-free bounded syntax, and
     the authority contract is not successful lowering or compiler
     correctness.
104. Use `positive-offset target invariant`, `coherent word representation`,
     and `monotone one-counter modular obstruction` for Proof 0095. Keep the
     no-go scoped to the Proof 0084 target and the exact representation
     contract. Do not promote it to general noncompilability or treat a
     hypothetical modular target extension as formed.
105. Use `native finite-word capability layer` for Proof 0096 and
     `value-indexed native continuation` plus `structural proof-carrying
     lowering` for Proof 0097. A target alphabet, host lookup, decoder,
     supplied trace, or serialized control graph is not the formed layer or
     lowering.
106. Use `well-formed terminal-reaching compiler reflection` and
     `directional CPS code-size boundary` for Proof 0098. Keep arbitrary
     target states and divergence outside reflection, and keep generated code
     size distinct from runtime target steps, storage support, distance,
     topology, and complexity-class claims.
107. Use `program-specific native temporary source` and
     `native continuation-sharing code-size boundary` for Proof 0099. State
     the exact linear generated-code and certificate formulas together with
     the program-relative storage cost. Never treat host pointers, serialized
     DAGs, shared labels, or temporary identity as native sharing, contact, or
     topology.
108. Use `native affine unit relocation`, `whole-unit formation certificate
     envelope`, and `proof-carrying native linker` for Proof 0100. Preserve
     the direct-concatenation obstruction, exact link/runtime ledgers, and the
     raw shape-only certificate freshness boundary. Unit coordinates,
     relocation, handoff, and envelope identity are operational compiler
     structure, not contact, topology, distance, or a scalar total cost.
109. Qualify “all possible” as all coherent `admissible base` instances. Do
     not include arbitrary inconsistent combinations or omit the declared
     semantics and nontrivial coherence witness.
110. Apply the generative-capacity ladder one gate at a time. A contact-capable
     admissible base is not thereby world-generating; a world-generating
     admissible base is not thereby physics-supporting; and a physics-supporting branch is not
     thereby compatible with our observations. Use `mathematical-only base`
     only after a world-generation obstruction; otherwise say `unclassified`.
     Treat life-pattern capability as a lateral frontier tag, not evidence of
     compatibility with our observations.
111. Use `co-reality` only for the protected, non-temporal modal
     interpretation. Never render it as physical simultaneity, a shared
     containing world, contact across admissible bases, or a formed native
     carrier.
112. Keep `global selector`, `branch-relative self-location`, and
     `branch-internal measure` distinct. Keep `branch-relative actuality`
     local to one branch. Absence of a global selector does not prohibit local
     laws, selectors, or probabilities, and observations restrict a
     compatibility class without creating or globally selecting a branch.
113. Label modal plurality as protected interpretation, not a consequence of
     a model-existence theorem, mathematical nonselection result, empirical
     fit, or native-infinity construction. Keep `life-pattern-capable branch`
     a frontier-only propagating-pattern example with no biology claim.
114. Treat the modal totality as open-ended rather than a fixed finite roster,
     but do not convert that interpretive commitment into a cardinality
     theorem, an exhibited infinity of pairwise inequivalent admissible bases,
     or a native infinite carrier.
115. Treat the task-relative statistical-representation premise as an open
     downstream research hypothesis. A statistic, quotient, bottleneck, or
     learned latent state is not a logical knot, contact, topology, or first
     emergence.
116. Keep exact, uniform-approximate, and supplied-law distributional
     sufficiency distinct. Sampling evidence for expected discrepancy does not
     certify exact equivalence or worst-case discrepancy.
117. Keep statistic synthesis, stored code size, query execution, sufficiency
     verification, sample complexity, and task loss in a typed resource
     ledger. Compact representation does not imply cheap synthesis or
     verification.
118. `Statistical` may describe a deterministic sufficient statistic. When a
     probability law is used, classify it as supplied or separately formed and
     keep it branch-internal unless a distinct cross-branch carrier and law are
     proved.
119. An NP-complete synthesis problem, a fast learned approximation, or a
     predictor that bypasses reconstruction proves neither `P != NP` nor
     recovery of the generating mechanism.

## Wording decisions

Dated choices of words, each open to the owner's change. The owner handed these three to the coordinator on 2026-11-11 ("Do what
you think is best").

- **2026-11-11 · Admissible base.** The foundation's general notion is written "admissible base" in full in `AGENTS.md`, the thesis
  and this page, since the glossary's "base" is a knot pattern that allows a state. Compound names keep their form: the label
  `mathematical-only base`, the thesis's heading "Transcendental logical base" and its "base logic", and Proof 0058's "event base".
- **2026-11-11 · Five classes.** The thesis's census of the 34 two-loop knots says "five classes", not "five shapes": "shape" is
  the owner's word for what rules make, and the glossary calls the five kinds of three-place knot classes.
- **2026-11-11 · Meeting pattern and knot pattern.** Both words stay. A meeting pattern is which knots share which distinctions,
  rules left out; a knot pattern is the knots with their rules and their meeting pattern. Using one word for both is the
  alternative, should the owner prefer it.
