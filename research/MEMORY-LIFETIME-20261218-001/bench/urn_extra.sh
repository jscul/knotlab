cd /home/jscul/p-vs-np-contact-first
B=research/MEMORY-LIFETIME-20261218-001/bench
for b in 1 2; do for s in $(seq 1001 1032); do
  systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B $B/cont.py --branch $b --seed $s --horizon 500 --every 100 --out $B/out/urn_extra/cont_b${b}_s${s}.json > /dev/null 2>&1 &
  while [ "$(jobs -rp | wc -l)" -ge 8 ]; do sleep 1; done
done; done; wait; echo done
