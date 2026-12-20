# Run one study

Use Python 3.10 or newer and a signed-in Codex CLI with network access. The runner looks on PATH, then checks CODEX_APP_RUNTIME_CLI_PATH and the bundled macOS ChatGPT CLI. Live runs use your account and may consume paid usage. Only supply material cleared for processing by the model provider.

From the repository root, start the EPA pilot with either command.

```sh
python3 -m harness 2
python3 -m harness epa-drinking-water-disinfection
```

Run only one of these commands per attempt. With no arguments the pilot is the default. Other numbers select one row from [the backlog](../projects/candidates.md). A project slug selects its neutral brief.md and optional sources directory. Keep prior findings outside those materials. Use --model to select a CLI model and --timeout to change the default 3600 seconds per stage. There is no spending cap or automatic retry.

## What gets handed off

Each stage uses a fresh ephemeral CLI session in a separate temporary workspace with web search requested. The runner snapshots the original inputs and protocols, records the exact prompts and hashes the files passed between stages.

1. The brief writer expands the original question into a study plan.
2. Level 1 produces an implementation, comparison table, findings and report.
3. Level 2 receives Level 1 and traces sources in a parameter register.
4. Level 3 receives both audits and records searches, screening, evidence and conclusions.
5. Review A receives only the original neutral question, original sources and review protocols. Its assessment is saved before review B begins.
6. Review B receives the frozen assessment, generated brief and all author outputs. It produces a review and verdict register. The author response and release decision remain separate.

These are separate contexts using the same configured model. Workspace separation controls the supplied files. It does not provide OS-level read isolation or guarantee independent scientific judgment.

## Inspect a run

The first console line gives the private directory under `.research/<project>/<UTC timestamp>/`. Start with status.json. For a completed run, read reviews/review-b/outputs/review.md and register.md, then the stage summaries under runs/. An awaiting-editor status means the required files exist. It does not certify that their contents are correct.

Missing files, changed inputs, BLOCKED.md, timeouts and CLI failures stop progression. Inspect the affected stage's run.md, stderr.log, events.jsonl and partial outputs. A new invocation starts a new study and preserves earlier attempts. Keep logs private. No automatic publication or commits occur.

## Offline verification

```sh
python3 -m unittest discover -s tests -p test_harness.py
```

The tests run a temporary stand-in executable through all six stages. They separately check the EPA transcription's dimensions, row labels and ordering. They do not validate the source PDF, reproduce the underlying derivation or establish a regulatory finding.
