"""Write a worker spec for one (split, model, cond, sample)."""
import json, sys
split, model, cond, sample = sys.argv[1:5]
items = f"/Users/aditya/orca/workspaces/Thesis/lean/proto/items/{split}/items.json"
if len(sys.argv) > 5:  # subset items file
    items = sys.argv[5]
n = len(json.load(open(items)))
out = f"/Users/aditya/orca/workspaces/Thesis/lean/proto/runs/{split}/{model}/{cond}/{sample}"
t = open("/Users/aditya/orca/workspaces/Thesis/lean/proto/prompts/subject_instructions.md").read()
spec = t.format(SYSTEM=f"/Users/aditya/orca/workspaces/Thesis/lean/proto/prompts/system_{cond}.md", ITEMS=items, OUT=out, N=n)
spec += "\nWhen all files are written, finish with worker_done giving the number of files written.\n"
import os; os.makedirs(out, exist_ok=True)
path = f"/Users/aditya/orca/workspaces/Thesis/lean/proto/specs/{split}_{model}_{cond}_{sample}.md"
os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w").write(spec); print(path)
