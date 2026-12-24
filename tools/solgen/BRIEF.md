# Writing / checking solutions for MHT CET PYQs

You get a JSON list file. Each item: `img` (question image file name), `key` (official answer letter A-D), `cand` (a candidate worked solution in HTML from a website, or null).
Question images are at /home/claude/mocktest/img/<img>. Look at EVERY image with the Read tool (it shows images). The image has the question and options (A)-(D).

For each item:
1. Read the question image.
2. If `cand` is not null: decide whether the candidate is a solution to THIS SAME question (same numbers, same ask) and whether its final answer is the option given in `key`.
   - Both yes -> verdict "site_ok" (no html needed).
   - Otherwise, go to step 3.
3. Solve the question yourself. Work it out BEFORE looking at the key; record your own answer letter in `mine`.
   - If `mine` == `key` -> verdict "generated" and write `html`: a clear, concise worked solution a Std XII student can follow (3-10 short steps). HTML using <p>, <br>, <b>; maths in LaTeX inside $...$ (inline) or $$...$$ (display); chemistry can use \ce{...}. Do NOT end with "the correct option is" (the app shows the key). No images.
   - If you cannot reach the key honestly -> verdict "fail" with a one-line `note` saying why (e.g. "I get 3/4; key B=4/3 is the reciprocal"). Never bend the working to fit the key.

Write results as JSON Lines to the output path you are given: one object per item:
{"img":..., "verdict":"site_ok"|"generated"|"fail", "mine":"A-D or null", "html":"... (generated only)", "note":"optional"}
Write the file incrementally (append each line as you finish an item) so progress is not lost. When done, reply with just the counts per verdict.

IMPORTANT: `mine` must be the option YOUR working actually arrives at. If your working arrives at none of the options, or you had to assume a misprint to reach the key, the verdict is "fail" (explain in `note`). Never copy the key into `mine`.
