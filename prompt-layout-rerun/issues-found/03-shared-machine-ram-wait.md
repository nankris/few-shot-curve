# Shared-machine RAM wait before the full run
Symptom: supervisor waited about 11 minutes before loading the model.
Evidence: results/supervisor.log: 08:20:17 MemAvailable=3933 MB < 4500 MB, down to 491 MB at 08:30:17; model load 08:31:28.
Root cause: another process (a llama-server) on the shared 15 GB machine held RAM. The supervisor's 4,500 MB guard (the run must never exceed 5 GB RSS) did its job.
Fix/status: none needed; it waited, then ran 08:31:28 to 09:37:10 IST, 0 restarts. No effect on results (logit scoring is deterministic).
