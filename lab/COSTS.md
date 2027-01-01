# How much time can I spend fixing a cheaper answer?

I’d try the cheaper model on tasks where I can check its work quickly. A service bill tells me what I paid. It leaves out the evenings I spend correcting notes.

## The test that changed what I count

In [one long-context test](../MAC.md#a-wrong-answer-that-was-really-a-refusal), the model wouldn’t return a planted access code. I initially counted every miss as a retrieval failure. When I read the replies, I saw refusals. An ordinary fact in the same position came back correctly. I’d now keep refusal and missing evidence separate before deciding to change the context window.

There’s a similar trap in measuring speed. On my Mac, the same compressed Qwen model [started answering a long prompt sooner](../MAC.md#a-minute-back-on-a-long-prompt) with Splash. I still don’t know whether I can complete a month of verified notes more cheaply. I need the time spent checking and correcting the results and the actual bill after changing plans.

## Run a fictional comparison

From the repository root with Python 3.10 or newer, run `python3 -IBS lab/costs.py --example`. It reads [three invented pairs](costs.example.csv) locally. No model, account or installation is needed beyond Python.

| At 100 tasks a month | Cloud | Local |
|---|---:|---:|
| Median time to first token | 1 second | 0.5 seconds |
| Median elapsed time through last model response | 10 seconds | 6 seconds |
| Extra correction time per task | 0 seconds | 30 seconds |
| Monthly fixed fees retained | $20 | $20 |
| Usage charges and power | $14 | $2 |
| Review and corrections valued at $24/hour | $20 | $40 |
| Total including time | $54 | $62 |

Both versions pass all three tasks after corrections. Local saves $12 in cash but adds 50 minutes of edits, valued here at $20. The break-even point is **18 extra seconds per task** at this hourly rate. With 30 seconds of extra work, I’d keep the cloud route for these tasks if the material could be shared. Private inputs that must stay on the device have a different set of options.

## Measure your own work

Pick a representative batch you have permission to process on both routes. Decide what makes an answer usable before you see it. For example, require the correct value, the right group and a supporting passage. Alternate which route you review first and hide the model name. Keep a separate record of why an answer failed, especially unsafe suggestions, missing evidence and refusals. A cheaper average can hide a failure you cannot accept.

Use the exact CSV header in the example. Give each assigned task one `cloud` row and one `local` row with the same anonymous alphanumeric `case_id`. Keep prompts, responses, names and filenames out of the file. Include retries in the same row. Store your measurements outside this repository.

| Field | What to record |
|---|---|
| `first_ms` | Time from submission to the first output token, in milliseconds. Leave blank only for a timeout with no output. |
| `elapsed_ms` | Time from submission through the final response or stop, including queues and retries. Pause the timer during human work. |
| `review_s`, `edits`, `fix_s` | Active seconds checking, number of corrections, and separate seconds making corrections. Include any rechecks in review. |
| `usage_usd` | Incremental charge for this task, including billed retries, power or fallback calls. Enter zero only if there is no incremental expense. |
| `outcome` | `accepted` after review, `rejected` if still unusable, or `timeout` if stopped by the deadline. |

Example settings for a fictional month, with a CSV supplied through standard input:

```sh
python3 -IBS lab/costs.py --monthly-tasks 100 --cloud-fixed 20 --local-fixed 20 --hourly 24 < ../measurements.csv
```

Use the fixed monthly fees you would actually pay under each plan. Dropping calls included in a flat subscription saves no cash until you change the bill. Include hardware or maintenance allocations if relevant. Use the same currency throughout. Recalculate for the next tier if usage changes the price.

Each monthly projection adds the fixed fee to assigned volume times mean incremental expense and mean human work valued at the hourly rate. Cost per accepted task divides that total by projected accepted volume. Rejected tasks and timeouts still cost money. If none pass, the unit cost is undefined. Elapsed model time is reported separately because a background job need not occupy a person. If waiting blocks work, measure that delay separately before making a rollout decision.

The report shows how many tasks each route alone got right under the review criterion. Read those cases before switching. Test with `python3 -BS -m unittest discover -s lab -p test_costs.py`.
