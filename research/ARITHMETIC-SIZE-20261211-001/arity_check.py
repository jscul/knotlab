"""Check the three-place strengthening and the unrestricted exact description."""
from itertools import product
import json
import subprocess
import sys
from time import perf_counter

def excluded(row, names):
    return [('~' if value else '') + name for value, name in zip(row, names)]

def check(names, clauses, private, expected):
    command = [sys.executable, '-B', '-m', 'knotlab', 'check', '--json', '--loops',
               *names[:-1], '--contact', names[-1], '--cnf',
               ';'.join(' '.join(row) for row in clauses)]
    if private:
        command += ['--witnesses', *private]
    r = json.loads(subprocess.check_output(command))
    assert r['is_knot'] and sorted(r['allowed']) == sorted(expected)
    return len(r['allowed'])

def words(n):
    return [''.join(row) for row in product('01', repeat=n)]

def parity(names, bit):
    return [excluded(row, names) for row in product((0, 1), repeat=len(names))
            if sum(row) % 2 != bit]

if __name__ == '__main__':
    start = perf_counter()
    for bit in (0, 1):
        print('triple', bit, check('abc', parity('abc', bit), [],
                                   [w for w in words(3) if w.count('1') % 2 == bit]))
    print('clause', check('abc', [list('abc')], [], words(3)[1:]))
    if '--pilot' not in sys.argv:
        letters = list('abcdefgh')
        aux = list('ijklm')
        chain = []
        carry = letters[0]
        for y, z in zip(letters[1:6], aux, strict=True):
            chain.extend(parity([carry, y, z], 0))
            carry = z
        chain.extend(parity([carry, *letters[-2:]], 1))
        odd = [w for w in words(8) if w.count('1') % 2]
        print('chain', check(letters, chain, aux, odd))
        original = [excluded(bits, letters) for bits in product((0, 1), repeat=8)
                    if sum(bits) % 2 == 0 and 0 < sum(bits) < 8]
        print('original', check(letters, original, [], [*odd, '0'*8, '1'*8]))
        # Private bits are disjoint between clauses. Eliminate per clause.
        count = 0
        for w in words(8):
            possible = True
            for clause in original:
                truth = [bool(int(b)) != l.startswith('~') for l,b in zip(clause,w)]
                def works(z):
                    return ((truth[0] or truth[1] or z[0])
                            and all(not z[i-1] or truth[i+1] or z[i] for i in range(1,5))
                            and (not z[4] or truth[6] or truth[7]))
                local = any(works(z) for z in product((0,1), repeat=5))
                assert local == any(truth)
                possible &= local
            count += possible
            assert possible == (w in odd or len(set(w)) == 1)
        print('private witnesses', count)
    print('seconds', round(perf_counter()-start, 3))
