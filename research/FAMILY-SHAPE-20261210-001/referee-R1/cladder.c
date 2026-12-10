// Referee R1 (FAMILY-SHAPE): own confined ladder, written from the identity, not from ladder_tri.py.
// Stages: single-write faithful stages using every name whose knots are all crossing triples of one fixed split
// X | Y | Z (sizes a <= b <= c, X = names 0..a-1, Y = the next b, Z = the rest). Pairs (K, t) counted both ways:
//   N(m) (T - m) a(m) = N(m+1) (m+1) r(m+1),  T = a b c,
// a(m) = mean share of unwritten crossing triples whose add keeps the stage faithful (every unwritten triple of the
// sampled stage is tested, not a sample of them), r(m) = mean share of knots that are not implied by the others and
// leave no name bare. Faithfulness of a three-part stage is tested by the lemma "every unwritten crossing triple is
// one-colour in some allowed state" (proved by hand; checked exhaustively at 6 and 9 names by exact_tri.c), and every
// sampled stage, plus one valid and one invalid add per sample, is rechecked by the full definition over all triples.
// Each level is sampled by a fixed-count swap chain (uniform knot out, uniform crossing triple in; symmetric), started
// from a uniformly chosen valid add to the last stage of the level below. Base: level c, given as log2 on the command
// line (computed exactly in Python). Stops 15 bits below the best level or when no add is valid.
// States are read up to the global flip (name 0 at 0), as bitsets over 2^(n-1) states.
// Usage: cladder a b c seed burn samples every log2base out.json
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int n, NS, W, T;
static int ta[4096], tb[4096], tc[4096];
static uint64_t *VAL, *NAE, *PRE, *SUF, *S1, *S2;
static uint64_t lastmask;
static int K[4096], m, have[4096], deg[32];
static uint64_t rs;
static uint64_t rnd(void) { uint64_t z = (rs += 0x9e3779b97f4a7c15ULL); z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static int rint_(int k) { return (int)(rnd() % (uint64_t)k); }

static uint32_t *SOL; static long L; static int LW; static uint64_t *COL; static uint64_t llm;
static long full_fail = 0, full_checks = 0;

static void recompute(void) {
    for (int w = 0; w < W; w++) PRE[w] = ~0ULL;
    PRE[W - 1] &= lastmask;
    for (int i = 0; i < m; i++) { uint64_t *p = PRE + (size_t)i * W, *q = PRE + (size_t)(i + 1) * W, *x = NAE + (size_t)K[i] * W; for (int w = 0; w < W; w++) q[w] = p[w] & x[w]; }
    for (int w = 0; w < W; w++) SUF[(size_t)m * W + w] = ~0ULL;
    SUF[(size_t)m * W + W - 1] &= lastmask;
    for (int i = m - 1; i >= 0; i--) { uint64_t *p = SUF + (size_t)(i + 1) * W, *q = SUF + (size_t)i * W, *x = NAE + (size_t)K[i] * W; for (int w = 0; w < W; w++) q[w] = p[w] & x[w]; }
}

static void columns(const uint64_t *S) {
    L = 0;
    for (int w = 0; w < W; w++) { uint64_t x = S[w]; while (x) { SOL[L++] = (uint32_t)(w * 64 + __builtin_ctzll(x)); x &= x - 1; } }
    LW = (int)((L + 63) / 64); if (LW == 0) LW = 1;
    memset(COL, 0, (size_t)n * LW * 8);
    for (long j = 0; j < L; j++) { uint32_t s = SOL[j]; for (int v = 1; v < n; v++) if ((s >> (v - 1)) & 1) COL[(size_t)v * LW + j / 64] |= 1ULL << (j % 64); }
    llm = (L % 64) ? ((1ULL << (L % 64)) - 1) : ~0ULL;
}

// one-colour state for name triple (x,y,z) among the current columns
static int mono_col(int x, int y, int z) {
    const uint64_t *A = COL + (size_t)x * LW, *B = COL + (size_t)y * LW, *C = COL + (size_t)z * LW;
    for (int w = 0; w < LW; w++) { uint64_t msk = (w == LW - 1) ? llm : ~0ULL; if (~(A[w] ^ B[w]) & ~(A[w] ^ C[w]) & msk) return 1; }
    return 0;
}

// gate by the lemma on state set S for the stage whose written flags are wr[] (crossing triples)
static int gate(const uint64_t *S, const int *wr) {
    columns(S);
    if (L == 0) return 0;
    for (int u = 0; u < T; u++) if (!wr[u] && !mono_col(ta[u], tb[u], tc[u])) return 0;
    return 1;
}

// full definition over all triples on state set S; isknot over crossing triple index; returns 1 if faithful
static int full(const uint64_t *S, const int *wr) {
    columns(S);
    full_checks++;
    if (L == 0) return 0;
    static int kn[32][32][32];
    memset(kn, 0, sizeof(kn));
    for (int u = 0; u < T; u++) if (wr[u]) kn[ta[u]][tb[u]][tc[u]] = 1;
    for (int x = 0; x < n; x++) for (int y = x + 1; y < n; y++) for (int z = y + 1; z < n; z++) {
        unsigned need = kn[x][y][z] ? 14u : 15u, seen = 0;
        const uint64_t *A = COL + (size_t)x * LW, *B = COL + (size_t)y * LW, *C = COL + (size_t)z * LW;
        for (int w = 0; w < LW && (seen & need) != need; w++) {
            uint64_t msk = (w == LW - 1) ? llm : ~0ULL, ab = A[w] ^ B[w], ac = A[w] ^ C[w];
            if (~ab & ~ac & msk) seen |= 1;
            if (~ab & ac & msk) seen |= 2;
            if (ab & ~ac & msk) seen |= 4;
            if (ab & ac & msk) seen |= 8;
        }
        if ((seen & need) != need) return 0;
        if (kn[x][y][z] && (seen & 1)) return 0;
    }
    return 1;
}

static long prop = 0, acc = 0;
static double RMIN = 40;
static void swap_move(void) {
    prop++;
    int i = rint_(m), t = rint_(T), k = K[i];
    if (have[t]) return;
    int nm[3] = {ta[k], tb[k], tc[k]};
    for (int j = 0; j < 3; j++) if (deg[nm[j]] == 1 && nm[j] != ta[t] && nm[j] != tb[t] && nm[j] != tc[t]) return;
    uint64_t *p = PRE + (size_t)i * W, *q = SUF + (size_t)(i + 1) * W, *x = NAE + (size_t)t * W;
    for (int w = 0; w < W; w++) S1[w] = p[w] & q[w] & x[w];
    have[k] = 0; have[t] = 1;
    if (!gate(S1, have)) { have[k] = 1; have[t] = 0; return; }
    K[i] = t; deg[ta[k]]--; deg[tb[k]]--; deg[tc[k]]--; deg[ta[t]]++; deg[tb[t]]++; deg[tc[t]]++;
    recompute(); acc++;
}

static int valid_list[4096], nvalid, invalid_one;
static double add_share(void) {
    // S of the whole stage is PRE[m]
    int U[4096], nu = 0;
    for (int u = 0; u < T; u++) if (!have[u]) U[nu++] = u;
    columns(PRE + (size_t)m * W);
    // per unwritten u: one-colour columns; per t: mixed columns
    int LWl = LW; uint64_t lm = llm;
    uint64_t *MONO = malloc((size_t)nu * LWl * 8), *MIX = malloc((size_t)nu * LWl * 8);
    for (int i = 0; i < nu; i++) {
        int u = U[i];
        const uint64_t *A = COL + (size_t)ta[u] * LWl, *B = COL + (size_t)tb[u] * LWl, *C = COL + (size_t)tc[u] * LWl;
        for (int w = 0; w < LWl; w++) { uint64_t msk = (w == LWl - 1) ? lm : ~0ULL, ab = A[w] ^ B[w], ac = A[w] ^ C[w];
            MONO[(size_t)i * LWl + w] = ~ab & ~ac & msk; MIX[(size_t)i * LWl + w] = (ab | ac) & msk; }
    }
    nvalid = 0; invalid_one = -1;
    for (int i = 0; i < nu; i++) {
        int ok = 1;
        for (int j = 0; j < nu && ok; j++) {
            if (j == i) continue;
            int hit = 0;
            const uint64_t *P = MIX + (size_t)i * LWl, *Q = MONO + (size_t)j * LWl;
            for (int w = 0; w < LWl; w++) if (P[w] & Q[w]) { hit = 1; break; }
            if (!hit) ok = 0;
        }
        if (ok) valid_list[nvalid++] = U[i]; else if (invalid_one < 0 || rint_(2)) invalid_one = U[i];
    }
    free(MONO); free(MIX);
    return (double)nvalid / nu;
}

static double removable_share(void) {
    int r = 0;
    for (int i = 0; i < m; i++) {
        int k = K[i];
        if (deg[ta[k]] == 1 || deg[tb[k]] == 1 || deg[tc[k]] == 1) continue;
        uint64_t *p = PRE + (size_t)i * W, *q = SUF + (size_t)(i + 1) * W, *x = NAE + (size_t)k * W;
        for (int w = 0; w < W; w++) if (p[w] & q[w] & ~x[w]) { r++; break; }
    }
    return (double)r / m;
}

int main(int argc, char **argv) {
    int a = atoi(argv[1]), b = atoi(argv[2]), c = atoi(argv[3]);
    rs = strtoull(argv[4], 0, 10) * 0x2545F4914F6CDD1DULL + 12345;
    int burn = atoi(argv[5]), samples = atoi(argv[6]), every = atoi(argv[7]);
    double base = atof(argv[8]);
    FILE *out = fopen(argv[9], "w");
    if (argc > 10) RMIN = atof(argv[10]);
    n = a + b + c; NS = 1 << (n - 1); W = NS >= 64 ? NS / 64 : 1; lastmask = NS >= 64 ? ~0ULL : ((1ULL << NS) - 1);
    T = 0;
    for (int x = 0; x < a; x++) for (int y = a; y < a + b; y++) for (int z = a + b; z < n; z++) { ta[T] = x; tb[T] = y; tc[T] = z; T++; }
    VAL = calloc((size_t)n * W, 8);
    for (int v = 1; v < n; v++) for (int s = 0; s < NS; s++) if ((s >> (v - 1)) & 1) VAL[(size_t)v * W + s / 64] |= 1ULL << (s % 64);
    NAE = malloc((size_t)T * W * 8);
    for (int u = 0; u < T; u++) { uint64_t *A = VAL + (size_t)ta[u] * W, *B = VAL + (size_t)tb[u] * W, *C = VAL + (size_t)tc[u] * W;
        for (int w = 0; w < W; w++) NAE[(size_t)u * W + w] = ((A[w] ^ B[w]) | (A[w] ^ C[w])); NAE[(size_t)u * W + W - 1] &= lastmask; }
    PRE = malloc((size_t)(T + 1) * W * 8); SUF = malloc((size_t)(T + 1) * W * 8);
    S1 = malloc((size_t)W * 8); S2 = malloc((size_t)W * 8);
    SOL = malloc(sizeof(uint32_t) * NS); COL = malloc((size_t)n * (NS / 64 + 1) * 8);
    // base stage: each z in one knot with a pair (x, y), X and Y covered (random surjective choice)
    int ok;
    do {
        ok = 1; int cx[32] = {0}, cy[32] = {0};
        m = 0; memset(have, 0, sizeof(have));
        for (int z = a + b; z < n; z++) { int x = rint_(a), y = a + rint_(b); cx[x] = 1; cy[y - a] = 1;
            int u = (x * b + (y - a)) * c + (z - a - b); K[m++] = u; have[u] = 1; }
        for (int x = 0; x < a; x++) if (!cx[x]) ok = 0;
        for (int y = 0; y < b; y++) if (!cy[y]) ok = 0;
    } while (!ok);
    memset(deg, 0, sizeof(deg));
    for (int i = 0; i < m; i++) { deg[ta[K[i]]]++; deg[tb[K[i]]]++; deg[tc[K[i]]]++; }
    recompute();
    if (!full(PRE + (size_t)m * W, have)) { fprintf(stderr, "base stage not faithful\n"); return 1; }
    int base_m = m;
    double logN[4096], A[4096], R[4096], best = base;
    logN[m] = base;
    fprintf(out, "{\"parts\": [%d, %d, %d], \"T\": %d, \"burn\": %d, \"samples\": %d, \"every\": %d, \"levels\": [\n", a, b, c, T, burn, samples, every);
    int firstlvl = 1;
    while (1) {
        prop = acc = 0;
        for (int s = 0; s < burn; s++) swap_move();
        double sa = 0, sr = 0, sL = 0;
        for (int s = 0; s < samples; s++) {
            for (int e = 0; e < every; e++) swap_move();
            // full recheck of the stage, and of one valid and one invalid add
            if (!full(PRE + (size_t)m * W, have)) full_fail++;
            sL += (double)L;
            sa += add_share();
            sr += removable_share();
            if (s < 3) {
                if (nvalid) { int t = valid_list[rint_(nvalid)]; uint64_t *x = NAE + (size_t)t * W, *p = PRE + (size_t)m * W;
                    for (int w = 0; w < W; w++) S2[w] = p[w] & x[w]; have[t] = 1; if (!full(S2, have)) full_fail++; have[t] = 0; }
                if (invalid_one >= 0) { int t = invalid_one; uint64_t *x = NAE + (size_t)t * W, *p = PRE + (size_t)m * W;
                    for (int w = 0; w < W; w++) S2[w] = p[w] & x[w]; have[t] = 1; if (full(S2, have)) full_fail++; have[t] = 0; }
            }
        }
        // few knots are removable just above the base: keep sampling r until RMIN removable knots are seen
        long nr = samples; double seen = sr * m;
        while (m > base_m && seen < RMIN && nr < 40L * samples) {
            for (int e = 0; e < every; e++) swap_move();
            double x = removable_share(); sr += x; seen += x * m; nr++;
        }
        A[m] = sa / samples; R[m] = sr / nr;
        if (m > base_m) {
            logN[m] = logN[m - 1] + log2((T - (m - 1)) * A[m - 1]) - log2(m * R[m]);
            if (logN[m] > best) best = logN[m];
        }
        fprintf(out, "%s{\"m\": %d, \"a\": %.6f, \"r\": %.6f, \"r_samples\": %ld, \"logN\": %.4f, \"swap_accept\": %.5f, \"mean_states\": %.1f, \"full_fail\": %ld}",
                firstlvl ? "" : ",\n", m, A[m], R[m], nr, logN[m], prop ? (double)acc / prop : 0.0, sL / samples, full_fail);
        fflush(out); firstlvl = 0;
        fprintf(stderr, "%d %d a=%.4f r=%.4f logN=%.2f acc=%.4f states=%.0f fails=%ld\n", n, m, A[m], R[m], logN[m], prop ? (double)acc / prop : 0.0, sL / samples, full_fail);
        if (logN[m] < best - 15.0 || A[m] == 0) break;
        // step up by a uniformly chosen valid add to the current stage (valid_list is from the last sample)
        add_share();
        if (!nvalid) break;
        int t = valid_list[rint_(nvalid)];
        K[m++] = t; have[t] = 1; deg[ta[t]]++; deg[tb[t]]++; deg[tc[t]]++;
        recompute();
    }
    double peak = -1e9; for (int k = base_m; k <= m; k++) if (logN[k] > peak) peak = logN[k];
    double s = 0; for (int k = base_m; k <= m; k++) s += pow(2.0, logN[k] - peak);
    fprintf(out, "\n], \"log2_one_split\": %.4f, \"full_checks\": %ld, \"full_fail\": %ld}\n", peak + log2(s), full_checks, full_fail);
    fclose(out);
    fprintf(stderr, "one split %.3f full checks %ld fails %ld\n", peak + log2(s), full_checks, full_fail);
    return 0;
}
