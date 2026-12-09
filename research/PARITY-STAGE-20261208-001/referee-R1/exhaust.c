/* Referee R1, PARITY-STAGE-20261208-001: solver-free exhaustive search.
 *
 * Question: on n names, is there a set K of three-name sets (knots, each read as not-all-equal) such that
 *   (a) every three-name set T not in K has all four of its classes present among the solutions
 *       (class = the pattern (x_a^x_b, x_a^x_c), i.e. a word up to the global flip),
 *   (b) every T in K has its three not-all-equal classes present,
 *   (c) the projection of the solutions on S = {0,1,2,3} is exactly the given complement-closed word set?
 * Knots inside S are NOT forbidden here (they are left to the search). No symmetry is broken.
 *
 * States are taken up to the global flip: x_0 = 0, x_v = bit (v-1) of the index. A state set is a bitset.
 * Depth-first over the three-name sets in lexicographic order, branching written / unwritten, with pruning:
 *   - every allowed word on S must still have a live state (live states only shrink as knots are added);
 *   - every non-all-equal class of every three-name set must still be live;
 *   - the all-equal class of every three-name set decided unwritten must still be live;
 *   - every state with a forbidden word on S must be killable by a knot not yet decided (or already killed).
 * Usage: exhaust N WORDS [print]   where WORDS is a comma list of 4-letter words on S (x0 x1 x2 x3).
 * Prints the number of stages found (all of them, every name counted, names in no knot allowed).
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXW 16  /* up to 2^10 states (n <= 11) */
static int n, m, W;
static int tri[200][3];
static uint64_t alleq[200][MAXW], pat[200][4][MAXW], suffix[201][MAXW];
static uint64_t forbidden[MAXW], allowed_mask[16][MAXW], validmask[MAXW];
static int nallowed;
static long long found = 0, nodes = 0;
static int do_print = 0;
static int written[200];

static inline int bitof(int s, int v) { return v == 0 ? 0 : (s >> (v - 1)) & 1; }

static int live_any(const uint64_t *a, const uint64_t *killed) {
    for (int w = 0; w < W; ++w) if (a[w] & ~killed[w]) return 1;
    return 0;
}

static void dfs(int i, uint64_t *killed) {
    ++nodes;
    for (int k = 0; k < nallowed; ++k) if (!live_any(allowed_mask[k], killed)) return;
    for (int t = 0; t < m; ++t) {
        for (int p = 1; p < 4; ++p) if (!live_any(pat[t][p], killed)) return;
        if (t < i && !written[t] && !live_any(pat[t][0], killed)) return;
    }
    for (int w = 0; w < W; ++w) if (forbidden[w] & ~killed[w] & ~suffix[i][w]) return;
    if (i == m) {
        ++found;
        if (do_print) {
            printf("STAGE");
            for (int t = 0; t < m; ++t) if (written[t]) printf(" %d,%d,%d", tri[t][0], tri[t][1], tri[t][2]);
            printf("\n");
        }
        return;
    }
    uint64_t nk[MAXW];
    for (int w = 0; w < W; ++w) nk[w] = killed[w] | alleq[i][w];
    written[i] = 1; dfs(i + 1, nk);
    written[i] = 0; dfs(i + 1, killed);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: exhaust N WORDS [print]\n"); return 2; }
    n = atoi(argv[1]);
    do_print = argc > 3;
    int states = 1 << (n - 1);
    W = (states + 63) / 64;
    if (W > MAXW) { fprintf(stderr, "n too large\n"); return 2; }
    int allowed[16] = {0};
    char *words = strdup(argv[2]);
    for (char *tok = strtok(words, ","); tok; tok = strtok(NULL, ",")) {
        int e = 0;
        for (int j = 0; j < 4; ++j) e |= (tok[j] - '0') << j;   /* bit j = x_j */
        allowed[e] = 1;
    }
    for (int e = 0; e < 16; ++e) if (allowed[e] != allowed[e ^ 15]) { fprintf(stderr, "word set not complement-closed\n"); return 2; }
    memset(validmask, 0, sizeof validmask);
    for (int s = 0; s < states; ++s) validmask[s / 64] |= 1ULL << (s % 64);
    m = 0;
    /* order of the three-name sets: lexicographic, or colex (by largest name) with argv ORDER=colex */
    if (getenv("ORDER") && !strcmp(getenv("ORDER"), "colex")) {
        for (int c = 2; c < n; ++c) for (int b = 1; b < c; ++b) for (int a = 0; a < b; ++a) {
            tri[m][0] = a; tri[m][1] = b; tri[m][2] = c; ++m;
        }
    } else {
        for (int a = 0; a < n; ++a) for (int b = a + 1; b < n; ++b) for (int c = b + 1; c < n; ++c) {
            tri[m][0] = a; tri[m][1] = b; tri[m][2] = c; ++m;
        }
    }
    memset(alleq, 0, sizeof alleq); memset(pat, 0, sizeof pat);
    for (int t = 0; t < m; ++t) for (int s = 0; s < states; ++s) {
        int xa = bitof(s, tri[t][0]), xb = bitof(s, tri[t][1]), xc = bitof(s, tri[t][2]);
        int p = ((xa ^ xb) << 1) | (xa ^ xc);
        pat[t][p][s / 64] |= 1ULL << (s % 64);
        if (p == 0) alleq[t][s / 64] |= 1ULL << (s % 64);
    }
    memset(suffix, 0, sizeof suffix);
    for (int t = m - 1; t >= 0; --t) for (int w = 0; w < W; ++w) suffix[t][w] = suffix[t + 1][w] | alleq[t][w];
    memset(forbidden, 0, sizeof forbidden);
    nallowed = 0;
    for (int e = 0; e < 16; ++e) {
        if (e & 1) continue;   /* x_0 = 0 representatives */
        if (allowed[e]) {
            memset(allowed_mask[nallowed], 0, sizeof allowed_mask[nallowed]);
            for (int s = 0; s < states; ++s) {
                int w = bitof(s, 0) | (bitof(s, 1) << 1) | (bitof(s, 2) << 2) | (bitof(s, 3) << 3);
                if (w == e) allowed_mask[nallowed][s / 64] |= 1ULL << (s % 64);
            }
            ++nallowed;
        }
    }
    for (int s = 0; s < states; ++s) {
        int w = bitof(s, 0) | (bitof(s, 1) << 1) | (bitof(s, 2) << 2) | (bitof(s, 3) << 3);
        if (!allowed[w]) forbidden[s / 64] |= 1ULL << (s % 64);
    }
    uint64_t killed[MAXW];
    memset(killed, 0, sizeof killed);
    for (int w = 0; w < W; ++w) killed[w] = ~validmask[w];   /* padding bits count as dead */
    /* padding bits must not create false liveness: masks only contain valid bits, so this is safe */
    dfs(0, killed);
    printf("n=%d words=%s found=%lld nodes=%lld\n", n, argv[2], found, nodes);
    return 0;
}
