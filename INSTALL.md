# Installation — Paper / ASCII edition

Back up your original profile repository. Copy the contents of this directory into the local clone of `loukratiabderrahmane/loukratiabderrahmane`, not into a nested directory. The `data/portrait.txt` file contains your photo as ASCII characters; keep it for future regenerations. The photo itself is not included.

Create a branch and inspect `git status` before committing. Merge only after review. In GitHub Actions, run **Refresh profile cards** manually. If the contribution API rejects the default token, configure a compatible read-only token as a repository secret named `PROFILE_STATS_TOKEN` (do not put it in files). The SVGs initially show a waiting state instead of invented data. A successful refresh writes the JSON and regenerates SVGs.

For local static testing: `STATIC=1 python scripts/render_cards.py` on bash, or `set STATIC=1` then `python scripts/render_cards.py` in Windows cmd. Unset STATIC and render again before committing the animated version. The generator uses Python standard library only.

The design is inspired by Avi Vashishta's Three Worlds profile, not a copy of his source. Generic serif/monospace font families are used rather than embedded fonts. No OneCEO announcement is included.
