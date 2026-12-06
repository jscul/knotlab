"""The complete earlier payer rule with a single added fresh-write case."""

from pathlib import Path
from struct import iter_unpack
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GROWN=ROOT/'research/GROWN-ORDER-20261206-001'
EARLIER=ROOT/'research/GROWN-ORDER-20261206-001A'
LANGUAGE=GROWN/'language/active_language.json.gz'
PREVIOUS_RUN=EARLIER/'full_search.json.gz'
SEAM=ROOT/'research/WEAVE-MEMORY-20261206-001A/full_global.json'

old_path=sys.path[:]
try:
    sys.path.insert(0,str(EARLIER))
    from grow import Roster, Instrument, Offer, SEED, FRESH, archived_rosters, read, digest, row_hash
finally:
    sys.path[:]=old_path


EXCEPTION=('fresh_on_singly_held_three_three',)


def is_exception(board,payer):
    return all(board.count[v]==3 for v in payer)


def new_offer(board,payer):
    if payer not in board.owners or len(board.owners[payer])!=1 or not is_exception(board,payer):
        return None
    written=(*payer,board.n)
    assert board.legality(payer,written) is None
    return Offer(payer,FRESH,written,EXCEPTION)


class Law:
    def __init__(self):
        self.base=Instrument.archive([LANGUAGE])
        assert self.base.complete_language and len(self.base.positive)==461
        for key in self.base.positive:
            roster=[x for (x,) in iter_unpack('>H',key)][1:]
            assert (roster.count(0),roster.count(1))!=(3,3)

    def menu(self,board,*,details=False):
        inherited,status,scans=self.base.menu(board,details=details)
        novel=[t for p in board.boundary if (t:=new_offer(board,p)) is not None]
        new_payers={o.payer for o in novel}
        assert not new_payers.intersection(o.payer for o in inherited)
        if details:
            for data in scans:
                if data['payer'] in new_payers:
                    assert data['status']=='absent_from_complete_active_language'
                    data['status']='legal_three_three_exception'
        return sorted([*inherited,*novel],key=lambda o:(o.knot,o.payer)),{
            'earlier_rule':dict(status),'added_three_three':len(novel)},scans


def record(action):
    return {'payer':action.payer,'third':action.third,'written_knot':action.knot,'reason':action.source}


def gate(board):
    data=board.whole_gate()
    del data['three_colour_names']
    return data


def drive(rows,law,payer,written,*,only_inherited=False):
    board=Roster(rows)
    options,counts,_=law.menu(board)
    target=[o for o in options if o.payer==tuple(payer) and o.knot==tuple(written)]
    if not target:
        return None,{'not_authorized':True,'payer':payer,'wanted_knot':written,
                     'payer_counts_before':[board.count[v] for v in payer],
                     'menu_counts':counts,'menu':[record(o) for o in options]}
    chosen,=target
    if only_inherited:
        assert chosen.source!=EXCEPTION
    new=board.child(chosen.knot)
    return new,record(chosen)|{'payer_counts_before':[board.count[v] for v in payer],
                    'before':board.m,'menu_counts':counts,'whole_after':gate(Roster(new)),'sha256':row_hash(new)}


def distinct_offers(board,law):
    opts,counts,_=law.menu(board)
    roster={}
    for choice in opts:
        roster.setdefault(choice.knot,[]).append(choice)
    return roster,counts


def source_control(law):
    last=(SEED,)
    audit=[]
    for step,target in archived_rosters(264):
        if step['written']==264:
            assert last==target
            return last,audit
        assert last==target
        payer,knot,*_=step['next_reference_write']
        last,receipt=drive(last,law,payer,knot,only_inherited=True)
        assert last is not None
        audit.append(receipt)
    raise AssertionError('The archived source is shorter than 264 knots')
