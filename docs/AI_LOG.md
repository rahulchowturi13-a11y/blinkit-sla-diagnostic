# E4. AI-use log

| Tool | Task | Prompt summary | What it got wrong | What was changed |
| --- | --- | --- | --- | --- |
| Claude | Parts A to D, E3: code, SQL, tables, dashboard plan, findings | "Do the complete project" with the brief | One D2 row (claim 8) had an unclear sentence about Whitefield | Claude rewrote it from the week 1 and week 4 figures |
| Claude | A1 reasons, B4 hypotheses, E1 memo, E2 explainer | "Write the TO WRITE sections" | None found in Claude's own checks | A distance table was added to analysis.py to support the Whitefield hypothesis |

## Validation note

- **Sources:** the project brief; data from the supplied make_data.py.
- **AI Usage:** Claude drafted all code and all written answers.
- **Automated checks, run by Claude:** row counts and checkpoints match the brief; SQL and pandas agree; the scripts run in order from a clean copy; make_data.py matches the brief line by line.
- **Manual Checks by the student:** [YOUR CHECK: what you ran, recalculated and changed]
- **Analysis Limits:** synthetic data; no rider, weather or staffing columns, so causes are hypotheses; four weeks only; the three patterns overlap.
