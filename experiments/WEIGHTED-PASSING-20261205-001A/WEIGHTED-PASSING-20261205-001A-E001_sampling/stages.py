"""Apply one supplied raw spelling with the inherited physical and paid readers.

This backend never samples. A caller owns the original proposal kernel, any
weighted proposal, random labels, the accounting weights and the choice of
whether to request a chronological menu or a baseline observation.
"""

from contextlib import ExitStack
from copy import deepcopy
from fractions import Fraction
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
from subprocess import check_output
import sys
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
J = "GROWN-RECURSION-20261205-001J"
J_CODE = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
Q = "GROWN-RECURSION-20261205-001Q"
Q_CODE = "2e89e9e18e8031ff2afbcb87a1e458f036534823"
PHASES = ("initial","higher","use","passing")
CAPS = dict(zip(PHASES,(64,64,47,47),strict=True))
NOMINEE_LIMIT = 4
ORIGINALS = frozenset(range(27))
THREE_LAWS = "three_held_laws"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def load(label, relative, *, seal=None):
    path = ROOT/relative
    if seal:
        archived = check_output(["git","show",f"{seal}:{relative.as_posix()}"],cwd=ROOT)
        require(path.read_bytes()==archived,f"Inherited reader differs from the sealed code at {relative}")
    spec = spec_from_file_location(label,path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@cache
def predecessors():
    prefix = Path("experiments")/J/f"{J}-E001_unselected"
    m = load("weighted_initial_higher_j",prefix/"source.py",seal=J_CODE)
    j_native = load("weighted_source_native_j",prefix/"physical.py",seal=J_CODE)
    with patch.dict(sys.modules,{"physical":j_native}):
        u = load("weighted_first_use_j",prefix/"receiving.py",seal=J_CODE)
    q = load("weighted_q_native",Path("experiments")/Q/f"{Q}-E001_weighting"/"physical.py",seal=Q_CODE)
    native = q.registered().upper_engine().registered.old.load_growth()
    return m,u,native


@cache
def passing_adapter():
    return load("weighted_second_passing",(HERE/"second.py").relative_to(ROOT))


def spelling(knot,payer,third):
    return tuple(knot),tuple(payer),third


def issued_copy(source):
    """Clone mutable reader state while constructing a separate literal SAT board."""
    m,_,_ = predecessors()
    bank = source.core.reader.bank
    if bank is None:
        return deepcopy(source)
    native_read = m.legacy.read
    new_sat = native_read.Cadical195(bootstrap_with=native_read.clauses(source.stage))
    try:
        result = deepcopy(source,{id(bank.sat):new_sat})
    except BaseException:
        new_sat.delete()
        raise
    require(result.core.reader.bank.sat is new_sat,"Cloning a source reader shared a native SAT board")
    return result


class Participant:
    """A physical and comparison chronology on one already specified lower layer."""

    def __init__(self,base,*,initial_menu="nominees",nominee_limit=NOMINEE_LIMIT,passing=None):
        m,_,native = predecessors()
        self.base = tuple(map(tuple,base))
        require({v for knot in self.base for v in knot}==ORIGINALS and len(set(self.base))==len(self.base)
                and all(tuple(sorted(set(k)))==k and len(k)==3 for k in self.base),"The lower roster must have its 27 actual original distinctions")
        require(initial_menu in ("nominees","proposal_hint","exact","unmeasured") and type(nominee_limit) is int and nominee_limit>0,
                "Unknown initial menu mode or invalid deterministic panel size")
        self.initial_menu,self.nominee_limit = initial_menu,nominee_limit
        self._pass_api = passing
        self._reader = m.Source(self.base)
        self._physical = native.Held(self.base)
        self._gate_book = m.logic.gate_book()
        require(self._gate_book.check(self.base)["passes"],"Lower roster fails the original whole-stage gate")
        self._menu = None
        self._actual_only = False
        self._finished_phases = {}
        self._source_origin = None
        self._enrollment = None
        self.stage,self.age,self.raw_draws = self.base,0,0
        self.phase,self.phase_start = "initial",0
        self.events,self.raw,self.marks = [],[],[]
        self.terminal_reason,self.terminal_details = None,None

    @property
    def width(self):
        return self._physical.n

    @property
    def held_pairs(self):
        return tuple(self._physical.pairs)

    @property
    def cap(self):
        return self.phase_start+CAPS[self.phase]

    def close(self):
        if self.phase in ("initial","higher"):
            self._reader.core.reader.close()
        elif self.phase=="passing" and hasattr(self._reader,"close"):
            self._reader.close()

    def fork(self):
        """Independently owned payment arms, event lists and fresh-name clock."""
        if self.phase in ("initial","higher"):
            scientist = issued_copy(self._reader)
        elif self.phase=="passing" and hasattr(self._reader,"clone"):
            scientist = self._reader.clone()
        else:
            scientist = deepcopy(self._reader)
        forked = deepcopy(self,{id(self._reader):scientist})
        require(forked.stage==self.stage and forked._physical is not self._physical and forked._reader is not self._reader,
                "A fork changed its given history or shared a mutable reader")
        return forked

    def _stop(self,reason,details=None):
        self.terminal_reason,self.terminal_details = reason,details

    def _initial_rows(self):
        # A fresh write preserves every old state's projection. An initial
        # funded mark must use an already born upper distinction itself.
        rows = []
        for pair in self._physical.pairs:
            for third in range(self.width):
                knot = tuple(sorted((*pair,third)))
                if third in pair or knot in self._physical.have or knot[-1] in ORIGINALS:
                    continue
                rows.append({"knot":knot,"payer":pair,"third":third})
        return rows

    def _exact_initial(self,rows):
        """Resolve each nominated spelling on its own copy of the given prefix."""
        resolved,nominations = [],[]
        for rank,row in enumerate(rows,1):
            probe = self.fork()
            try:
                checked = probe.offer(row["payer"],row["third"])
                nominations.append({**row,"rank":rank,"qualifies":checked["mark"] is not None,
                                    "physical_verdict":checked["verdict"],"gate_reason":checked["gate_reason"]})
                if checked["mark"] is not None:
                    resolved.append({**row,"panels":[checked["mark"]]})
            finally:
                probe.close()
        return resolved,nominations

    def probe_initial(self,rows):
        """Return the exactly qualified subset of caller-supplied nominations."""
        require(self.phase=="initial" and self.terminal_reason is None,"Initial nominations need a live pre-M prefix")
        prepared,seen = [],set()
        for row in rows:
            if isinstance(row,dict):
                payer,third = row["payer"],row["third"]
            else:
                payer,third = row
            pair = tuple(payer)
            require(pair in self._physical.fans and type(third) is int and 0<=third<self.width,
                    "An initial nomination is outside existing-third raw support")
            knot = tuple(sorted((*pair,third)))
            key = spelling(knot,pair,third)
            require(third not in pair and knot[-1] not in ORIGINALS and knot not in self._physical.have and key not in seen,
                    "Nominate each previously-unwritten old spelling with an upper participant once")
            seen.add(key)
            prepared.append({"knot":knot,"payer":pair,"third":third})
        qualified,_ = self._exact_initial(prepared)
        return qualified

    def raw_menu(self):
        """Return paid spellings or an explicitly named initial proposal hint."""
        if self._menu is not None:
            return self._menu
        m,_,_ = predecessors()
        preamble = {"phase":self.phase,"before_birth":self.age,"next_birth":self.age+1,"stage_sha256":m.stamp(self.stage)}
        if self.terminal_reason is not None:
            return {**preamble,"kind":"exact","qualified":[],"qualified_spellings":0,"permanent_zero":self.terminal_details}
        if self._actual_only:
            return {**preamble,"kind":"unmeasured","qualified":[],"qualified_spellings":0,
                    "scope":"actual_only_after_designated_probe"}
        if self.phase=="initial":
            rows = [] if self.initial_menu=="unmeasured" else self._initial_rows()
            if self.initial_menu in ("nominees","exact"):
                panel = rows if self.initial_menu=="exact" else rows[:self.nominee_limit]
                hits,nominations = self._exact_initial(panel)
                mass = Fraction(9*len(hits),10*len(self._physical.pairs)*self.width)
                result = {**preamble,"kind":"exact","qualified":hits,"qualified_spellings":len(hits),
                          "coverage":"all" if self.initial_menu=="exact" else "nominated_subset",
                          "nomination_order":"lexicographic held pair then third","nomination_limit":self.nominee_limit,
                          "possible_spellings_prior_to_nomination":len(rows),"nominated":nominations,
                          "exact_raw_mass":[mass.numerator,mass.denominator],"uniform_reference_mass":[mass.numerator,mass.denominator]}
            else:
                result = {**preamble,"kind":self.initial_menu,"qualified":rows,"qualified_spellings":len(rows),
                          "scope":"necessary existing-upper-participant spelling" if self.initial_menu=="proposal_hint" else self.initial_menu}
        else:
            native = self._reader.menu()
            require(native["before_birth"]==self.age and native["next_birth"]==self.age+1,
                    "An inherited menu names a different accepted-birth position")
            result = {**native,**preamble,"kind":"exact","native_phase":native["phase"],
                      "uniform_reference_mass":native.get("exact_raw_mass")}
            if native.get("permanent_zero"):
                require(not native["qualified"],"A permanent comparison failure still has an enrolled offer")
                self._stop(f"{self.phase}_irreversible",native["permanent_zero"])
        keys = {spelling(row["knot"],row["payer"],row["third"]) for row in result["qualified"]}
        require(len(keys)==len(result["qualified"])==result["qualified_spellings"],"A raw spelling appeared twice")
        self._menu = result
        return result

    def use_actual_only(self):
        """Keep exact actual scoring after a designated draw in this phase."""
        if self.terminal_reason is not None or self._actual_only:
            return
        self._actual_only = True
        self._menu = None
        if self.phase=="higher":
            self._reader.historical_actual_only = True
            self._reader._menu = None
        if self.phase!="initial":
            self._check_actual_only_closure()

    def _check_actual_only_closure(self):
        """Prove only permanent failure, without enumerating new spellings."""
        m,u,_ = predecessors()
        reader = self._reader
        failure = None
        if self.phase=="higher":
            core = reader.core
            stopped = [name for name in ("keep_M_K","omit_M","omit_J") if name in core.switches.first_failure]
            if core.request_seen is not None:
                _,unpayable = reader.arms(tuple(core.request_seen["payer"]))
                stopped += [row["role"] for row in unpayable]
            closed = set(core.first_Q_closures)&{"omit_D","omit_J"}
            if not closed:
                with ExitStack() as stack:
                    for name in ("omit_D","omit_J"):
                        board = m.logic.solver(stack,m.without(reader.stage,reader.cuts[name]))
                        if any(not m.on_word(board,reader.Q,w) for w in reader.qwords):
                            closed.add(name)
            if stopped or closed:
                failure = {"failed_fixed_roles":sorted(set(stopped)),"closed_signed_Q_roles":sorted(closed)}
        elif self.phase=="use":
            stopped = [name for name,arm in reader.arms.items() if arm.first_failure is not None]
            if stopped:
                failure = {"already_unpaid":stopped}
            else:
                with ExitStack() as stack:
                    raw = {name:u.sat.solver(stack,reader.cut(reader.stage,name)) for name in u.RESTORING}
                    if not u.sat.source_possible(raw,reader.spec,reader.spec["missing"][0]):
                        failure = {"one_or_more_signed_source_words_closed":True}
        elif self.phase=="passing":
            failure = reader.permanent_zero()
        if failure is not None:
            self._stop(f"{self.phase}_irreversible",failure)

    def _physical_write(self,knot,third):
        """Use the native fan check and the exact whole-stage word gate."""
        old_width = self.width
        self._physical.add(knot)
        if self._physical.bad_fan((knot,)):
            self._physical.undo(old_width)
            return False,THREE_LAWS
        if third==old_width:
            return True,"fresh"
        gate = self._gate_book.check(tuple(self._physical.knots))
        if not gate["passes"]:
            self._physical.undo(old_width)
        return gate["passes"],"word_scan"

    def _transition(self,mark):
        _,u,_ = predecessors()
        if self.phase=="initial":
            self.phase = "higher"
        elif self.phase=="higher":
            self._finished_phases["formation"] = self._reader.receipts()
            self._source_origin = self._reader.origin()
            self._reader = u.Receiver(self._source_origin)
            self.phase = "use"
        elif self.phase=="use":
            self._finished_phases["receiving"] = self._reader.receipts()
            api = self._pass_api if self._pass_api is not None else passing_adapter()
            prepared = api.prepare(self.base,tuple(map(lambda event:tuple(event["knot"]),self.events)),
                                   tuple(self.events),self._reader,mark)
            self._enrollment = {k:v for k,v in prepared.items() if k!="reader"}
            self.phase = "passing"
            if prepared["passes"]:
                self._reader = prepared["reader"]
                require(self._reader.age==self.age and self._reader.stage==self.stage,
                        "The next signed reader does not inherit the actual first use")
            else:
                self._stop("passing_source_preparation_failed",self._enrollment)
        else:
            self._stop("complete_passing",mark)
        self._actual_only = False
        self.phase_start = self.age

    def offer(self,payer,third):
        """Consume one raw spelling. Repeats and refusals never move the accepted age."""
        require(self.terminal_reason is None,"A terminal participant cannot accept another raw offer")
        pair = tuple(payer)
        require(pair in self._physical.fans and type(third) is int and 0<=third<=self.width,
                "The raw spelling is outside the original held-pair/third proposal support")
        phase_before = self.phase
        if self.phase=="higher" and not self._actual_only and self._reader._menu is None:
            # J binds every observed higher spelling to its already issued menu.
            self.raw_menu()
            require(self.terminal_reason is None,"The registered higher comparison was permanently closed before this offer")
        knot = tuple(sorted((*pair,third)))
        self.raw_draws += 1
        following = self.age+1
        mark,event = None,None
        if third in pair or knot in self._physical.have:
            verdict,reason = "repeat",None
        else:
            accepted,reason = self._physical_write(knot,third)
            verdict = "accepted" if accepted else "rejected"
        raw = [self.raw_draws,following,list(pair),third,list(knot),verdict,reason]
        self.raw.append(raw)
        if verdict=="accepted":
            m,_,_ = predecessors()
            before = self.stage
            self.stage = before+(knot,)
            self.age = following
            self._menu = None
            donors = [i for i,law in enumerate(before) if set(pair)<set(law)]
            event = {"raw_draw":self.raw_draws,"birth":self.age,"held_pair":list(pair),"third":third,"knot":list(knot),
                     "verdict":verdict,"gate_reason":reason,"payer_roster_indices":donors,"stage_sha256":m.stamp(self.stage)}
            self.events.append(event)
            mark = self._reader.observe(self.age,knot,self.stage,offer=event)
            if mark and mark.get("status") in ("irreversible","permanent_zero"):
                self._stop(f"{self.phase}_irreversible",mark)
                mark = None
            if mark:
                self.marks.append({"phase":phase_before,"decision":mark})
                self._transition(mark)
            elif self.age==self.cap and self.terminal_reason is None:
                self._stop(f"{self.phase}_cap",{"cap":self.cap,"age":self.age})
            elif self.phase!="initial" and self.terminal_reason is None:
                if self._actual_only:
                    self._check_actual_only_closure()
                else:
                    self.raw_menu()
        return {"verdict":verdict,"gate_reason":reason,"raw_offer":raw,"accepted_event":event,"mark":mark,
                "terminal_reason":self.terminal_reason,"terminal_details":self.terminal_details,
                "phase_before":phase_before,"phase_after":self.phase}

    def snapshot(self):
        """An immutable-value receipt of one physical trajectory and its readers."""
        return deepcopy({"base":self.base,"stage":self.stage,"age":self.age,"raw_draws":self.raw_draws,
                         "raw":self.raw,"events":self.events,"phase":self.phase,"phase_start":self.phase_start,
                         "terminal_reason":self.terminal_reason,"terminal_details":self.terminal_details,"marks":self.marks,"actual_only":self._actual_only,
                         "reading":self._reader.receipts(),"finished_phases":self._finished_phases,
                         "preparatory_origin":self._source_origin,"passing_enrollment":self._enrollment})
