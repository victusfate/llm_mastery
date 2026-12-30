# Train your own model

Pretraining starts with random weights and teaches a model to predict what comes next. Give it `hi sa` and see whether it learns to suggest `m`. You'll train a miniature version of a decoder language model, interrupt it and check whether it can keep learning.

Bring basic Python and a CPU. Allow 20–30 minutes to study the example plus installation time. No GPU, account, API key or downloaded corpus needed. Prefer to start in the browser? Try [the tokenizer lab](../site/lab.html?lab=02-01) first.

Our reading companion is [Hilary Mason’s Pre-training Handbook](https://github.com/hmason/pretraining-handbook). Mason describes the book as machine-generated. Use its chapters for ideas, check the linked PyTorch references and test predictions locally. The worked example here is original to this course.

## 1. Prepare six greetings

A tokenizer maps text to IDs. In [tiny_run.py](../examples/tiny_run.py), each character gets one ID, including spaces. Save that file in a new folder or use `examples/tiny_run.py` from the course checkout.

Before running it, inspect `train` and `valid`. Why can the model spell the held-out greeting `hi max!`? It saw each character during training, including the x in `yo max!`. Check that no whole greeting crosses the split and that decoding the IDs restores each string. Try replacing a validation letter with z. Predict which check fails, then undo the edit.

Read [3 · Data](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/03-data.md) and [4 · Tokenization](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/04-tokenization.md). For your own text, record permission and provenance, group duplicates before splitting and fit the vocabulary on training data alone. Practice with [Lab 03-03](../site/lab.html?lab=03-03).

## 2. Set a budget

Count prediction targets, including repeats. Six seven-character greetings each supply six predictions per update. The baseline uses 6 × 6 × 40 = **1,440 targets**, followed by a separate recovery check. Doubling the updates doubles exposure to the same examples.

Start with the CPU run below. Budget disk space for PyTorch and its dependencies. Record the printed loop seconds separately from setup. Local hardware still uses electricity. For a hypothetical rental at $2/hour, 15 billed minutes cost $0.50 before storage and fees. Measure throughput on the intended hardware before extrapolating.

Read [6 · Sizing](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/06-scaling-laws-and-sizing-the-run.md) and [8 · Memory](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/08-throughput-and-memory.md). Use [Lab 04-01](../site/lab.html?lab=04-01) before increasing width or context.

## 3. Trace the decoder

Follow one character through **token + position → masked attention → feed-forward layer → 12 scores**. The model has one block, two attention heads and width 16. Its 2,716 parameters include the output projection. The PyTorch block is named TransformerEncoderLayer. A causal mask limits each position to the prefix, so it works here as a decoder-only block.

Try removing the mask in a scratch copy. The first three positions of `hi sam` and `hi kim` should agree because their visible characters match. A failed comparison catches a peek at the future. Restore the mask before training.

Compare [5 · Architecture](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/05-architecture.md), [PyTorch mask semantics](https://docs.pytorch.org/docs/stable/generated/torch.nn.Transformer.html) and [Lab 02-02](../site/lab.html?lab=02-02).

## 4. Train from scratch

From the folder containing the saved file, use a fresh environment. These commands target Linux CPU with Python 3.12. On other platforms use the [PyTorch installer](https://pytorch.org/get-started/locally/) for your system and run the same script.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python tiny_run.py
```

The input starts with h and the first target is i. Trace the one-character shift in `loss`. Cross-entropy penalizes assigning low probability to the correct character. Each update clears old gradients, computes the loss, backpropagates and lets AdamW adjust the weights. Record the initial validation loss and the values after updates 1, 10 and 40.

Read [7 · Training loop](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/07-the-training-loop.md) and [PyTorch cross-entropy](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html). Then tackle [Lab 02-03](../site/lab.html?lab=02-03).

## 5. Diagnose a flat curve

Set the learning rate to zero. Predict which numbers will stay fixed. Run again and look for the validation assertion. Restore 0.01 and repeat. If learning still stalls, inspect the shifted labels and check that a parameter changes after one step. Stop on non-finite loss.

Use [17 · Debugging](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/17-debugging.md) with [Lab 01-04](../site/lab.html?lab=01-04).

## 6. Judge the evidence

Validation tests held-out examples without updating weights. Compare validation at step 10 with step 40. If training loss keeps falling while validation rises, which checkpoint would you keep? Note that the script logs training loss just before each update and validation just after it. Two held-out greetings say little about general language ability.

Read [10 · Evaluation](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/10-evaluation-during-pre-training.md) and [20 · Experiments](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/20-experiments.md). In [Lab 03-05](../site/lab.html?lab=03-05), change one variable and hold the target budget fixed.

## 7. Prove recovery and generate

A checkpoint stores enough state to continue. The example writes a temporary file at step 40, loads weights and optimizer state into fresh objects and checks the alphabet. It prints a restored greeting by choosing the highest-scoring next character repeatedly. Try the prompt `yo `. A familiar greeting could be memorized.

Look for **matched after update 41**. Both paths took the same next step and compared weights within tolerance. The file disappears on exit. For shuffled batches or dropout, also preserve data position and random generator states. Keep checkpoints outside Git and load only trusted files.

Pair [9 · Checkpoints](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/09-running-the-job.md) and [18 · Running the model](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/18-running-the-model.md) with [PyTorch saving and loading](https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html), [Lab 03-06](../site/lab.html?lab=03-06) and [Lab 02-04](../site/lab.html?lab=02-04).

**Finish** by recording your prediction, CPU, software versions, loop time, loss trace, failure diagnosis, recovery result and one generated sample. Explain one limitation. This is practice for the module assessments.

**Next experiment.** In a separate environment, follow the handbook’s [executable labs](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/LABS.md). Start with the CPU self-test, then compare its interrupted fixture run with yours. Identify how it checks dataset identity before resuming. Review its dependency pins and code before running it. [Return to the Arcade](../site/play.html).
