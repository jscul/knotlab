# Random lower growth supplies every finite joining depth

## Final report as sent

**Yes.** Start from one knot and give every legal A454 birth equal weight. With probability one, the same random history reaches arbitrarily late finite prefixes that support a paid join at every finite depth. At each successful prefix the upper births are still prescribed and paid on the whole lower, including the exterior. [Theorem](../../proofs/ALMOST-SURE-JOIN-SUPPLY-20261206-001P/ALMOST-SURE-JOIN-SUPPLY-20261206-001P-P001_protected_opportunities/proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · random lower supply | Successful | Every finite depth occurs on one history |
| Local direction · grow the parts at a fresh shared name | Proved | Two steps decide the at most five offers touching a name |
| Broader exploration · random upper births | Open | Their order is still prescribed |
| G17 · weighting and G18 · comparing growth laws | Capability gained | All original and matched controls hold on the whole prefix |

For depth k≥2 let m=2^(k−2). A successful attempt grows m compatible parts around one fresh original. Together they put 14m−2 knots on that name, in addition to its birth knot. Each particular name eventually closes. Later attempts use fresh names, and they can start arbitrarily many steps from earlier ones. Each attempt has a positive chance after any past, so the chance of failing at every attempt is zero. No independence assumption is needed. [Local competition and repetition](repetition/proof.md)

**Chance per attempt.** One specified 47-name part succeeds with chance at least 235⁻⁵⁴. For the specified order with all finished parts kept intact, the conditional chance lies between 235^{−(56m−2)}(m!)^{−56} and (m!)^{−56}. Each finished part keeps a fresh offer that competes with the writes of the next part. This prices the observation protocol. Waiting time and frequency per global birth remain open. [Bound](../../proofs/ALMOST-SURE-JOIN-SUPPLY-20261206-001P/ALMOST-SURE-JOIN-SUPPLY-20261206-001P-P001_protected_opportunities/proof.md)

On a 139-original lower, all 22 upper writes and 41 final matched true/fresh pairs passed. Each of eight lower cuts restored both missing words. The fixed-original tests kept every exterior value fixed within each comparison. The independent referee repeated the test on a second exterior, including cases where equal values of the two shared names forced their exterior partner. [Full paid check](ambient/actual_three.json) · [Independent review](referee/finding.md)

**Next step:** Continue — selected: #1.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can random upper births make the join? | 3/3 · removes the remaining prescribed order | 2/3 · the ten-birth upper is known | Fix the existing upper weighting on one paid part → a bound after any past or a blocking history | Selected · awaiting go-ahead |
| 2 | How soon is a lower ready? | 2/3 · a finite-size prediction | 2/3 · local opportunities are countable | Price one-part attempts in global births → a waiting-time bound or a missing estimate | Alternative · deferred |

**Basket:** The existing question about origin information at one birth remains open. Here the upper order is the outstanding supplied choice.

The first direction tests the remaining choice in G18. A proof on a single four-cause part would show whether competing upper births can be controlled. The second would connect eventual supply to observable sizes. It needs a bound on the time between opportunities.

**STOP.** The lower-supply question is settled under weight one.

**Corrections:** The earlier finite construction stands. The constant-per-part price in the sketch covers row presence. Protecting the full paid comparison has a factorial cost in this serial protocol.  
**Goals:** G17 and G18 gain almost-sure lower supply at every finite depth.  
**Assumptions:** A347 grades the paid join and A454 assigns equal weight to each distinct lower birth. [Register](../../docs/ASSUMPTIONS.md)  
**Scaffolds:** A460 records how an attempt is recognized. A459 retains the chosen upper order. [Registered observation](instrument.md)
