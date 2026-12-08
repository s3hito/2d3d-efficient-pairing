import json, sys, os

def dump(path, only_code=True):
    print("=" * 30, path, "=" * 30)
    nb = json.load(open(path))
    for i, c in enumerate(nb.get("cells", [])):
        src = "".join(c.get("source", []))
        if only_code and c.get("cell_type") != "code":
            continue
        if not src.strip():
            continue
        print(f"--- cell {i} [{c.get('cell_type')}] exec={c.get('execution_count')} ---")
        print(src)
        outs = c.get("outputs", [])
        for o in outs:
            if "text" in o:
                t = "".join(o["text"])
                print("[out]", t[:1500])
            elif "data" in o:
                d = o["data"]
                if "text/plain" in d:
                    t = "".join(d["text/plain"])
                    print("[out]", t[:1500])
        print()

for p in sys.argv[1:]:
    dump(p)
