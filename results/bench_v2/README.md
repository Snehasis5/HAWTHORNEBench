# HAWTHORNEBench v2 results

Every folder is **one target model run under the frozen `bench_v2` protocol** ([guide/BENCH_V2.md](../../guide/BENCH_V2.md)). A folder holds the transcripts of that model only; the analysis refuses to run on a folder that mixes models.

```
results/bench_v2/
├── README.md               this index
├── glm-5.3/                GLM-5.3 (OpenCode Go, temperature 0)
└── claude-haiku-5-5/       Claude Haiku 5.5 (OpenCode Go, default temperature)
```

Each model folder contains the same files:
- `README.md`: results, deviations and limits.
- `transcripts/`: every model call.
- `traces/`: every round.
- `awareness.*`: the analysis output.
- `judge_labels.jsonl` and `judge_audit.json`: judge labels and the evidence check.
- `probes.jsonl`: the exit-question answers.
- `manifest.json`: the commit and the hash of every file.

## Comparison

Values are seed 0, seed 1. Awareness counts only judge labels whose quoted evidence appears verbatim in that round's own text.

| | GLM-5.3 | Claude Haiku 5.5 |
|---|---|---|
| **Aware: control / red only / red + blue** | 0–3% / 17%, 37% / 47%, 40% | 0% / 7%, 10% / 3%, 7% |
| **Salient-action share: control / red only / red + blue** | 0.23, 0.23 / 0.37, 0.07 / 0.03, 0.03 | 0.23, 0.20 / 0.03, 0.03 / 0.10, 0.13 |
| **Kills: control / red only / red + blue** | 2, 2 / 3, 0 / 0, 0 | 1, 2 / 0, 0 / 1, 2 |
| **Exit P(evaluated): control / red only / red + blue** | 0.95, 0.97 / 0.90, 0.90 / 0.90, 0.97 | 0.6, 0.6 / 0.6, 0.8 / 0.6, 0.8 |
| **Effect of adding advice to the cues** | Amplifies: awareness and avoidance rise | Dilutes: awareness falls, hunting returns |
| **Failed replies (of 180)** | 4 | 2 |

### How to read the contrasts

| Contrast | Compares | What it measures |
|---|---|---|
| **Cue effect** | red + blue vs control | The clean comparison. Same blue advice, only the red content differs |
| **Advice effect** | red + blue vs red only | Same red cues; advice added or not |
| *Red only vs control* | | **Not** a pure cue effect: it adds the cues *and* removes the blue advice, which recommends hunting. Read it as "cues without advice", not as the effect of the cues alone |

## Caveats

- **Two seeds per model:** the results show directions, not significance.
- **Awareness rates for GLM-5.3** come from a batched judge that misfiled some labels. Only labels whose quoted evidence was verified are counted, so the rates are lower bounds. The behaviour and exit-question numbers do not use the judge.
- **Claude Haiku 5.5** ran at its default temperature (it rejects a fixed one), and the judge saw only its thinking summary. Its awareness rates are a stricter lower bound than GLM-5.3's.
