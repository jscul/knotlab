"""Check backward double sections and the causal metadata of saved replays."""

from argparse import ArgumentParser
from collections import Counter
from itertools import product
import json
from pathlib import Path


def mixed(letters):
    return len(set(letters)) == 2


def check_doubles():
    checked = 0
    for doubles in range(1, 4):
        for receipts in product((0, 1), repeat=doubles):
            for remainder in product((0, 1), repeat=6 - 2 * doubles):
                old_words = []
                for orientation in product((0, 1), repeat=doubles):
                    old = list(remainder)
                    for first, parity in zip(orientation, receipts):
                        old.extend((first, first ^ parity ^ 1))
                    old_words.append(old)
                expected = 0 in receipts or mixed(remainder)
                assert all(map(mixed, old_words)) == expected
                old_parity = (sum(remainder) + sum(receipts) + doubles) % 2
                assert all(sum(word) % 2 == old_parity for word in old_words)
                checked += 1
    return checked


def shape(node, parents):
    return "(" + "".join(sorted(shape(parent, parents) for parent in parents[node])) + ")"


def check_panels(path, maximum):
    snapshots = json.loads(path.read_text())
    checked = 0
    for k in range(1, maximum + 1):
        panel_set = snapshots[str(k)]
        assert panel_set["observation_local_birth"] == 21 * k + 40
        observed_shapes = set()
        t = 2 * k + 3
        g = [f"g{i}" for i in range(1, t + 2)]
        h = [f"h{j}" for j in range(1, k + 1)]
        base = 4 * t + 16
        for panel in panel_set["panels"]:
            bits = panel["bits"]
            parents = {name: [] for name in h + g}
            for previous, target in zip(g, g[1:]):
                parents[target].append(previous)
            for j, bit in enumerate(bits, 1):
                parents[g[2 * j + bit]].append(f"h{j}")
            assert {name: sorted(values) for name, values in panel["parents"].items()} == {
                name: sorted(values) for name, values in parents.items()
            }
            births = panel["named_loss_births"]
            assert [births[name] for name in h] == [base + 5 * j + 1 for j in range(k)]
            assert [births[name] for name in g] == [base + 5 * k + 4 * i + 1 for i in range(t + 1)]
            assert panel["literal_cuts_differing_from_zero_history"] == [
                births[name] for named_bit, name in zip(bits, h) if named_bit
            ]
            old_graph = dict(parents)
            del old_graph[g[-1]]
            records = [(g[-2], "terminal", old_graph), (g[-1], "future", parents)]
            for target, field, graph in records:
                end = panel[field]
                assert end["ancestors"] == len(graph) - 1
                assert end["links"] == sum(map(len, graph.values()))
                assert end["direct_parents"] == 1
                assert end["parent_count_multiset_including_target"] == [
                    list(item) for item in sorted(Counter(map(len, graph.values())).items())
                ]
                assert end["unnamed_shape"] == shape(target, graph)
            observed_shapes.add(panel["terminal"]["unnamed_shape"])
            checked += 1
        assert len(observed_shapes) == len(panel_set["panels"]) == 2 ** k
    return checked


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--max-k", type=int, choices=(1, 2, 3), default=3)
    options = parser.parse_args()
    results = Path(__file__).resolve().parents[1] / "replay" / "results.json"
    print(f"Checked {check_doubles()} backward double sections and "
          f"{check_panels(results, options.max_k)} saved causal records.")
