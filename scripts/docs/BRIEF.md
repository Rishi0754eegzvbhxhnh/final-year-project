# Common brief for the SignalScout documentation build (read fully before writing anything)

Project: SignalScout, batch CSDS-B-B2. Work folder: `D:\abstracts\Madhav\CSDS\B\CSDS-B-B2` (batch root, where the documents go) and `8.ProjectCode` under it.
The task prompt is `DOCS_PROMPT.md` (batch root) - read the section for your part only.

## Sources of truth (read these, do not re-derive)
- `8.ProjectCode/docs/REPORT_FACTS.md` - every number, the honest gaps, the screenshot and diagram inventory. **Anything you write must agree with it. Never invent a number, a result, a test, a user or a feature.** If a fact is not there and not in the code, say it was not measured.
- `8.ProjectCode/docs/LITERATURE_NOTES.md` - verified references and what each paper did. `scripts/docs/doc_common.REFERENCES` is the numbered IEEE list ([1] = base paper, Maghrabi). Cite by that number; never cite a paper you did not read in the notes.
- Product docs `8.ProjectCode/docs/01..11_*.md`, the code (`backend/app`, `ml`, `frontend/src`, `firmware`), the batch files: `1.B2_BATCH_DETAILS.docx`, `2.ABSTRACT.docx`, `3`-`6` (abstract, base paper, introduction, literature survey, objectives and problem statement; their text was dumped in REPORT_FACTS section 1 where it differs from the build).
- Images: `docs/diagrams/*.png` (11 diagrams, REPORT_FACTS section 9), `docs/screenshots/*.png`, `docs/charts/*.png` (made by `scripts/docs/make_charts.py`, owned by the results agent).

## Rules that decide acceptance
1. Academic submission documents: carry the real student names, roll numbers and guide (from `doc_common`). Unknown things (college, HOD, principal, year, guide designation) stay as the square-bracket placeholders in `doc_common`.
2. The templates in `D:\abstracts\Templates` (decks, `Project_Report.pdf`) describe OTHER projects (a social-media manipulation detector, a bank fraud system). Use them only for structure, depth and tone. **No template subject matter may survive** - banned words in output: `[STUDENT NAME`, `[ROLL NO`, Fakeddit, PHEME, Snopes, MCNN, "bank transaction", "social media manipulation", skincare, Dayananda, Sindhu, "recommender system".
3. Every number real. Say plainly: no field trial (emulated phone session on one PC, loopback numbers), training data are Irish drive tests, labels are rule-derived, the batch documents mention MQTT / Spring Boot / PostgreSQL / SMS gateway / Raspberry Pi that were NOT built, the stale-window re-complaint defect, headline 0.820 macro-F1 is the best of five splits, notification delivery not demonstrated. State where datasets differ from the base paper.
4. Screenshots/diagrams are real files; reference only files that exist.
5. Plain, specific prose. No filler, no marketing words, no "novel"/"state-of-the-art" claims the evidence does not support. Define abbreviations on first use.

## Technical rules
- Use **system `python`** (3.11, has python-docx, python-pptx, lxml, matplotlib, PyMuPDF, pywin32); `venv\Scripts\python` only if you must import the product code (torch/sklearn). The PC is shared and busy: no heavy jobs, no servers, no GPU work. Do NOT touch `data/app.db`, `.env`, the running app, or any file outside your assignment. Do not run git.
- **Write `.py` files with the Write or Edit tool, never with a shell heredoc** (the shell turns `\n` inside Python strings into real newlines and breaks the file). Python 3.11: do not reuse the same quote type inside an f-string.
- Kit files in `scripts/docs/` (generic, copied from the previous batch A7; read their docstrings/signatures, do not rewrite): `docxkit.py` (Doc class: h1/h2/h3, p/paras/bullets/numbered, table(rows, caption, widths, font), figure(path, caption, width, max_h), figure_pair, code, simple_table, toc/lof/lot), `deckkit.py`, `diagram_kit.py`, `paper_kit.py`, `render_deck.py`, `docs_finish.py`, `paper_finish.py`. The previous batch's finished content modules are in `D:\abstracts\Madhav\CSDS\A\CSDS-A-A7\8.ProjectCode\scripts` (`rc_*.py`, `build_review1.py`, `build_review2.py`, `build_final.py`, `build_paper.py`, `make_paper_figures.py`, `verify_docs.py`): READ the matching A7 file for structure, helper usage and depth, then write **new SignalScout content**; copy nothing of SHEGUARD's subject matter. Template slide shape ids are identical across batches, so A7's `shape(slide, id)` numbers apply.
- Office COM (PowerPoint/Word) may be used for rendering/page counts. Another agent may be using it: retry on "Call was rejected"/"Server execution failed", wait ~10 s, and **never kill WINWORD/POWERPNT processes**. Use absolute Windows paths with COM.
- Be economical: do not re-read large files you do not need; do not print big outputs.
- Finish with a reply of at most 12 lines: files written, anything you could not do, any fact you found that contradicts REPORT_FACTS.md.
