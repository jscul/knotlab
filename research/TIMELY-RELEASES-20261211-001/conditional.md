# What one released pair contributes to the next binding

A knot in this growth permits odd totals and either constant word on eight names. After each birth the binding is read on **all** names still occurring only once. The following smaller readings need a qualification. A pair that has separated from the other available names need not be constrained if those others are simply forgotten.

## At the moment of release

Suppose four separate births each took one of the fresh six from a maker and another name elsewhere. Write $P$ for the two left, and $C$ for the other available names. The [tracked update](../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words) gives the full list of **missing** words as
$$
                   \{01,10\}_P\times M_C,
$$
where $M_C$ is nonempty. Until either member of $P$ is used, further births can change the other factor but preserve this form. In fact a permitted pair must connect two missing words differing just on it. Flipping one of $P$ alone would break the mixed requirement. Flipping both can use either mixed orientation with any element of $M_C$. This is exactly the [earlier two-input check](../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything).

Take the complement. For each fixed setting in $M_C$, precisely $00,11$ are physically possible at $P$. For each setting outside $M_C$, all four are possible. Such settings exist here. There are other names and K2 on the whole list forbids an entire line of missing words. Each setting in $M_C$ is itself possible on the other names, since either equal pair extends it. The condition describes where the two mixed words go missing. It never requires holding an impossible context.

Thus $00,11$ are precisely the pair words that extend at **every** setting of the other available names. They constitute a two-place tie. In an ordinary projection that forgets the other names all four words are free. More generally for any nonempty menu in the [complete-menu factorization](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus), the words possible in all outside contexts are exactly the complement of that menu's missing factor. The complement satisfies K2 since a whole line missing there would also be missing globally, on fixing any other missing factors. It passes K1 and K3 by nonemptiness of the missing set and by one-place completion. Inside a menu the two-word test needs no data about which outside setting realizes the missing factors. Those factors are all nonempty. Across two menus the separate fixed parities exclude a two-letter change.

## At the actual use

At the first use touching $P$ both names must occur together. Hold the other available names at any one setting in the then current $M_C$. In that context the old side allows either equal input to the new knot. For a mixed word on the six new letters this permits exactly the odd totals, since the two old letters sum to zero modulo two. For a constant word choose that same constant twice. Thus the new six have precisely **34 allowed words**, the 32 of odd total and two constants. Exactly 30 are missing, of weights two or four. Every single erasure leaves all remaining words possible by choosing the missing bit for odd total. This is K1–K3 at the stated fixed context. No particular missing setting is supplied to the birth. The growth test reads the complement of the whole list.

Split either of the two shared identities, so the new knot receives a private unconstrained name in its place. The old pair may be set equal, and the new private letter chosen to make the total odd, for **every** six-letter word. The same restoration holds if one forgets either input on the old side before joining and lets the corresponding input of the new knot vary freely. If the new knot is omitted all six are free as well. If one instead holds any setting outside $M_C$, all old pairs are allowed, so even with both identities intact the six are free. Each comparison concerns the original physical assignment relation at that cut. Later births preserve the old projection, since every old solution can be extended to the fresh names. A later reading on a changed list has its own context.

## What this does and does not select

The available pair has exactly one way to start a child when it acts. Under uniform eligible first names it has chance $2/(4n+4)$ to be selected next at $n$ knots including the seed. A given six-letter product can in turn grow by the same rule and release further pairs. No decision about when it will act is made by the pair itself. The permanent separation concerns the **missing** words and later use of the names. Physical solutions across the two parts do not separate as a product.

The [matched replay](controls/check.md) distinguishes actually having one partner when the pair is spent from having that same double use in a record that *could* have arisen this way. It checks the conditional reading against the ordinary projection and both identity splits. Neither a forced partner nor a conditional binding establishes an unconditioned new reading on just the six letters.
