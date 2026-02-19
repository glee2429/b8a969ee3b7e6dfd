# NEON Challenge Agent

Automated WebSocket agent for the NEON Health authentication challenge.

## How it works

Connects to `wss://neonhealth.software/agent-puzzle/challenge` and auto-handles each checkpoint:

- **Message decoding** — incoming words are scrambled; sorts by timestamp to reconstruct
- **Frequency selection** — parses the correct frequency from the decoded prompt
- **Authorization code** — transmits vessel code with pound key
- **Math challenges** — evaluates `Math.floor` expressions on the fly
- **Wikipedia lookups** — hits `/page/summary/{title}` endpoint and extracts the nth word
- **Resume summaries** — responds with tailored summaries for skills, experience, education, best project, and fit
- **Transmission recall** — tracks all previous responses and recalls specific words when challenged

## Usage

```bash
pip install websockets
python neon_challenge.py
```

## Tools

Python, `websockets`, `urllib`, and Claude (Anthropic) as co-pilot.