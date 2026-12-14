"""One larger division and a fourth unequal cycle, with complete omission checks."""
import outer
import skew

seed = outer.R.POLICY.seed()
rows, names = outer.plan(4)
rows = outer.replace_receipt_spends(rows, names["exterior_inputs"])
result = outer.inspect(seed, rows, names)
print("division", result["f"]["slot"], result["f"]["actual_losses"],
      result["f"]["cross_leaf_pairs_lost"])
print("children", [(item["slot"], item["actual_losses"]) for item in result["g"].values()])
sequence, watches, parents, ignored = skew.plan(4)
actual, _ = skew.score(seed, sequence, watches, parents, ignored, True)
changed, _ = skew.score(seed, skew.change_phase(sequence), watches, parents, ignored, False)
print("two returns for one", len(sequence), skew.READER.REPLAY.compare_whole(actual[-1], changed[-1]))
