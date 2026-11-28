# Meeting Lab: static showcase

**Live site: https://pcowhill.github.io/meeting-lab/**

Meeting Lab is a personal research demo about how AI can progressively change meetings. It goes from a plain recording,
through live transcription, speaker awareness, note-taking and a private copilot, to an AI that participates in or
facilitates a meeting, and finally to several meeting rooms coordinated by AI in parallel. The site replays six recorded
experiments with their audio, transcripts, AI outputs and evaluation results.

This repository contains only the **finished, pre-built static website**. The experiment infrastructure (simulation,
speech models, voice generation) is not part of it, and nothing here calls an AI model. Everything you see was recorded
beforehand and is replayed in your browser.

All people, voices, companies and documents are fictional.

## Serve it yourself

No build step is needed. Serve the repository root with any static HTTP server:

```bash
python -m http.server 8000
# then open http://localhost:8000/
```

The site uses relative paths and hash-based routing, so it also works from any subpath (as on GitHub Pages) and
offline. Opening `index.html` directly from disk (`file://`) does not work, because browsers block module scripts and
data loading there; use a server.

## Contents

| Path | What |
|---|---|
| `index.html`, `assets/` | The compiled web app (JavaScript, CSS, bundled fonts) |
| `data/catalog.json` | The six demonstrations |
| `data/experiments/*.json` | Replay data: timestamped events, transcripts, notes, evaluation results |
| `data/audio/*.mp3` | Meeting recordings (one track per room for the parallel workshop) |
| `data/voices/*.mp3` | Short voice previews of each fictional participant (the same sentence for every voice) |
| `data/replicates/` | Variability-check results for the hidden-information experiment |
| `.github/` | CI: static checks, then deployment of the files as-is to GitHub Pages |

## Updating

New versions are published from the private Meeting Lab project with its publishing script, which rebuilds the site,
checks it and opens a pull request here. Merging to `main` deploys automatically.
