# Why the deletion certificates hold

Let n be the number of original names in the chosen connected component and L = floor(2n/3). A forbidden pair across two groups is a pair that appeared together in at least one original knot. Each deletion forgets one name. Other names in the same knot still belong together for this reading.

## Reducing the balance condition to two groups

Let s be the number of surviving names. If s is at most L, use one group. Otherwise set t = s−L. If a component contains between t and L names, make it the first group. If every component has fewer than t names, add whole components until the first group reaches t. Its size is at most 2t−2 ≤ L, since t ≤ ceil(n/3). In either case the other group has at most L members. Conversely, if no surviving co-knotted pair crosses the two groups and both sizes are at most L, each connected component fits inside one group. The proof allows any number of components after deletion.

If A is the smaller survivor group, a = |A| ≤ (n−d)/2 for d deletions. Every name adjacent to A but not in A must be deleted. Also d ≥ n−L−a. These inequalities give the lower bounds for the weaves below. A proposed A gives an upper bound by removing its outside neighbors, then enough remaining names outside A to bring the complement to L. All upper bounds in the record were checked by a separate union of the literal surviving knot supports, including singleton names.

## Complete counts in the open and closed weaves

The checker verifies every original co-knotted pair using the recorded coordinates before applying any inequality. Write h for the number of sections and w for the names in each section. For a proposed A, let a_i be its count in section i, and x_j the number of sections with at least j such names. Thus w entries x₁ ≥ … ≥ x_w ≥ 0 give a = Σx_j. Let N[A] be A together with all its co-knotted neighbors. The number of sections in which N[A] has at least j names, summed over j, gives |N[A]|.

In the open patch, a nonempty set of k names in a section has at least min(w,k+1) names in its closed neighborhood there. An adjacent section receives at least k names by matching each original to the name with the same inner index. The corresponding one-dimensional expansion bound on the set of sections gives f(x) = min(h,x+1) for positive x and f(0) = 0. At level j the number is at least max(x_{j−1}, f(x_j)), taking x₀ = x₁. The first term comes from expansion inside each section. The second comes from choosing the sections already past level j and adjoining their neighbors.

In the closed weave, k consecutive or separated names have at least min(w,k+2) names in their closed neighborhood when k>0, since each nonempty proper subset of a cycle reaches the first name of its missing interval at both ends unless only one name is missing. The set of k names also reaches at least min(w,k+1) names in each adjacent section. The two matchings to that section differ by one position on the inner cycle. At the cyclic join a common shift preserves all these counts. Write f(x) = min(h,x+2) for positive x and f(0) = 0. The first two levels of N[A] each cover at least f(x₁) sections. For j≥3, at least max(x_{j−2},f(x_{j−1})) sections reach level j. The second term includes the previously occupied sections themselves because their within-section expansion is large enough.

For any feasible A, the boundary |N[A]|−a is therefore at least the sum of the applicable level bounds minus a. The dynamic program considers all integer strings x₁,…,x_w, nonincreasing between h and zero. It keeps the smallest cost for each last entry and sum. On the closed weave the objective is
[
  2f(x_1)+sum_{j=2}^{w-1}max(x_{j-1},f(x_j))-sum_{j=1}^{w} x_j .
]
On the open patch it is
[
  sum_{j=1}^wig(max(x_{j-1},f(x_j))-x_jig),qquad x_0=x_1.
]
For each a ≤ n/2, combine this smallest boundary with n−L−a by taking the larger. Discard the choice if it exceeds n−2a. Taking the least of the rest yields a valid lower bound. There is no assumption that every string can be physically attained. On all six enrolled weaves an actual deletion set meets the lower bound. In particular the 24×24 closed weave has minimum 45, while cutting two whole sections would use 48. Each row of the raw record includes the levels for the lower calculation, deleted physical names, and surviving sizes.

## The cycle of 24 dense cells

Each cell has ten positions and 13 internal meeting names. Two names join it to each of its two neighbors. The checker compares every original three-name knot to its participating cell position. In each cell it exhibits two routes on disjoint meeting names from the two incoming ports to the two outgoing ports. The recorded routes concatenate in either order through as many cells as necessary. Each intact cell is connected. Between any two intact cells the two routes on each arc of the cycle give four routes on disjoint names outside those cells. At most three deletions leave the cells connected. Such a deletion set can hit at most six cells. Each hit cell is incident to at most 17 names, so the common component still contains at least 360−6×17 = 258 names, above the cap of 240. Deleting two opposite double joins leaves two groups within the cap, proving minimum four.

## Additional finite checks

The following checks were added after inspection of the registered intervals. The original lower and upper bounds remain in the primary raw records.

- **The 99-name accumulated ordinary parity view.** Fix each unordered triple of different deletions. In the only remaining component above the cap, a depth-first search identifies the child subtrees disconnected by removing each fourth name. Their sizes and the leftover part test every possible last deletion. The test found no four-name witness. The five checked deletions leave 65 and 29 names. The single-deletion scans, including all shorter budgets, number 161,800.
- **The two authentic band stages.** On each original connected component, remove each single name in turn using the depth-first disconnection test. None suffices. A two-name witness is checked directly for every component. The 3×16 stage has two such components. The 24×24 stage has 48, of which seven had an enrolled root. The additional check preserves every component's original name identities and provides its own two-name deletion list.
- **The supplied four-update 3×64 band.** Each of the 64 repeated sections has 90 names. All 13,824 co-knotted pairs of the written history are reproduced by the individually checked within-section pairs and pairs between consecutive sections. The certificate lists 24 disjoint paths in a single section. Each path ends adjacent to the start of its designated successor in the next section. The successors are a permutation, so the paths continue without sharing names in successive sections. The same names allow reverse travel.

For the four-update band, fix a section where exactly q = 0, 1 or 2 names were removed. For all 1, 90 and 4,005 respective cases, the checker computes its largest surviving connected part. Each has at least 85 names. Its meeting pairs directly reach at least 48−q of the 24 paths in the preceding section and the 24 paths in the next section, counted separately. Fix any other intact section. Follow the paths in the two directions until reaching it. Outside these endpoint sections the two directions visit disjoint sections. Within a direction the chosen paths share no names, including their first entries. Even when two paths depart from the same surviving endpoint, deletions outside the fixed source section can block at most one of the listed escapes per deleted name. With at most 47 deletions overall, at most 47−q remain elsewhere, so one escape survives to the intact section.

At least 17 of the 64 sections are intact after 47 deletions. At least 49 sections have at most two missing names since at most 15 can have three or more. Their largest surviving parts thus all belong to one component with at least 49×85 = 4,165 of the original 5,760 names, exceeding the cap of 3,840. The registered 48-deletion witness leaves 3,811 and 1,901. This proves 48 is the finite minimum. All three levels of the local check and the repeated routes are stored in the additional certificate. Its proof uses the supplied four-update reading; the authentic one-update stages have their own counts.
