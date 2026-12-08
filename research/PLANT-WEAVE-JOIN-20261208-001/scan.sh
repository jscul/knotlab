cd /home/jscul/p-vs-np-contact-first
for n in 100 200; do for s in $(seq 0 15); do
  timeout 1500 prlimit --as=8589934592 -- .venv/bin/python -B research/PLANT-WEAVE-JOIN-20261208-001/plant.py --seed $s --names $n --stretches 6 2>&1 | grep -v "^wrote" | sed "s/^/s$s n$n /"
done; done
echo SCAN-DONE
