"""Independent named-table test of the site substitution and one-zero rewiring."""
from argparse import ArgumentParser
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1]/"TWO-COUNTS-20261212-001/reduced"
sys.path.insert(0,str(OLD))
from shapes import C,P,all_shapes
from test import missing

spec = spec_from_file_location("new_reduced_shapes", HERE.parent/"price/shapes.py")
new = module_from_spec(spec)
spec.loader.exec_module(new)


class Named:
    def __init__(self,shape):
        self.kind,self.neighbors,self.names = {},{},{}
        self.next_site = 0

        def visit(node,parent,first):
            loc = self.site(node[1],list(range(first,first+node[2])))
            if parent is not None:
                self.join(loc,parent)
            first += node[2]
            for child in node[3]:
                first = visit(child,loc,first)
            return first

        assert visit(shape,None,0)==shape[0]

    def site(self,kind,names):
        loc = self.next_site
        self.next_site += 1
        self.kind[loc] = kind
        self.names[loc] = names
        self.neighbors[loc] = set()
        return loc

    def join(self,a,b):
        assert b not in self.neighbors[a] and a!=b
        self.neighbors[a].add(b)
        self.neighbors[b].add(a)

    def cut(self,a,b):
        self.neighbors[a].remove(b)
        self.neighbors[b].remove(a)

    def leaves(self,start,parent):
        return (self.names[start]+[name for i in self.neighbors[start]-{parent}
                                  for name in self.leaves(i,start)])

    def helpers(self):
        return {tuple(sorted(self.names[i])) for i in self.kind if self.kind[i]==C
                and len(self.names[i])==6 and len(self.neighbors[i])==1}

    def replace(self,i):
        switching = [j for j in self.neighbors[i] if len(self.leaves(j,i))%2]
        if len(self.names[i])+len(switching)!=2:
            return False
        p = self.site(P,self.names[i])
        self.names[i] = []
        self.join(p,i)
        for q in switching:
            self.cut(i,q)
            if self.kind[q]==C:
                self.join(p,q)
            else:
                self.names[p].extend(self.names[q])
                for v in sorted(self.neighbors[q]):
                    self.cut(q,v)
                    self.join(p,v)
                del self.neighbors[q],self.names[q],self.kind[q]
        assert len(self.neighbors[i]) in (3,4)
        return True

    def one_zero_paths(self):
        todo = {v for v,k in self.kind.items() if k==C and
                not self.names[v] and len(self.neighbors[v])==3}
        larger=0
        while todo:
            root = min(todo)
            cluster,stack = {root},[root]
            todo.remove(root)
            while stack:
                curr = stack.pop()
                add = self.neighbors[curr]&todo
                todo-=add
                cluster.update(add)
                stack.extend(add)
            if len(cluster)==1:
                continue
            larger+=1
            outside = [(len(self.leaves(q,v)), tuple(sorted(self.leaves(q,v))), q)
                       for v in cluster for q in self.neighbors[v]-cluster]
            ports = [q for _,__,q in sorted(outside)]
            order = sorted(cluster)
            assert len(ports)==len(order)+2
            for v in order:
                for w in list(self.neighbors[v]):
                    self.cut(v,w)
            for v,w in zip(order,order[1:]):
                self.join(v,w)
            positions = [order[0],*order,order[-1]]
            for v,q in zip(positions,ports,strict=True):
                self.join(v,q)
        return larger

    def encoding(self,loc,parent=None):
        branches = sorted(self.encoding(ch,loc) for ch in self.neighbors[loc]-{parent})
        names = tuple(sorted(self.names[loc]))+tuple(n for _,letters in branches for n in letters)
        return ((len(names),self.kind[loc],len(self.names[loc]),tuple(s for s,_ in branches)),names)


def compare(n):
    allowed = set(new.generate(n))
    counts = Counter()
    for old in all_shapes(n):
        counts["original"]+=1
        tree=Named(old)
        tags=tree.helpers()
        counts["with helper"]+=bool(tags)
        counts["with two helpers"]+=len(tags)>=2
        changed=sum(tree.replace(v) for v in list(tree.kind) if tree.kind.get(v)==C)
        counts["shapes rewritten"]+=bool(changed)
        counts["one-zero groups repathed"]+=tree.one_zero_paths()
        assert tree.helpers()==tags
        for v in tree.kind:
            equivalent,names=tree.encoding(v)
            if equivalent in allowed:
                break
        else:
            raise AssertionError(("missing normalized description",old))
        assert missing(old,range(n))==missing(equivalent,names)
    assert allowed=={q for q in all_shapes(n) if new.normalized(q)}
    return len(allowed),dict(counts)


def contracted_key(shape):
    tree=Named(shape)
    designated={v for v,k in tree.kind.items() if k==C and not tree.names[v] and len(tree.neighbors[v])==3}
    while designated:
        root=min(designated)
        tree.kind[root]=2
        designated.remove(root)
        while adjacent:=tree.neighbors[root]&designated:
            v=min(adjacent)
            tree.cut(root,v)
            for w in sorted(tree.neighbors[v]):
                tree.cut(v,w)
                tree.join(root,w)
            del tree.names[v],tree.kind[v],tree.neighbors[v]
            designated.remove(v)

    def code(v,parent):
        return tree.kind[v],len(tree.names[v]),tuple(sorted(code(i,v) for i in tree.neighbors[v]-{parent}))
    return min(code(v,None) for v in tree.kind)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("through",type=int)
    parser.add_argument("--count-contracted",action="store_true")
    args=parser.parse_args()
    for width in range(6,args.through+1,2):
        if args.count_contracted:
            keys=set()
            total=0
            for shape in new.generate(width):
                keys.add(contracted_key(shape))
                total+=1
            print(width,total,len(keys),flush=True)
        else:
            print(width,*compare(width),flush=True)
