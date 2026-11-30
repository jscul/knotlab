import sys, json
args = sys.argv[1:]
sys.argv = ["x"]
sys.path.insert(0, "/home/jscul/p-vs-np-contact-first/research/SIX-CHAIN-20261130-001")
import sixchain as sc
n, start, seed, steps = int(args[0]), args[1], int(args[2]), int(args[3])
r = sc.chain(n, start, seed, steps, 50, four_every=0)
json.dump(r, open(f"/tmp/claude-1000/-home-jscul-p-vs-np-contact-first/797faf7a-cbe6-562f-a06b-98045856510f/scratchpad/chain/mix_{n}_{start}_{seed}.json", "w"))
print(n, start, seed, r["stats"], r["seconds"])
