// Referee R1 (FAMILY-SHAPE): at n names (n <= 7), over every set of triples using every name: how many are faithful,
// how many hold F5 = {abc, abd, cde} (5 distinct names), how many hold F4 = {abc, abd, bcd}, how many are F5-free,
// and how many faithful sets hold F5 or F4. Faithful by the direct definition (states up to the global flip).
// Usage: f5_census n
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static int n, NT, NS;
static int tr[64][3];
static uint64_t CL[64][4][2];   // NS <= 64 for n <= 7

static int idx(int a, int b, int c) {
    int t[3] = {a, b, c};
    for (int i = 0; i < 3; i++) for (int j = i + 1; j < 3; j++) if (t[j] < t[i]) { int x = t[i]; t[i] = t[j]; t[j] = x; }
    for (int u = 0; u < NT; u++) if (tr[u][0] == t[0] && tr[u][1] == t[1] && tr[u][2] == t[2]) return u;
    return -1;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); NS = 1 << (n - 1);
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) { tr[NT][0] = a; tr[NT][1] = b; tr[NT][2] = c; NT++; }
    for (int u = 0; u < NT; u++) for (int s = 0; s < NS; s++) {
        int v[3]; for (int j = 0; j < 3; j++) v[j] = tr[u][j] == 0 ? 0 : (s >> (tr[u][j] - 1)) & 1;
        int cl = (v[0] == v[1] && v[1] == v[2]) ? 0 : (v[0] == v[1] ? 1 : (v[0] == v[2] ? 2 : 3));
        CL[u][cl][s / 64] |= 1ULL << (s % 64);
    }
    // list F5 and F4 copies as masks over triples (NT <= 35 at n = 7, so 64-bit masks)
    static uint64_t F5[200000], F4[2000]; int n5 = 0, n4 = 0;
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++)          // shared pair {a, b}
        for (int c = 0; c < n; c++) for (int d = c + 1; d < n; d++) for (int e = 0; e < n; e++) {
            if (c == a || c == b || d == a || d == b || e == a || e == b || e == c || e == d) continue;
            F5[n5++] = (1ULL << idx(a, b, c)) | (1ULL << idx(a, b, d)) | (1ULL << idx(c, d, e));
        }
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) for (int d = c + 1; d < n; d++) {
        int q[4] = {a, b, c, d};
        for (int skip = 0; skip < 4; skip++) {      // three of the four triples on {a,b,c,d}
            uint64_t msk = 0;
            for (int s2 = 0; s2 < 4; s2++) if (s2 != skip) { int r[3], k = 0; for (int j = 0; j < 4; j++) if (j != s2) r[k++] = q[j]; msk |= 1ULL << idx(r[0], r[1], r[2]); }
            F4[n4++] = msk;
        }
    }
    long long tp_f5free = 0, tp_faithful = 0;
    long long all = 0, faithful = 0, f5free = 0, f4f5free = 0, faith_f5 = 0, faith_f4 = 0, faith_three_part = 0;
    uint64_t full = (NT == 64) ? ~0ULL : ((1ULL << NT) - 1);
    for (uint64_t mask = 1; mask <= full; mask++) {
        int used = 0;
        for (int u = 0; u < NT; u++) if (mask >> u & 1) used |= (1 << tr[u][0]) | (1 << tr[u][1]) | (1 << tr[u][2]);
        if (used != (1 << n) - 1) continue;
        all++;
        int h5 = 0, h4 = 0;
        for (int i = 0; i < n5 && !h5; i++) if ((mask & F5[i]) == F5[i]) h5 = 1;
        for (int i = 0; i < n4 && !h4; i++) if ((mask & F4[i]) == F4[i]) h4 = 1;
        int tp = 0;
        if (!h5) {
            f5free++;
            int col[8]; int tot = 1; for (int i = 0; i < n; i++) tot *= 3;
            for (int code = 0; code < tot && !tp; code++) {
                int x = code; for (int i = 0; i < n; i++) { col[i] = x % 3; x /= 3; }
                int good = 1;
                for (int u = 0; u < NT && good; u++) if (mask >> u & 1) {
                    int p = col[tr[u][0]], q = col[tr[u][1]], r = col[tr[u][2]];
                    if (p == q || p == r || q == r) good = 0;
                }
                tp = good;
            }
            tp_f5free += tp;
        }
        if (!h5 && !h4) f4f5free++;
        uint64_t S[2] = {~0ULL, ~0ULL};
        if (NS < 64) S[0] = (1ULL << NS) - 1, S[1] = 0; else S[1] = 0;
        for (int u = 0; u < NT; u++) if (mask >> u & 1) { S[0] &= ~CL[u][0][0]; S[1] &= ~CL[u][0][1]; }
        int ok = (S[0] | S[1]) != 0;
        for (int u = 0; u < NT && ok; u++) {
            for (int c = 1; c < 4; c++) if (!((S[0] & CL[u][c][0]) | (S[1] & CL[u][c][1]))) { ok = 0; break; }
            if (ok && !(mask >> u & 1) && !((S[0] & CL[u][0][0]) | (S[1] & CL[u][0][1]))) ok = 0;
        }
        if (!ok) continue;
        faithful++;
        if (h5) faith_f5++;
        tp_faithful += tp;
        if (h4) faith_f4++;
    }
    printf("{\"n\": %d, \"sets_using_every_name\": %lld, \"faithful\": %lld, \"F5_free\": %lld, \"F4_and_F5_free\": %lld, \"faithful_holding_F5\": %lld, \"faithful_holding_F4\": %lld, \"three_part_among_F5_free\": %lld, \"three_part_among_faithful\": %lld}\n",
           n, all, faithful, f5free, f4f5free, faith_f5, faith_f4, tp_f5free, tp_faithful);
    return 0;
}
