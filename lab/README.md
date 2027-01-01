# Which requests need a model?

An assignment field says “Cedar”. In a different record, the note says one team offered to help and another took responsibility. A rule can read the field. The note takes some interpretation.

I wrote twelve synthetic cases, each with four records. Six should be put on hold. The rest have a current owner, sometimes written in prose. Each case appeared three times in a different batch order.

| Policy | Correct decisions | Model calls | Unnecessary holds |
| --- | ---: | ---: | ---: |
| Read explicit fields only | 24/36 | 0 | 12 |
| Ask local Qwen every time | 36/36 | 36 | 0 |
| Use Qwen only for prose | 36/36 | 12 | 0 |

The last row is a separate run. The rule checks ID, revision and uniqueness first. Missing or conflicting records stay on hold. A single current record with an explicit owner goes straight through. The remaining 12 decisions went to Qwen.

The same 12 cases recur. I supplied the records, so this measures the step after retrieval. I’d next try a handwritten note that contradicts a structured field, an assignment that was withdrawn and a spelling variant the generator never creates. I’d measure wrong assignments separately from needless holds.

## Try it offline

In this folder with Python 3.10 or newer, run

```sh
python3 -BS -m unittest -q
python3 -IBS routing.py
```

The tests check scoring, routing, call counts and repeatability using stand-ins. The second command runs only the rule baseline. [Recorded aggregate results](results.json) come from the original runs. The local worker and its settings are excluded. To test a model of your own, pass a function accepting a synthetic packet and returning a team or HOLD to `evaluate` and `gated_trial` in [routing.py](routing.py). The former simulates conditional calls from the model-only run. The latter actually skips calls.
