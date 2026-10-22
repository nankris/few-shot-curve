# Biased-layout few-shot results depend heavily on the demo draw
Symptom: B4 accuracy across six draws is 25.2 to 45.3% (SD 7.16 pp); the original run's +17.4 pp gain is not reproduced (+12.2 pp, two-way CI 6.3 to 17.8).
Evidence: results/summary.json draw_accuracies_pp; class shares per draw: draw 4 is 100% World (no gain), draw 3 is 86% Business, draw 1 is 79% Business, draw 2 is 65% Sports.
Root cause: with the broken layout the model's output collapses onto a draw-dependent class. Post-hoc, exploratory: dominant class equals the first demo's label in 5/6 draws. Not registered.
Status: open limitation; the wide two-way CI is why H1 missed. The original run used 3 draws and was likewise unstable.
