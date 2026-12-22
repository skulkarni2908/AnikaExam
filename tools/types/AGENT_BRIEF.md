# Brief: label MHT CET past-year questions by question type

You are labelling previous-year MHT CET multiple-choice questions for a student's practice app.
The goal: for each chapter, (1) a small set of question TYPES defined by the METHOD used to solve them,
and (2) REPEAT FAMILIES: the same question set-up asked again in different papers (same or new numbers).
These drive "practise the most-repeated questions first", so accuracy and consistency matter.

## Input
- Sheets: `/home/claude/types/sheets/<chapter>/sNNN.jpg`. Each sheet stacks up to 6 questions.
  Each question has a yellow label `#<n>  key <X>`: n is the question number within the chapter, X the answer key.
- The exam/year of each question is NOT needed; ignore the small source tags.
- Use the Read tool on each sheet image. Read EVERY sheet in your range, in order. Do not skip or sample.

## Output: one JSON file per chapter (or part), exactly this shape
`/home/claude/types/labels/<chapter>[__partN].json`
```
{"chapter": "<chapter>",
 "range": [first_n, last_n],
 "types": {"CODE": {"name": "short name of the type", "method": "one line: the method/formula used"}},
 "q": {"<n>": "CODE", ...},                  // EVERY question number in your range, no gaps
 "fam": [["short description of the repeated set-up", [n, n, ...]], ...],   // only families with 2+ members
 "doubtful_keys": [[n, "why the key looks wrong (e.g. options C and D are equal; correct is B)"]],
 "notes": "anything the coordinator should know"}
```

## Rules
- TYPES: about 6–14 per chapter, each a distinct METHOD (what you would do to solve it), not a topic list.
  Good: "Bohr model: energy, radius or angular momentum of nth orbit" with method "Eₙ = −2.18×10⁻¹⁸ Z²/n² J, rₙ = 52.9 n²/Z pm".
  Too broad: "Numericals". Too narrow: one type per question. A recall-only type like "Theory: named laws and statements" is fine.
- CODES: 1–3 uppercase letters/digits, unique within the chapter.
- MISFILED: if a question clearly belongs to a different chapter (e.g. a lens question in a units chapter), give it type "X"
  with types["X"] = {"name": "Not this chapter (misfiled by the source)", "method": "—"} and mention the right chapter in notes as "n -> chapter".
- FAMILIES: group questions that are the same set-up (same scenario/expression/structure), even if numbers differ.
  Name them so a student recognises them, e.g. "Radius of the nth orbit of H or a hydrogen-like ion", "|z| + z = a + i: find |z|".
  A question belongs to at most one family. Families must be real repeats, not just same type.
- DOUBTFUL KEYS: only list a key when you are confident it is wrong (you worked it out). Don't guess.
- If you were given an existing types file (continuing a chapter), REUSE its codes and names exactly; add new types only if needed,
  and reuse its family names exactly when a question repeats one of those set-ups (list only YOUR question numbers).
  In that case a family entry may have just ONE of your questions (the rest are in part 1): include it, don't drop it.
- Write your JSON file progressively (e.g. after every ~8 sheets) so work is not lost, and finish by writing the complete file.
- Finally run this check and fix any problem it reports:
  `python3 /home/claude/types/check_labels.py /home/claude/types/labels/<your file>.json`

## Reference examples (already done, same format): look at one before starting
`/home/claude/types/labels_chemistry__atomic-structure.json`, `/home/claude/types/labels_mathematics__complex-numbers.json`,
and families in `/home/claude/types/families.json`.

Your final message: the output file path(s), number of questions labelled, number of types, number of families, and any notes. Keep it short.
