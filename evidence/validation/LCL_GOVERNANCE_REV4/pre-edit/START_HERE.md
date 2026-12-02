# Start here — Windows 11 and Codex

## 1. Put the project in its own folder

Extract the ZIP so that `AGENTS.md` and `00_SETUP.cmd` are directly inside:

```text
C:\Users\Will\Projects\Lobster_Construction_Lab
```

Your existing MDL folders can remain where they are. The original ZIP had no remote configured. A synchronized LCL checkout uses the canonical remote in [repository continuity](docs/REPOSITORY_CONTINUITY.md). An existing checkout starts with [live intake](docs/CONTEXT_PROTOCOL.md). The setup, demo and pilot sections below describe existing capabilities. Run them only under the relevant authority and admission. [Baseline revision 3](docs/LCL_DIRECTOR_POLICY_BASELINE.md) and the [prospective supplement](docs/RESEARCH_GOVERNANCE_REV3.md) govern future authorized work, including qualification of task-specific alternatives.

## 2. Use an existing compatible Python

Use **64-bit CPython 3.12 or 3.13**. If your machine already has Python 3.13.5, it is within this supported range; you need not reinstall it to start. Check in PowerShell:

```powershell
py -0p
py -3.13 --version
```

If needed, obtain Python from [python.org](https://www.python.org/downloads/windows/). The [official Windows guide](https://docs.python.org/3.13/using/windows.html) explains interpreter selection. Select a compatible version already available on the machine where practical. Do not change system permissions or PowerShell execution policy for this project.

## 3. Create the local environment

**Easiest:** double-click `00_SETUP.cmd`. It tries Python 3.13, then 3.12, then `python`, checks the version/bitness, and creates `.venv` in this folder. It installs no optional math libraries.

Equivalent PowerShell commands, using Python 3.13:

```powershell
Set-Location 'C:\Users\Will\Projects\Lobster_Construction_Lab'
py -3.13 scripts\setup_env.py
.\.venv\Scripts\python.exe -m lcl doctor
```

Use `py -3.12` in the setup command if that is your available interpreter. Calling the environment's Python directly avoids activation-script policy issues. `scripts/setup.ps1` is also included for environments that already permit local PowerShell scripts; it does not alter policy. The `.cmd` or direct Python path remains available if `.ps1` is blocked.

## 4. Run the end-to-end example

Double-click `01_DEMO.cmd`, or run:

```powershell
.\.venv\Scripts\python.exe -m lcl demo
```

It reads `examples/h010.json`, expands the declared original graph, computes an H010 labeling, checks it independently, then writes `record.json`, the exact input and a source snapshot under a new `runs/demo-...` directory. A successful summary says `independently_verified: true`. The JSON includes every original edge, every label, graph/config/source identities and versions.

## 5. Inspect state and choose scoped validation

```powershell
.\.venv\Scripts\python.exe -m lcl status
.\.venv\Scripts\python.exe -m lcl context
```

`03_STATUS.cmd` is the state launcher. Select tests from the actual task's changed risk. `02_VALIDATE.cmd` is the optional full release suite when specifically relevant and authorized. Missing optional libraries can produce skipped optional tests or an explicit unavailable status. See the release validation report for its executed environment.

## 6. Add optional engines only when useful

The core constructors, DFS, dynamic programming, R226, checker and oracle work without them.

```powershell
# SMT cross-checking of exact finite constraints:
.\.venv\Scripts\python.exe -m pip install -r requirements-smt.txt

# Graph diagnostics and isomorphism comparisons:
.\.venv\Scripts\python.exe -m pip install -r requirements-graph.txt

# Exact symbolic identity assistance:
.\.venv\Scripts\python.exe -m pip install -r requirements-symbolic.txt

# Or all three deliberately selected adapters:
.\.venv\Scripts\python.exe -m pip install -r requirements-optional.txt
.\.venv\Scripts\python.exe -m lcl diagnostics
```

Pinned versions are NetworkX 3.7, SymPy 1.14.0, mpmath 1.3.0 and z3-solver 5.4.1.0. The adapters have actually been exercised on Linux/Python 3.12. Current package metadata supports the documented Windows/x64 path, but no Windows runtime test was performed here. Package sources and compatibility details are in `docs/DEPENDENCIES_RESEARCH.md`.

## 7. Open the folder in Codex

In the desktop app choose Codex and open the extracted local folder. The official [quickstart](https://learn.chatgpt.com/docs/quickstart) describes choosing a folder and starting a Codex chat; the [Windows guide](https://learn.chatgpt.com/docs/windows/windows-app) describes native Windows/PowerShell support. Keep your existing permission settings.

Give Codex this first message:

> Read AGENTS.md and the compact live state. Follow docs/CONTEXT_PROTOCOL.md and inspect the actual task-dependent sources. Apply the declared bounded scope, preserve the original target, distinguish restricted failures from nongracefulness, and report changed assumptions with evidence paths. Apply the revision-3 mode and any preselected, authorized stage gates. Synchronize only LCL under docs/REPOSITORY_CONTINUITY.md, and stop at the terminal boundary or any unresolved gate.

Codex uses the actual local files. The ChatGPT Project provides the research conversation and uploaded context; exchanging a message alone does not synchronize its uploads with this directory. Follow `chatgpt_project/SETUP.md`.

## 8. Run a deliberate finite diagnostic

`04_PILOT.cmd` runs only the four declared target/interface pairs. The equivalent command is:

```powershell
.\.venv\Scripts\python.exe -m lcl pilot configs\b2_pilot.json
```

It creates a new run each time unless `--resume` is supplied. The initial four-pair comparison is historical validation. Any replay, resume or retry needs the actual current task's authority and applicable manifest and reliability controls. See [operations](docs/OPERATIONS.md).

## Troubleshooting and recovery

If `py` is unavailable but `python --version` reports a supported interpreter, use `python scripts\setup_env.py`. If Python opens the Microsoft Store instead of running, select the installed interpreter explicitly or follow the official Python setup guide.

If an optional installation fails, continue with the core and retain the exact installation error. Do not label an unavailable solver as a mathematical failure. If `.venv` is incomplete, rename that environment directory for inspection, then rerun setup; keep project code and evidence intact.

Press Ctrl+C to cancel a search. Completed case records remain. Resume only with matching source, configuration and environment. A stale `RUNNING.lock` requires checking that the corresponding process has stopped before renaming the lock; do not remove a live run's lock.

## Linux validation path

For reproducibility in a Linux environment:

```bash
python3 scripts/setup_env.py
.venv/bin/python -m lcl demo
.venv/bin/python -m unittest discover -s tests -v
```

The release does not bundle a virtual environment, Python installer or downloaded third-party package.
