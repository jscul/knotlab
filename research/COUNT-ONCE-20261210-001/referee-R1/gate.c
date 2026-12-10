// Referee R1's own whole-stage faithfulness test, by exhaustive allowed-state bitsets (n <= 20).
// States are read up to the global flip: name 0 is 0, name v > 0 is bit v-1 of the state index.
// faithful(): every triple shows its three mixed classes in the allowed states, and every triple that is not a
// knot shows its one-colour class too (knots cannot). Names not held by any knot are not checked here.
// implied(): for each knot, whether the other knots imply it (no allowed state of the others is one-colour on it).
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static int cur_n = -1, NS, W;
static uint64_t *VAL = 0;          // VAL[v*W + w]: states (in word w) where name v is 1
static uint64_t *S = 0, *PRE = 0, *SUF = 0, *COL = 0;
static int pre_cap = 0;
static uint32_t *SOL = 0;
static uint8_t KN[32][32][32];

static void setup(int n) {
    if (n == cur_n) return;
    cur_n = n; NS = 1 << (n - 1); W = NS >= 64 ? NS / 64 : 1;
    free(VAL); free(S); free(SOL); free(COL);
    VAL = calloc((size_t)n * W, 8); S = calloc(W, 8); SOL = malloc(sizeof(uint32_t) * NS);
    COL = calloc((size_t)n * (NS / 64 + 1), 8);
    for (int v = 1; v < n; v++)
        for (int s = 0; s < NS; s++)
            if ((s >> (v - 1)) & 1) VAL[(size_t)v * W + s / 64] |= 1ULL << (s % 64);
}

static inline uint64_t lastmask(void) { return NS >= 64 ? ~0ULL : ((1ULL << NS) - 1); }

static void compute_S(int m, const int *t, uint64_t *out) {
    for (int w = 0; w < W; w++) out[w] = ~0ULL;
    out[W - 1] &= lastmask();
    for (int i = 0; i < m; i++) {
        const uint64_t *A = VAL + (size_t)t[3 * i] * W, *B = VAL + (size_t)t[3 * i + 1] * W, *C = VAL + (size_t)t[3 * i + 2] * W;
        for (int w = 0; w < W; w++) out[w] &= (A[w] ^ B[w]) | (A[w] ^ C[w]);
    }
}

// returns 1 if faithful; 0 if not. nsol_out receives the number of allowed states up to the flip.
int faithful(int n, int m, const int *t, long *nsol_out) {
    setup(n);
    compute_S(m, t, S);
    long L = 0;
    for (int w = 0; w < W; w++) {
        uint64_t x = S[w];
        while (x) { SOL[L++] = (uint32_t)(w * 64 + __builtin_ctzll(x)); x &= x - 1; }
    }
    if (nsol_out) *nsol_out = L;
    if (!L) return 0;
    int LW = (int)((L + 63) / 64);
    memset(COL, 0, (size_t)n * LW * 8);
    for (long j = 0; j < L; j++) {
        uint32_t s = SOL[j];
        for (int v = 1; v < n; v++)
            if ((s >> (v - 1)) & 1) COL[(size_t)v * LW + j / 64] |= 1ULL << (j % 64);
    }
    uint64_t lm = (L % 64) ? ((1ULL << (L % 64)) - 1) : ~0ULL;
    for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) for (int c = 0; c < n; c++) KN[a][b][c] = 0;
    for (int i = 0; i < m; i++) KN[t[3 * i]][t[3 * i + 1]][t[3 * i + 2]] = 1;
    for (int a = 0; a < n; a++)
        for (int b = a + 1; b < n; b++)
            for (int c = b + 1; c < n; c++) {
                unsigned need = KN[a][b][c] ? 14u : 15u;   // bit0 one-colour, bit1 a=b!=c, bit2 a=c!=b, bit3 b=c!=a
                unsigned seen = 0;
                const uint64_t *A = COL + (size_t)a * LW, *B = COL + (size_t)b * LW, *C = COL + (size_t)c * LW;
                for (int w = 0; w < LW && (seen & need) != need; w++) {
                    uint64_t msk = (w == LW - 1) ? lm : ~0ULL;
                    uint64_t ab = A[w] ^ B[w], ac = A[w] ^ C[w];
                    if (~ab & ~ac & msk) seen |= 1;
                    if (~ab & ac & msk) seen |= 2;
                    if (ab & ~ac & msk) seen |= 4;
                    if (ab & ac & msk) seen |= 8;
                }
                if ((seen & need) != need) return 0;
            }
    return 1;
}

// out[i] = 1 when knot i is implied by the other knots.
void implied(int n, int m, const int *t, int *out) {
    setup(n);
    if (m + 1 > pre_cap) {
        free(PRE); free(SUF); pre_cap = m + 1;
        PRE = malloc((size_t)pre_cap * W * 8); SUF = malloc((size_t)pre_cap * W * 8);
    }
    for (int w = 0; w < W; w++) PRE[w] = ~0ULL;
    PRE[W - 1] &= lastmask();
    for (int i = 0; i < m; i++) {
        const uint64_t *A = VAL + (size_t)t[3 * i] * W, *B = VAL + (size_t)t[3 * i + 1] * W, *C = VAL + (size_t)t[3 * i + 2] * W;
        for (int w = 0; w < W; w++) PRE[(size_t)(i + 1) * W + w] = PRE[(size_t)i * W + w] & ((A[w] ^ B[w]) | (A[w] ^ C[w]));
    }
    for (int w = 0; w < W; w++) SUF[(size_t)m * W + w] = ~0ULL;
    SUF[(size_t)m * W + W - 1] &= lastmask();
    for (int i = m - 1; i >= 0; i--) {
        const uint64_t *A = VAL + (size_t)t[3 * i] * W, *B = VAL + (size_t)t[3 * i + 1] * W, *C = VAL + (size_t)t[3 * i + 2] * W;
        for (int w = 0; w < W; w++) SUF[(size_t)i * W + w] = SUF[(size_t)(i + 1) * W + w] & ((A[w] ^ B[w]) | (A[w] ^ C[w]));
    }
    for (int i = 0; i < m; i++) {
        const uint64_t *A = VAL + (size_t)t[3 * i] * W, *B = VAL + (size_t)t[3 * i + 1] * W, *C = VAL + (size_t)t[3 * i + 2] * W;
        int imp = 1;
        for (int w = 0; w < W; w++)
            if (PRE[(size_t)i * W + w] & SUF[(size_t)(i + 1) * W + w] & ~(A[w] ^ B[w]) & ~(A[w] ^ C[w])) { imp = 0; break; }
        out[i] = imp;
    }
}
