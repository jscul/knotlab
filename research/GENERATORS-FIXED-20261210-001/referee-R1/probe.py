from chainlib import Chain
stream = Chain(4, [], [(0,2,5),(0,5,6),(1,5,7),(2,4,7),(3,6,7)])
line = Chain(3, [], [(1,4,5),(2,3,5),(0,3,4)])
for nm, c in [('stream', stream), ('line', line)]:
    print(nm, 'nb', c.nb, 'extends', c.extends, 'index', c.index, 'period', c.period, 'edges', int(c.M.sum()))
