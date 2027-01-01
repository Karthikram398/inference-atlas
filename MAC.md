# What I hand to my Mac, and what I don't

Qwen is a free model I run on my own MacBook. llama.cpp and Splash are two programs that can run it. I wanted to know how much of a project I could give that model, and where I still needed Claude.

**In short**

- I let a local model **read and extract**. I don't let it **count, compare or judge**.
- I chose the faster program, knowing it gets one counting question wrong every time. Python counts now, so I don't pay for that mistake.
- Running the model on my laptop wasn't enough to keep things private. In a test with a made-up document, my own checking step sent a line of it to the cloud.

![Who does what. I set the goal and the bar, Claude plans, Qwen reads on my Mac, Python counts and checks, and I decide whether it's good enough.](who-does-what.png)

The first thing I measured was how long I had to wait for an answer to **start**. I spend a lot of time asking questions about long documents. Even when the answer is a single line, the model has to process the input first. That part of inference is called *prefill*.

## A minute back on a long prompt

I ran the same quantized Qwen model using two different inference engines. Quantization stores the model’s weights at lower precision so they take up less memory.

| Approximate input length | llama.cpp | Splash |
| --- | ---: | ---: |
| 15,000 tokens | 28–29 seconds | 11 seconds |
| 48,000 tokens | 92–98 seconds | 36–38 seconds |
| 101,000 tokens | 242 seconds | 81 seconds |

These are rounded times to the first token from two benchmark passes per engine on one Mac. They include the work needed to begin responding. A long answer still takes time to generate. The engines used different acceleration methods, so this comparison applies to the two setups I tried.

I picked Splash for everyday use. I kept llama.cpp available because one task kept going wrong on Splash. I asked the model to find items in a long list and count them. Across the runs in my final comparison, it missed the same example eight times out of eight. On llama.cpp it got that example right four times out of four. Now the model returns the items, and Python checks them against the source and counts them.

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

The rules alone held 12 cases that could have been assigned. Adding Qwen for those cases avoided 24 of the 36 calls the model-only approach made. This was a small test with cases I made up, and I supplied the right records. I don’t know yet how it would do on 36 unfamiliar tickets.

## Which jobs did I hand over?

I gave Qwen 40 of my study notes, and Claude checked what came back against the originals.

| Job | How Qwen did | Who does it now |
| --- | --- | --- |
| Pull out the key points | 48 of 49, in the 4 or so notes checked in full. It also invented one step and dropped one caution | Qwen, and someone checks |
| Copy quotes exactly | 274 of 274 | Qwen, and Python checks each one |
| Decide whether a note says something new | Agreed with Claude on 14 of 20 | Claude |
| Count items in a long list | Wrong on the same example, 8 times out of 8 | Python |

Agreeing 14 times out of 20 sounds close. It means six notes I'd have read for nothing or skipped by mistake, so I kept that job with Claude.

## The leak was in my checking step

I tested the setup with a made-up private document. The local model did its job and nothing left the laptop. Then my check ran. It searched the file for a date of birth to confirm the answer, and printed the matching line into the cloud conversation.

I replaced that step with a tool that only returns how many times a value appears. When I ran the same test again, nothing was sent.

## A wrong answer that was really a refusal

To test long documents, I hid an "access code" in the text and asked for it. At about 48,000 tokens, one of my two test prompts failed 6 times out of 6 on llama.cpp. It looked like the model had forgotten.

Then I read the replies. It had found the code and refused to repeat it, because a secret code hidden in a document looks like a trick. I swapped in an ordinary fact at the same spot and it found it. The test was badly written. The model's memory was fine.

## What I want to try next

A fresh batch of study notes. Qwen suggests the claims, a script flags any claim without a source, and I time how long I spend fixing them. I haven't run it yet.

The private notes stay on the Mac. Claude would only see the counts I've approved, because whatever I put in a cloud review has left the machine.
