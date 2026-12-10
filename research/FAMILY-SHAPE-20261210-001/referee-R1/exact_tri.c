// Referee R1 (FAMILY-SHAPE): exact count of the stages that are three-part for one fixed split, by knot count.
// Parts X = {0..a-1}, Y = {a..a+b-1}, Z = the rest; knots are drawn from the a*b*c crossing triples.
// Counted: faithful (direct definition: allowed states nonempty; every triple shows its three mixed classes; every
// triple that is not a knot also shows its one-colour class), using every name, single-write (peeling knots that the
// others do not imply reaches the empty stage). States are read up to the global flip (name 0 at 0).
// Search: decide the crossing triples in order; adding knots only removes states, so a class that has vanished stays
// vanished, and a branch is cut as soon as a needed class vanishes (needed: mixed classes always; the one-colour class
// for triples that are not crossing and for crossing triples already left out). Each leaf is rechecked in full.
// A second, independent pass counts with the authors' lemma instead ("faithful iff every unwritten crossing triple is
// one-colour in some state"), with no pruning on mixed classes, so the two counts test the lemma.
// Usage: exact_tri a b c
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define MAXW 64
static int n, NS, W, NT, NC;
static int tri[400][3];            // all triples
static int cross[400];             // crossing triples, as indices into tri
static int iscross[400];
static uint64_t CLS[400][4][MAXW]; // class masks per triple
static int status[400];            // for crossing triples during the search: 0 undecided, 1 knot, 2 left out
static long long cnt[64], cnt_notsw[64], cnt_lemma[64], cnt_lemma_sw[64];
static long long leaves_checked = 0, mismatch_full = 0;
static long long adds[64], rems[64];
static int identity_mode = 0;

static int val(int v, int s) { return v == 0 ? 0 : (s >> (v - 1)) & 1; }

static int nonempty(const uint64_t *x, const uint64_t *y) {
    for (int w = 0; w < W; w++) if (x[w] & y[w]) return 1;
    return 0;
}

static int full_faithful(const uint64_t *S, const int *isknot) {
    int any = 0;
    for (int w = 0; w < W; w++) if (S[w]) any = 1;
    if (!any) return 0;
    for (int u = 0; u < NT; u++) {
        for (int c = 1; c < 4; c++) if (!nonempty(S, CLS[u][c])) return 0;
        if (!isknot[u] && !nonempty(S, CLS[u][0])) return 0;
        if (isknot[u] && nonempty(S, CLS[u][0])) return 0;   // cannot happen; a knot is never one-colour
    }
    return 1;
}

static void states_of(const int *ks, int m, int skip, uint64_t *S) {
    for (int w = 0; w < W; w++) S[w] = ~0ULL;
    if (NS < 64) S[0] = (1ULL << NS) - 1;
    for (int i = 0; i < m; i++) {
        if (i == skip) continue;
        for (int w = 0; w < W; w++) S[w] &= ~CLS[ks[i]][0][w];
    }
}

static int single_write(int *ks, int m) {
    int cur[400], cm = m;
    memcpy(cur, ks, sizeof(int) * m);
    uint64_t S[MAXW];
    while (cm) {
        int keep[400], km = 0, removed = 0;
        for (int i = 0; i < cm; i++) {
            states_of(cur, cm, i, S);
            if (nonempty(S, CLS[cur[i]][0])) removed++;   // not implied by the others: peel it
            else keep[km++] = cur[i];
        }
        if (!removed) return 0;
        memcpy(cur, keep, sizeof(int) * km); cm = km;
    }
    return 1;
}

static void leaf(const uint64_t *S, int m) {
    int used = 0, ks[400], km = 0, isknot[400];
    memset(isknot, 0, sizeof(isknot));
    for (int d = 0; d < NC; d++) if (status[d] == 1) {
        int u = cross[d]; ks[km++] = u; isknot[u] = 1;
        used |= (1 << tri[u][0]) | (1 << tri[u][1]) | (1 << tri[u][2]);
    }
    if (used != (1 << n) - 1) return;
    leaves_checked++;
    if (!full_faithful(S, isknot)) { mismatch_full++; return; }
    if (!single_write(ks, km)) { cnt_notsw[m]++; return; }
    cnt[m]++;
    if (!identity_mode) return;
    // removable knots: not implied by the others, and no name left bare
    int deg[32]; memset(deg, 0, sizeof(deg));
    for (int i = 0; i < km; i++) for (int j = 0; j < 3; j++) deg[tri[ks[i]][j]]++;
    uint64_t T[MAXW];
    for (int i = 0; i < km; i++) {
        int u = ks[i];
        if (deg[tri[u][0]] == 1 || deg[tri[u][1]] == 1 || deg[tri[u][2]] == 1) continue;
        states_of(ks, km, i, T);
        if (nonempty(T, CLS[u][0])) rems[m]++;
    }
    // valid adds: a crossing triple t not written, with K + t faithful (by the lemma, checked exactly above)
    for (int d = 0; d < NC; d++) if (status[d] == 2) {
        int t = cross[d];
        for (int w = 0; w < W; w++) T[w] = S[w] & ~CLS[t][0][w];
        int ok = 1;
        for (int e = 0; e < NC && ok; e++) if (status[e] == 2 && e != d && !nonempty(T, CLS[cross[e]][0])) ok = 0;
        adds[m] += ok;
    }
}

