# answer-checker

A small deterministic checker that compares each sentence in an answer with the closest sentence in a reference document. It uses only the Python standard library at runtime; pytest is needed to run the tests.

## Run

From this directory:

```sh
python check.py examples/refund_policy.txt examples/mixed_answer.txt
```

Run the examples as tests with:

```sh
python -m pytest
```

The CLI prints one line per answer sentence with its verdict, overlap score, and best matching reference sentence.

## How it works

The checker lowercases text, strips punctuation through tokenization, removes a small set of stop words, and scores the fraction of claim tokens present in each reference sentence. Scores at or above `SUPPORTED_THRESHOLD` are supported; scores at or above `PARTIAL_THRESHOLD` are partial; lower scores are unsupported. If a claim contains a number, amount, percentage, or common duration not present in its best match, it cannot be marked supported. Thresholds are named constants in `check.py`.

## Known limitation

Token overlap is not semantic understanding: a fluent paraphrase may score poorly, while a sentence with many shared words may score well despite changing their meaning.

## Where it gets it wrong

- **Negation:** “Refunds are not available within 30 days of purchase.” scores `SUPPORTED` (0.86), because overlap ignores “not”. This is a known failure, covered by an expected-failure test.
- **Paraphrase:** “You can get your money back within thirty days.” scores `UNSUPPORTED`, because the wording differs from the policy.
- **Number formats:** “30 days” and “30-day”, or “thirty” and “30”, do not match as equivalent quantities.
