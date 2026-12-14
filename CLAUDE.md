# Fishbowl (online party game)
Static single-page game: `index.html` + vendored `mqtt.min.js` (mqtt.js 5.10.1). Hosted on GitHub Pages.
- One phone hosts the room and owns the game state; it publishes the full state (retained) to MQTT topic `fishbowl-wl-v1/<CODE>/s`. Other phones send actions to `.../<CODE>/a`.
- Connects to two free public brokers at once (EMQX + HiveMQ) and dedupes, so one flaky relay doesn't break a game.
- Test: `python3 -m http.server 8765` then run `test_game.py` (Playwright, 3 simulated phones, needs Chrome).
