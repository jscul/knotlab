// Exercise the exact marked-word search on complete, externally supplied rosters.
#define main marked_word_main
#include "pattern_fourth_language.cpp"
#undef main
#include <iostream>

int main() {
    initialise();
    suffix = minimal_suffix(9);
    int end;
    while (std::cin >> end) {
        Head head;
        for (int &color : head) std::cin >> color;
        int id = legal_head(head) ? at_head(head) : -1;
        int old = head[3] + 5 * head[4];
        int previous = head[5] + 5 * head[6];
        for (int t = 2; t <= end; ++t) {
            int x, y;
            std::cin >> x >> y;
            int next_pair = x + 5 * y;
            if (!legal_step(old, previous, next_pair)) id = -1;
            id = advance(id, x + 4 * y);
            old = previous;
            previous = next_pair;
        }
        std::cout << "roster " << accepts(id) << '\n';
    }
    return 0;
}
