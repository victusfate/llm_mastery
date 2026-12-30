"""Worked example. Run with Python and PyTorch 2.6+ on CPU."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import torch
from torch import nn

# Each document teaches a two-word greeting. Hold out combinations.
train = ["hi " + name + "!" for name in ("sam", "kim", "tom")] + [
    "yo " + name + "!" for name in ("kim", "tom", "max")
]
valid = ["hi max!", "yo sam!"]
alphabet = sorted(set("".join(train)))
width = 16
context = 6


def encode(text):
    return [alphabet.index(char) for char in text]


def decode(ids):
    return "".join(alphabet[i] for i in ids)


class TinyLM(nn.Module):
    def __init__(self):
        super().__init__()
        self.token = nn.Embedding(len(alphabet), width)
        self.position = nn.Embedding(context, width)
        self.block = nn.TransformerEncoderLayer(
            width, nhead=2, dim_feedforward=2 * width, dropout=0, batch_first=True
        )
        self.head = nn.Linear(width, len(alphabet))

    def forward(self, ids):
        length = ids.size(1)
        x = self.token(ids) + self.position(torch.arange(length))
        # Block keys to the right of each query, including during training.
        future = torch.ones(length, length, dtype=torch.bool).triu(1)
        return self.head(self.block(x, src_mask=future))


def loss(model, documents):
    ids = torch.tensor([encode(text) for text in documents])
    logits = model(ids[:, :-1])
    return nn.functional.cross_entropy(logits.transpose(1, 2), ids[:, 1:])


@torch.no_grad()
def evaluate(model):
    model.eval()
    return loss(model, valid).item()


def update(model, optimizer):
    model.train()
    optimizer.zero_grad()
    value = loss(model, train)
    if not torch.isfinite(value):
        raise ValueError("Non-finite loss. Check the learning rate and inputs.")
    value.backward()
    optimizer.step()
    return value.item()


@torch.no_grad()
def generate(model, prompt):
    model.eval()
    ids = encode(prompt)
    while len(ids) <= context:
        scores = model(torch.tensor([ids]))[0, -1]
        ids.append(scores.argmax().item())
    return decode(ids)


def main():
    torch.set_num_threads(1)
    torch.manual_seed(7)
    assert set(train).isdisjoint(valid)
    assert all(len(t) == context + 1 and decode(encode(t)) == t for t in train + valid)
    model = TinyLM()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.01)
    print("alphabet", alphabet, "parameters", sum(p.numel() for p in model.parameters()))
    # Changing the suffix must leave predictions for the shared prefix alone.
    pair = model(torch.tensor([encode("hi sam"), encode("hi kim")]))
    torch.testing.assert_close(pair[0, :3], pair[1, :3])
    before = evaluate(model)
    print("initial validation", before, "sample", generate(model, "hi "))
    start = perf_counter()
    for step in range(1, 41):
        value = update(model, optimizer)
        if step in (1, 10, 40):
            print(step, "pre-update train", value, "post-update validation", evaluate(model))
    print("loop seconds", perf_counter() - start, "targets", step * context * len(train))
    assert evaluate(model) < before, "Check label shift, gradients and optimizer step"

    # Fixed batch, no dropout or sampling. Test recovery in this same script.
    with TemporaryDirectory() as folder:
        path = Path(folder) / "run.pt"
        torch.save(dict(weights=model.state_dict(), optimizer=optimizer.state_dict(),
                        step=step, alphabet=alphabet), path)
        state = torch.load(path, weights_only=True, map_location="cpu")
        assert state["alphabet"] == alphabet
        restored = TinyLM()
        restored.load_state_dict(state["weights"])
        resumed = torch.optim.AdamW(restored.parameters())
        resumed.load_state_dict(state["optimizer"])
        print("restored sample", generate(restored, "hi "))
        update(model, optimizer)
        update(restored, resumed)
        torch.testing.assert_close(model.state_dict(), restored.state_dict())
        print("matched after update", state["step"] + 1)


if __name__ == "__main__":
    main()
