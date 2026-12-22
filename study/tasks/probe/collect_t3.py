"""Copy a delegated child thread's final JSON answer from T3's local state DB (opened read-only) into a run file.

usage: collect_t3.py <child thread id> <model label> <out.json>
"""
import json, sqlite3, sys, re
import os
db = sqlite3.connect("file:" + os.path.expanduser(os.environ.get("T3_STATE_DB", "~/.t3/userdata/statev2.sqlite")) + "?mode=ro", uri=True)
thread, model, out = sys.argv[1], sys.argv[2], sys.argv[3]
rows = db.execute("select role, payload_json, created_at from orchestration_v2_projection_messages where thread_id=? and role='assistant' order by created_at", (thread,)).fetchall()
texts = []
for role, p, c in rows:
    d = json.loads(p)
    t = d.get("text") or ""
    if not t and isinstance(d.get("content"), list):
        t = "".join(x.get("text", "") for x in d["content"] if isinstance(x, dict))
    texts.append(t)
full = texts[-1] if texts else ""
# take the last {"answers": ...} object in the final message
i = full.find('{"answers"')
if i < 0:
    i = full.find('{\n  "answers"')
if i < 0:
    m = re.search(r'\{\s*"answers"', full)
    i = m.start() if m else -1
if i < 0:
    print("NO ANSWERS FOUND; last message starts:", full[:300]); sys.exit(1)
obj, end = json.JSONDecoder().raw_decode(full[i:])
json.dump({"model": model, "answers": obj["answers"], "source_thread": thread}, open(out, "w"), indent=1)
print(model, "answers:", len(obj["answers"]), "messages:", len(texts))
