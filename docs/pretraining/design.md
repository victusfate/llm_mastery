# Guided pretraining path

Learners need one affordable run that connects the course labs. Keep the assessments independent and the example optional. Use the existing Markdown reader and its section navigation. Link from both course entrances and the README. Serve the production index at the development root so Arcade links resolve from the same directory in both environments.

The [guide](../19-pretraining.md) pairs chapter readings with exercises. No explicit handbook license was found at revision d6e31b8, so the links pin the reviewed version and the [CPU example](../../examples/tiny_run.py) uses original text and code. The fixed batch and deterministic decoding keep recovery inspectable. The example tests mechanics only.

## AI-assisted validation

- Linux cloud CPU, AMD EPYC 9V74, one PyTorch thread, Python 3.12 and torch 2.16.0+cpu. Held-out cross-entropy fell from 2.664 to 1.005 over 40 updates. The loop took about 0.19 seconds excluding setup. Restored generation produced `hi tom!` and weights matched after update 41. Setting the learning rate to zero left validation at 2.664 and triggered the learning assertion.
- Node 24.24.0 locally, below the declared Node 26 engine. The course check passed with one skipped test. Chromium passed the reader suite and the new route checks against the static build. Both entrances led to seven sections, twelve pinned handbook references, the Python file and Lab 02-03. Checked the mobile reader at 390 pixels and verified the linked files against the handbook checkout.
