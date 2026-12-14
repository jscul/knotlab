"""Check which daughters permit the projection waiver on first issue."""
import json
from plan import C, STUDY, read, scan


def check():
    records = read(STUDY/"reaches/discovery.json")["candidates"]
    _, book = C.seed()
    results = {}
    for record in records[134:]:
        entry = scan.actual_candidate(book.entries[0], record)
        W = frozenset(entry.paid.output)
        row = []
        for part in entry.children:
            kept = part.names - W
            pre = entry.acting.projected(kept)
            post = part.projected(kept)
            root = post.diagram.copy_to(post.missing,pre.diagram)
            # Both tables are expressed in exactly the same old letter names.
            assert pre.diagram.both(root,pre.missing) == root
            row.append({"size":len(part.names),"receipt":W<=part.names,
                        "omitted_count":pre.count,"actual_count":post.count,
                        "equal":root==pre.missing})
        results[entry.number] = row
    return results


if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
