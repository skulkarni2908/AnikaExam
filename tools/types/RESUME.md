# Resuming the question-type labelling (AnikaExam)

Status is in state.json ("done" = merged into the app). jobs.json lists every batch:
- "A": first-pass batches (one chapter, a chapter's first half, or a pack of small chapters)
- "B": second halves of large chapters (start only after the matching A half is done)

To continue in a new session:
1. Workspace: /home/claude/types (if gone, restore from the repo folder tools/types and rebuild sheets with
   `python3 -I sheets_all.py` after copying data.js/img from the repo into /home/claude/mocktest).
2. For each batch not in state.json "done", build its prompt with `python3 -I mkprompt.py A <i>` (or B <i>)
   and give it to a helper agent (general-purpose), about 7 at a time.
3. When an agent finishes: `python3 check_labels.py labels/<file>.json`, apply any cross-half family fixes it reports,
   then `python3 -I merge_all.py` (only complete files are merged) and copy /home/claude/mocktest/types.js to the repo and push.
4. Review list of possibly wrong keys and odd questions: review.json (doubtful_keys + notes), built by merge_all.py.

## After labelling: automatic clean-up (no manual review — the user is not a subject expert)
- Keys: where an agent shows the key is wrong and the right answer is an option, change the key in data.js;
  where no option is correct, add the image name to QDATA.exclude (the app leaves those out). Done so far: 7 fixed, 3 excluded.
- Misfiled questions (type "X", agent notes say "n -> chapter"): move them to the right chapter in data.js
  (change their chapter index) and re-run that chapter's labels.

## HARD TO-DO: 1,377 questions still have no solution (see tools/solutions); fill them later (generate + check against key).
