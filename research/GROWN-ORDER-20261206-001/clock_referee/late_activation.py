"""Check the late change in eligibility against the six alternative legal writes."""
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "referee"))
from physical import Language, Patch, side


def named_pair(board, numbers):
    names = {name: position for position, name in board.labels.items()}
    return side(*(names[name] for name in numbers))


def action_names(board, action):
    return sorted(board.labels[v] for v in action["payer"])


def check():
    source = json.loads((HERE.parent / "referee/strips_complete.json").read_bytes())
    trial, = (trial for trial in source["trials"] if trial["fork"] == "right" and trial["reverse_second"])
    law = Language(full=True)
    board = Patch.reference(264)
    active = []
    counter = []
    receiver_names = (155, 156)
    for record in trial["transcript"]:
        if len(board.rows) > 310:
            break
        root = side(*map(tuple, record["payer"]))
        chosen = board.offer(root, law)
        assert chosen and not chosen["collision"]
        assert chosen["kind"] == record["kind"] and chosen["row"] == tuple(map(tuple, record["row"]))
        age = len(board.rows)
        if age >= 308:
            receiver = named_pair(board, receiver_names)
            offer = board.offer(receiver, law)
            data = dict(written=age, receiver_still_singly_held=receiver in board.boundary,
                        receiver_active=offer is not None, payer=action_names(board, chosen),
                        actual_menu=len(board.menu(law)))
            active.append(data)
            if age == 309:
                for alternative in board.menu(law):
                    if alternative["row"] == chosen["row"]:
                        continue
                    assert not alternative["collision"]
                    child = board.add(alternative)
                    assert receiver in child.boundary and child.offer(receiver, law) is None
                    assert child.menu(law)
                    counter.append(action_names(board, alternative))
            if age == 310:
                twin = named_pair(board, (155,180))
                other = board.offer(twin, law)
                assert offer and other and offer["kind"] == other["kind"] == "fresh"
                assert board.key(twin) == board.key(receiver)
                data["second_payer_with_same_view"] = [155,180]
        board = board.add(chosen)
    assert [r["receiver_active"] for r in active] == [False, False, True]
    assert all(r["receiver_still_singly_held"] for r in active) and len(counter) == 6
    return {"paid_trace": active,"legal_alternatives_retaining_idle_receiver": counter}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
