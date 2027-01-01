# Which requests need a model?

An assignment field says “Cedar”. In a different record, the note says one team offered to help and another took responsibility. A rule can read the field. The note takes some interpretation.

## Original experiment

I wrote twelve synthetic cases, each with four records. Six should be put on hold. The rest have a current owner, sometimes written in prose. Each case appeared three times in a different batch order.

| Policy | Correct decisions | Model calls | Unnecessary holds |
| --- | ---: | ---: | ---: |
| Read explicit fields only | 24/36 | 0 | 12 |
| Ask local Qwen every time | 36/36 | 36 | 0 |
| Use Qwen only for prose | 36/36 | 12 | 0 |

The last row is a separate run. The rule checks ID, revision and uniqueness first. Missing or conflicting records stay on hold. In this set a current record with an explicit owner never carries a note. The rule assigns those tickets directly. The remaining 12 decisions went to Qwen.

These 36 decisions cover 12 distinct cases. I supplied the records, so this tests the decision after retrieval. It tells me how many calls I skipped on these examples. It leaves the cost of retrieving evidence and reviewing holds open.

## When the field and the note disagree

The original cases included conflicting rows. They missed a different problem. What if a single current row names Cedar, but its note says Cedar withdrew and Atlas accepted ownership?

I added [four separate cases](routing.py) and scored each once without a model. I marked two for review because the field and note conflict. On the other two, the note confirms ownership or just mentions when to call the customer.

| Rule | Correct decisions | Wrong assignments | Unnecessary holds |
| --- | ---: | ---: | ---: |
| Use the owner field | 2/4 | 2 | 0 |
| Hold mixed records for review | 2/4 | 0 | 2 |

The new rule sends any current record with an owner and a nonblank note to review. It cannot tell which source takes priority. The old rule assigned all four. In these cases, a wrong assignment includes routing a ticket that should have waited for review.

I’d ask the team who can override an assignment and how they record the change. Until that’s clear, I’d track wrong assignments and minutes spent reviewing holds on a fresh sample. These four examples illustrate the tradeoff. They can’t tell us how often it happens.

## Try it offline

In this folder with Python 3.10 or newer, run

```sh
python3 -BS -m unittest -q
python3 -IBS routing.py
```

The tests check scoring, routing, call counts and repeatability using stand-ins. The second command reports the original rule baseline and the separate mixed-record comparison. Both run offline.

[Recorded aggregate results](results.json) come from the original runs. The local worker and its settings are excluded. To test a model of your own, pass a function accepting a synthetic packet and returning a team or HOLD to `evaluate` and `gated_trial` in [routing.py](routing.py). The former simulates conditional calls from the model-only run. The latter actually skips calls.