static void dfs(int d, const uint64_t *S, int m) {
    if (d == NC) { leaf(S, m); return; }
    int u = cross[d];
    // leave u out: it must show its one-colour class now (later knots only remove states)
    if (nonempty(S, CLS[u][0])) { status[d] = 2; dfs(d + 1, S, m); }
    // make u a knot
    uint64_t S2[MAXW];
    for (int w = 0; w < W; w++) S2[w] = S[w] & ~CLS[u][0][w];
    status[d] = 1;
    int ok = 1;
    for (int v = 0; v < NT && ok; v++) {
        for (int c = 1; c < 4; c++) if (!nonempty(S2, CLS[v][c])) { ok = 0; break; }
        if (!ok) break;
        if (!iscross[v] && !nonempty(S2, CLS[v][0])) ok = 0;
    }
    for (int e = 0; e < d && ok; e++) if (status[e] == 2 && !nonempty(S2, CLS[cross[e]][0])) ok = 0;
    if (ok) dfs(d + 1, S2, m + 1);
    status[d] = 0;
}

// lemma pass: only the one-colour class of left-out crossing triples is tested
static void dfs_lemma(int d, const uint64_t *S, int m) {
    if (d == NC) {
        int used = 0, ks[400], km = 0;
        for (int e = 0; e < NC; e++) if (status[e] == 1) {
            int u = cross[e]; ks[km++] = u;
            used |= (1 << tri[u][0]) | (1 << tri[u][1]) | (1 << tri[u][2]);
        }
        if (used != (1 << n) - 1) return;
        for (int e = 0; e < NC; e++) if (status[e] == 2 && !nonempty(S, CLS[cross[e]][0])) return;
        cnt_lemma[m]++;
        if (single_write(ks, km)) cnt_lemma_sw[m]++;
        return;
    }
    int u = cross[d];
    if (nonempty(S, CLS[u][0])) { status[d] = 2; dfs_lemma(d + 1, S, m); }
    uint64_t S2[MAXW];
    for (int w = 0; w < W; w++) S2[w] = S[w] & ~CLS[u][0][w];
    status[d] = 1;
    int ok = 1;
    for (int e = 0; e < d && ok; e++) if (status[e] == 2 && !nonempty(S2, CLS[cross[e]][0])) ok = 0;
    if (ok) dfs_lemma(d + 1, S2, m + 1);
    status[d] = 0;
}

int main(int argc, char **argv) {
    int a = atoi(argv[1]), b = atoi(argv[2]), c = atoi(argv[3]);
    n = a + b + c; NS = 1 << (n - 1); W = NS >= 64 ? NS / 64 : 1;
    int part[32];
    for (int v = 0; v < n; v++) part[v] = v < a ? 0 : (v < a + b ? 1 : 2);
    NT = 0; NC = 0;
    for (int x = 0; x < n; x++) for (int y = x + 1; y < n; y++) for (int z = y + 1; z < n; z++) {
        tri[NT][0] = x; tri[NT][1] = y; tri[NT][2] = z;
        iscross[NT] = part[x] != part[y] && part[x] != part[z] && part[y] != part[z];
        if (iscross[NT]) cross[NC++] = NT;
        for (int s = 0; s < NS; s++) {
            int p = val(x, s), q = val(y, s), r = val(z, s);
            int cl = (p == q && q == r) ? 0 : (p == q ? 1 : (p == r ? 2 : 3));
            CLS[NT][cl][s / 64] |= 1ULL << (s % 64);
        }
        NT++;
    }
    uint64_t S[MAXW];
    for (int w = 0; w < W; w++) S[w] = ~0ULL;
    if (NS < 64) S[0] = (1ULL << NS) - 1;
    identity_mode = argc > 4;
    dfs(0, S, 0);
    if (identity_mode) {
        printf("{\"identity\": [");
        for (int m = 0; m < 63; m++) if (cnt[m] && cnt[m + 1])
            printf("[%d, %lld, %lld], ", m, adds[m], rems[m + 1]);
        printf("[]]}\n");
        return 0;
    }
    dfs_lemma(0, S, 0);
    long long tot = 0, totl = 0;
    printf("{\"parts\": [%d, %d, %d], \"crossing\": %d, \"by_m\": {", a, b, c, NC);
    int first = 1;
    for (int m = 0; m < 64; m++) if (cnt[m]) { printf("%s\"%d\": %lld", first ? "" : ", ", m, cnt[m]); first = 0; tot += cnt[m]; }
    printf("}, \"total\": %lld, \"faithful_not_single_write\": {", tot);
    first = 1;
    for (int m = 0; m < 64; m++) if (cnt_notsw[m]) { printf("%s\"%d\": %lld", first ? "" : ", ", m, cnt_notsw[m]); first = 0; }
    printf("}, \"lemma_by_m_single_write\": {");
    first = 1;
    for (int m = 0; m < 64; m++) if (cnt_lemma_sw[m]) { printf("%s\"%d\": %lld", first ? "" : ", ", m, cnt_lemma_sw[m]); first = 0; totl += cnt_lemma_sw[m]; }
    long long tl_all = 0; for (int m = 0; m < 64; m++) tl_all += cnt_lemma[m];
    printf("}, \"lemma_total_single_write\": %lld, \"lemma_total_all\": %lld, \"leaves_rechecked\": %lld, \"leaves_failing_full_recheck\": %lld}\n",
           totl, tl_all, leaves_checked, mismatch_full);
    return 0;
}
