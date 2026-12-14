# Notes
- 2026-12-14: Claude artifacts were ruled out for multi-phone play: the artifact "room" sync needs viewers signed in to Claude, and an earlier public artifact game was taken down. GitHub Pages + public MQTT relays needs no accounts.
- Host's phone must stay on the game (screen-wake lock is requested during turns). If the host refreshes, it resumes from localStorage.
- Phones sync the clock with "ms left" in each state, not absolute times, so phone clocks don't need to agree.
