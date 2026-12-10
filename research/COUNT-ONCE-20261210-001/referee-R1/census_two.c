// Variant: only triples holding name 0 or 1 may be knots (R_01).
// Referee R1's own census of faithful stages using every name, n <= 8 (states up to the global flip fit in 128 bits).
// Independent of census_shape.py: name 0 is fixed to 0 (not name n-1), triples are decided in colex order (not lex),
// names are pruned as soon as their last triple is passed, and tau is computed exactly (not capped at 3).
// A stage K (set of triples) is faithful when, in the allowed states S(K) of NAE on every knot:
//   every triple shows its three mixed classes (a=b!=c, a=c!=b, b=c!=a, each with its flip), and
//   every triple outside K also shows its one-colour class (all equal).
// Knots show no one-colour class by construction, so they show exactly their six words; outside triples all eight.
// Single-write: no nonempty Q within K with every q in Q implied by Q - {q}. Peeling knots not implied by the rest
// (one at a time; removability only grows as the set shrinks) empties K exactly then.
// Output: one line per (m, tau, top, joined, single_write) with its count.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef unsigned __int128 u128;

static int n, NT, NS;
static int TA[64], TB[64], TC[64];
static u128 NAE[64], MONO[64], C1[64], C2[64], C3[64];
static uint64_t H1[8];          // triples holding name v
static uint64_t P[64];          // triples sharing a pair with triple i (not i)
static uint64_t HU[256];        // triples meeting the name set U
static int lastidx[8];
static u128 FULL;
static uint64_t counts[40][8][40][2][2];

static int val(int s, int v) { return v == 0 ? 0 : (s >> (v - 1)) & 1; }

static int ORDER[256], NORDER;
static int tau_of(uint64_t K) {
    for (int i = 0; i < NORDER; i++)
        if ((K & ~HU[ORDER[i]]) == 0) return __builtin_popcount(ORDER[i]);
    return 7;
}

static int joined_of(uint64_t K) {
    uint64_t comp = K & -K, frontier = comp;
    while (frontier) {
        int i = __builtin_ctzll(frontier);
        frontier &= frontier - 1;
        uint64_t nb = P[i] & K & ~comp;
        comp |= nb; frontier |= nb;
    }
    return comp == K;
}

static int single_write_of(uint64_t K) {
    int idx[64], m = 0;
    for (uint64_t x = K; x; x &= x - 1) idx[m++] = __builtin_ctzll(x);
    u128 pre[65], suf[65];
    while (m > 0) {
        pre[0] = FULL;
        for (int i = 0; i < m; i++) pre[i + 1] = pre[i] & NAE[idx[i]];
        suf[m] = FULL;
        for (int i = m - 1; i >= 0; i--) suf[i] = suf[i + 1] & NAE[idx[i]];
        int found = -1;
        for (int i = 0; i < m; i++)
            if (pre[i] & suf[i + 1] & MONO[idx[i]]) { found = i; break; }
        if (found < 0) return 0;
        idx[found] = idx[--m];   // remove one removable knot
    }
    return 1;
}

static void leaf(uint64_t K) {
    int m = __builtin_popcountll(K);
    int top = 0;
    for (int v = 0; v < n; v++) { int d = __builtin_popcountll(K & H1[v]); if (d > top) top = d; }
    int t = tau_of(K);
    counts[m][t][top][joined_of(K)][single_write_of(K)]++;
}

static void dfs(int i, u128 sol, uint64_t inc, uint64_t exc, int used) {
    // prune: a name not yet used whose last triple has been passed
    for (int v = 0; v < n; v++)
        if (!((used >> v) & 1) && lastidx[v] < i) return;
    if (i == NT) { if (inc) leaf(inc); return; }
    // triple i not a knot: its one-colour class must be present now (and stays required)
    if (sol & MONO[i]) dfs(i + 1, sol, inc, exc | (1ULL << i), used);
    // triple i a knot (here only triples holding name 0 or name 1: the pool R_01)
    if (TA[i] != 0 && TA[i] != 1 && TB[i] != 1) return;
    u128 nw = sol & NAE[i];
    if (!nw) return;
    for (int u = 0; u < NT; u++)
        if (!(nw & C1[u]) || !(nw & C2[u]) || !(nw & C3[u])) return;
    for (uint64_t x = exc; x; x &= x - 1)
        if (!(nw & MONO[__builtin_ctzll(x)])) return;
    dfs(i + 1, nw, inc | (1ULL << i), exc, used | (1 << TA[i]) | (1 << TB[i]) | (1 << TC[i]));
}

int main(int argc, char **argv) {
    n = atoi(argv[1]);
    NS = 1 << (n - 1);
    FULL = 0;
    for (int s = 0; s < NS; s++) FULL |= ((u128)1) << s;
    NT = 0;
    for (int c = 2; c < n; c++) for (int b = 1; b < c; b++) for (int a = 0; a < b; a++) {
        TA[NT] = a; TB[NT] = b; TC[NT] = c; NT++;
    }
    for (int t = 0; t < NT; t++) {
        NAE[t] = MONO[t] = C1[t] = C2[t] = C3[t] = 0;
        for (int s = 0; s < NS; s++) {
            int x = val(s, TA[t]), y = val(s, TB[t]), z = val(s, TC[t]);
            u128 bit = ((u128)1) << s;
            if (x == y && y == z) MONO[t] |= bit; else NAE[t] |= bit;
            if (x == y && y != z) C1[t] |= bit;
            if (x == z && y != z) C2[t] |= bit;
            if (y == z && x != y) C3[t] |= bit;
        }
    }
    for (int v = 0; v < n; v++) {
        H1[v] = 0; lastidx[v] = -1;
        for (int t = 0; t < NT; t++) if (TA[t] == v || TB[t] == v || TC[t] == v) { H1[v] |= 1ULL << t; lastidx[v] = t; }
    }
    NORDER = 0;
    for (int k = 1; k <= n; k++) for (int U = 0; U < (1 << n); U++) if (__builtin_popcount(U) == k) ORDER[NORDER++] = U;
    for (int U = 0; U < (1 << n); U++) { HU[U] = 0; for (int v = 0; v < n; v++) if ((U >> v) & 1) HU[U] |= H1[v]; }
    for (int i = 0; i < NT; i++) {
        P[i] = 0;
        for (int j = 0; j < NT; j++) {
            if (i == j) continue;
            int sh = 0;
            int A[3] = {TA[i], TB[i], TC[i]}, B[3] = {TA[j], TB[j], TC[j]};
            for (int p = 0; p < 3; p++) for (int q = 0; q < 3; q++) sh += A[p] == B[q];
            if (sh == 2) P[i] |= 1ULL << j;
        }
    }
    dfs(0, FULL, 0, 0, 0);
    for (int m = 0; m < 40; m++) for (int t = 0; t < 8; t++) for (int top = 0; top < 40; top++)
        for (int j = 0; j < 2; j++) for (int sw = 0; sw < 2; sw++)
            if (counts[m][t][top][j][sw])
                printf("%d %d %d %d %d %llu\n", m, t, top, j, sw, (unsigned long long)counts[m][t][top][j][sw]);
    return 0;
}
