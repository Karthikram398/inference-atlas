# What can I hand off to a 48 GB Mac?

I want Claude Code to help me plan a project and check my work at milestones. In between, how much can I do on the laptop I already have?

One thing I measured was how long I had to wait for an answer to **start**. I spend a lot of time asking questions about long documents. Even when the answer is a single line, the model has to process the input first. That part of inference is called *prefill*.

## A minute back on a long prompt

I ran the same quantized Qwen model using two different inference engines. Quantization stores the model’s weights at lower precision so they take up less memory.

| Approximate input length | llama.cpp | Splash |
| --- | ---: | ---: |
| 15,000 tokens | 28–29 seconds | 11 seconds |
| 48,000 tokens | 92–98 seconds | 36–38 seconds |

These are rounded times to the first token from two benchmark passes per engine on one Mac. They include the work needed to begin responding. A long answer still takes time to generate. The engines used different acceleration methods, so this comparison applies to the two setups I tried.

I picked Splash for everyday use. I kept llama.cpp available because one task kept going wrong on Splash. I asked the model to find items in a long list and count them. Across the runs in my final comparison, it missed the same example eight times out of eight. On llama.cpp it got that example right four times out of four. Now I’d have the model return the items, check them against the source and let Python count them.

## It fit this morning. Why won’t it run now?

The CPU and GPU share those 48 GB with my other apps. The weights take up space, and the model also keeps intermediate results from the text it has processed so it can reuse them. That working memory can grow as a session goes on.

In one Splash session, the system reported about 8.8 GB of reclaimable memory just after loading the model. I ran three long tasks successfully. After a batch of evaluations, about 6.8 GB remained. My memory check deferred all three tasks when I tried them again, even the shortest one.

That changed what I check before starting a batch. Can the machine take the next job **right now**? If it’s too tight, I’d rather leave the job queued and release the idle model than have a private document quietly sent to a remote service.

## Does every task need a model?

Imagine a support ticket with two names in its history. One team offered to help. Another accepted responsibility. A model might help interpret that sentence. If the current record already has a single owner in a dedicated field, Python can read it directly.

I made 12 fictional cases and shuffled them through three passes. Each had four records. The code checked the ticket and revision, held missing or conflicting evidence for review, and asked Qwen only when the assignment was in prose.

| Approach | Correct decisions | Model calls |
| --- | ---: | ---: |
| Rules alone | 24/36 | 0 |
| Qwen every time | 36/36 | 36 |
| Rules first, Qwen for prose | 36/36 | 12 |

The rules alone held 12 cases that could have been assigned. Adding Qwen for those cases avoided 24 of the 36 calls the model-only approach made. That says something useful about this mix of work. It doesn’t tell me how well the system would handle 36 unfamiliar tickets, or whether it could retrieve the right records in the first place. I supplied the records.

## What I want to try next with Claude Code

![Proposed trial. Claude Code helps set a test. Qwen extracts claims locally. A script checks references. I approve aggregate results before Claude Code reviews them.](milestones.png)

For a batch of study notes, I’d ask Claude Code to help define what a good note needs. One test could be whether every numerical claim points back to a source passage. I’d keep the source material on the Mac, use Qwen to suggest claims and have a local script flag missing references.

At the first milestone I’d share only reviewed aggregate counts and an invented example of a failure. Claude Code could help me decide which check to change. I’d then try the revision on fresh material and count how often I still had to correct a note myself.

I’d hold back a fresh batch for the final check. I’d compare the time I spend correcting notes and the fraction of unsupported claims that slip through. I’d also log deferred jobs, since even a highly accurate worker is frustrating if it’s rarely available.

That experiment is still ahead of me. A local model can reduce cloud calls, but whatever I put in a cloud review is still leaving the machine.
