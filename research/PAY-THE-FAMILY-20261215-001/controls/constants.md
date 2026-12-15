# Independent check of the 18N observation horizon

The deterministic cumulative weights use formation times \(T_0=1/2,T_1=1\) and the measurement ends at \(T_2=17/16\). All bounds below refer to the same uniform eligible first name and then uniform legal partner drawing. [Observation windows](../early/bundles.md)

## Growth and the bundle count

The characteristic polynomial is negative at \(17/5\), with value \(-202329/625\), and is increasing on the positive axis. Hence \(17/5<\lambda<4\). At \(\lambda=4\) the weight recursion gives \((3/10,8/15,31/42,13/14)\); monotonicity in \(\lambda\) gives the lower bounds \(a_j\ge j/10\). At \(17/5\) the first three weights give the upper bounds \(a_j\le j/6\), and \(a_6=1\) at the root. The ordinary semigroup is nonnegative. Consequently its name count from a nonnegative vector at elapsed weight u is at least \(0.6e^{\lambda u}\) times the initial name count. Initial outside mass and the uniform size errors are oₚ(s). They leave \(0.59e^{17/10}s>3.2s\) valid from the first formation time. The strict inequality already holds with the fifth Taylor partial sum, giving \(3844552513/1200000000>16/5\). Applying the same semigroup comparison at the first formation time and absorbing both size errors gives the rebound bound \(0.58e^{3u}c_{r_0}\). [Weight recursion](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#drift-at-a-surviving-launch)

The mean of the untouched opening names from the selected part is at most \(se^{-1}<0.38s\) there. Its variance is O(s), and declassified residues are Oₚ(1) during the fixed window. Thus the unregistered share is at most \(0.38/3.2=19/160<1/8\) with probability tending to one. While every bundle is smaller than \(c/8\), the merger rate exceeds \((21/32)c^2/(c-1)\) and the potential creation rate is at most \((1/64)c^2/(c-1)+6\). Their difference exceeds \(0.6c\) once \(c\ge148\). Combining with the rebound bound, the rank-weight drift up to time one is at least

\[
 \frac35\frac{29}{50} c_{r_0}\int_0^{1/2}e^{3u}\,du
 =\frac{29}{250}(e^{3/2}-1)c_{r_0}>
 \frac25 c_{r_0}.
\]

The fifth Taylor partial sum for \(e^{3/2}\) gives the strict lower coefficient \(128499/320000\). The rank-weight sum differs from the integral by O(1/N) on the fixed window, since the mesh is at most 1/N and both boundary errors are at most that mesh. The Oₚ(√s) compensated fluctuation is smaller than the margin over the initial count bound \(c_{r_0}/3\). This proves formation by time one with probability tending to one, with the same nonlargest-child and double-loss controls as the general proof.

## Positive response and total length

Let \(C=B+10I\), which is entrywise nonnegative. For the switch vector \(\Delta=(-1,1,1,-1)^\top\), direct integer multiplication gives \(C^5\Delta=(4864,14592,1536,8288)^\top\) and gives \(\ell^\top C^j\Delta=(0,12,120,336,8544)\) for j from zero through four. Thus every Taylor coefficient of \(\ell^\top e^{Cu}\Delta\) is nonnegative and the response in the original semigroup is at least \(12u e^{-10u}\). The separate vector Taylor calculation used in the proof also checks: through degree five at u=1/2 it gives \((109/15,51/20,73/20,679/120)^\top\), with nonnegative later terms. Both calculations bound the size response away from zero over \([1,17/16]\). The weighted measurement length is \(1/16+O(1/N)\), so it supplies a fixed positive weight to the compensator and keeps the harmonic precision constants finite.

For exactly 18N subsequent births the cumulative weight is at least \(\int_0^{18N}(N+4x)^{-1}dx=(\log 73)/4>17/16\). For the strict inequality, the Taylor tail bounds give \(e\le11743/4320<30/11\) and \(e^{1/4}\le113/88<13/10\), so \(e^{17/4}<(30/11)^4(13/10)<73\). Hence the record through 18N births always includes the end of the measurement. The precision and collision probabilities still give an asymptotic positive information constant. The arithmetic supplies an explicit observation length and does not identify a practical onset rank or an optimal horizon. [Information proof](../early/linear.md)
