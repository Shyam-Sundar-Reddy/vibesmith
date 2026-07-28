# vibesmith

Turn a messy, R&D-style Python script into a solid, tested, principled
service — with a human approving both *what* the generated service does
(via a plain-language understanding document) and *how* it's written (via
an explicit config of engineering conventions).

**Status: early / pre-alpha.** The pipeline described below is the design
target; the CLI currently only.

 

## Why

Most AI coding tools generate code directly from a prompt. vibesmith is
narrower and more deliberate on purpose:

1. It reads your script and writes a plain-language document — what goes
   in, what the logic does, what comes out — layer by layer. You review
   and approve (or send back with feedback) before anything else happens.
2. From the approved document, it generates **tests first** (TDD-first).
   You review the tests — do they cover the cases you care about? — and
   approve before any implementation code is written.
3. It then generates code to satisfy those approved tests, running them
   itself and iterating until they pass, following an explicit set of
   engineering conventions you configure up front (framework, layering,
   error handling style, logging, etc.).
4. You do a final, lighter code review, then it's yours — a plain,
   standalone Python service with **no dependency on any AI/agent
   framework at runtime**.

## Install

```bash
uv add vibesmith
pip install vibesmith
```

## Usage

```bash
vibesmith about
vibesmith --version
```
