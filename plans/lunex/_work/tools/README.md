# Regenerating the task documents

From the repository root:

    python3 -I plans/lunex/_work/tools/merge_tasks.py plans/lunex   # validates and writes _work/merged-*.json
    python3 -I plans/lunex/_work/tools/gen_docs.py plans/lunex      # rewrites 12 and 20, and _work/graph-data.json

Edit the source task files (`_work/tasks-*.json`) or `_work/lead-overrides.json`, never 12 or 20 by hand. The prose and Mermaid in 13 were assembled once from `_work/graph-data.json`; update 13 §2, §4 and §5 by hand if the numbers move.
