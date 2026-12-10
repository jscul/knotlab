// Exact count of faithful stages with m knots using every name (n names), and of (stage, removable knot) pairs,
// by enumerating every m-set of triples that covers all names. Links gate.c. Usage: ex_level N M
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int faithful(int n, int m, const int *t, long *nsol_out);
void implied(int n, int m, const int *t, int *out);
static int n, M, NT, TR[4096][3];
static uint32_t TM[4096];
static long long stages = 0, removable_pairs = 0, covering = 0, add_pairs = 0;
static int pick[64];
static void leaf(void) {
    int t[198], deg[32] = {0}, imp[64];
    for (int i = 0; i < M; i++) for (int j = 0; j < 3; j++) { t[3 * i + j] = TR[pick[i]][j]; deg[TR[pick[i]][j]]++; }
    covering++;
    if (!faithful(n, M, t, 0)) return;
    stages++;
    implied(n, M, t, imp);
    for (int u = 0; u < NT; u++) {   // valid adds: every unwritten triple whose add keeps the stage faithful
        int dup = 0;
        for (int i = 0; i < M; i++) if (pick[i] == u) dup = 1;
        if (dup) continue;
        t[3 * M] = TR[u][0]; t[3 * M + 1] = TR[u][1]; t[3 * M + 2] = TR[u][2];
        int tt[195];
        // keep the list sorted by nothing in particular: the gate reads knots as a set
        for (int j = 0; j < 3 * M + 3; j++) tt[j] = t[j];
        if (faithful(n, M + 1, tt, 0)) add_pairs++;
    }
    for (int i = 0; i < M; i++)
        if (!imp[i] && deg[t[3 * i]] > 1 && deg[t[3 * i + 1]] > 1 && deg[t[3 * i + 2]] > 1) removable_pairs++;
}
static void rec(int d, int start, uint32_t cov) {
    int unc = n - __builtin_popcount(cov);
    if (unc > 3 * (M - d)) return;
    if (d == M) { leaf(); return; }
    for (int i = start; i < NT; i++) { pick[d] = i; rec(d + 1, i + 1, cov | TM[i]); }
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); M = atoi(argv[2]);
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) {
        TR[NT][0] = a; TR[NT][1] = b; TR[NT][2] = c; TM[NT] = (1u << a) | (1u << b) | (1u << c); NT++;
    }
    rec(0, 0, 0);
    printf("n %d m %d faithful %lld add_pairs %lld a %.6f removable_pairs %lld\n", n, M, stages, add_pairs,
           (double)add_pairs / ((double)stages * (NT - M)), removable_pairs);
    return 0;
}
