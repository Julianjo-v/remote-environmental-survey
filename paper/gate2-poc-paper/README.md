# Gate 2 proof-of-concept paper (Project I)

PoC question: *Can a remotely controlled robotic vehicle be used to sense specific gas profiles to identify and map environmental hazards?*

- [`Amaro_Gate2_PoC_paper.pdf`](Amaro_Gate2_PoC_paper.pdf): the submitted paper (IEEEtran conference, 5 pages).
- `main.tex`, `refs.bib`, `figures/`: LaTeX source. Build with `latexmk -pdf main.tex` from this folder.
- [`FMEA.md`](FMEA.md): failure mode and effects analysis (16 rows, S/O/D ratings are estimates).
- [`SCHEDULE_VARIANCE.md`](SCHEDULE_VARIANCE.md): SV = EV − PV in task units against the Gate 1 plan of November 20, 2026.

Verdict: conditional pass for detecting and mapping relative gas anomalies; identifying specific gases is not supported. Recommendation: integrate with conditions.
