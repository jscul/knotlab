/* Referee R1 of SELVAGE-WALK-20261218-001: my own walk with a drift that depends on L alone (written independently of
   code/lwalk.cpp, from the preregistration's description).
   A write is a birth (L+1) with chance (1 + mu[floor(log2 L)])/2, else a close (L-1); at L <= floor it is a birth.
   Start: L = 3, three seed names in shell 0.  Birth: names += 1, T += 1/L (L after the birth), the name goes to shell
   1 + floor(c*T).  Seed readings alpha(r) = log2[(B(2r)-3)/(B(r)-3)], B(r) = sum_{h<=r} S(h), for 2r <= h_final - 40.
   usage: rwalk <mu table, 33 comma-separated> <floor> <c> <N names> <seed> <histories>
   prints one line per history: h_final L(4M) L(16M) then alpha at r = 16 32 ... 8192 (nan where not read). */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t sm(uint64_t *x) {   /* splitmix64 */
    uint64_t z = (*x += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

int main(int argc, char **argv) {
    if (argc != 7) { fprintf(stderr, "usage\n"); return 2; }
    double mu[33]; int k = 0;
    char *tab = strdup(argv[1]);
    for (char *t = strtok(tab, ","); t && k < 33; t = strtok(NULL, ",")) mu[k++] = atof(t);
    if (k != 33) { fprintf(stderr, "need 33\n"); return 2; }
    const uint64_t floorL = strtoull(argv[2], 0, 10);
    const double c = atof(argv[3]);
    const uint64_t N = strtoull(argv[4], 0, 10), seed = strtoull(argv[5], 0, 10), H = strtoull(argv[6], 0, 10);
    uint64_t thr[33];
    for (int j = 0; j < 33; ++j) {
        double p = (1 + mu[j]) / 2; if (p < 0) p = 0; if (p > 1) p = 1;
        thr[j] = (p >= 1) ? UINT64_MAX : (uint64_t)ldexp(p, 64);
    }
    size_t cap = 1 << 16;
    uint64_t *S = malloc(cap * sizeof *S);
    for (uint64_t rep = 0; rep < H; ++rep) {
        uint64_t st = seed * 0x100000001B3ULL + rep * 7919ULL + 12345ULL;
        memset(S, 0, cap * sizeof *S);
        S[0] = 3;
        uint64_t L = 3, names = 3, hmax = 0, L4 = 0;
        double T = 0;
        while (names < N) {
            int birth;
            if (L <= floorL) birth = 1;
            else birth = sm(&st) < thr[63 - __builtin_clzll(L)];
            if (!birth) { --L; continue; }
            ++L; ++names;
            T += 1.0 / (double)L;
            uint64_t h = 1 + (uint64_t)(c * T);
            if (h >= cap) { size_t nc = cap * 2; while (h >= nc) nc *= 2; S = realloc(S, nc * sizeof *S);
                            memset(S + cap, 0, (nc - cap) * sizeof *S); cap = nc; }
            ++S[h];
            if (h > hmax) hmax = h;
            if (names == 4000000) L4 = L;
        }
        printf("%llu %llu %llu", (unsigned long long)hmax, (unsigned long long)L4, (unsigned long long)L);
        double B = 0; double *cum = malloc((hmax + 1) * sizeof *cum);
        for (uint64_t h = 0; h <= hmax; ++h) { B += (double)S[h]; cum[h] = B; }
        for (uint64_t r = 16; r <= 8192; r *= 2) {
            if (2 * r + 40 < hmax && cum[r] > 3) printf(" %.6f", log2((cum[2 * r] - 3) / (cum[r] - 3)));
            else printf(" nan");
        }
        printf("\n");
        free(cum);
    }
    return 0;
}
