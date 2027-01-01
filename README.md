# Inference Atlas: inference engineering, explained simply

What happens between asking an AI something and getting the answer back? That part is called inference. This guide explains it from the beginning, by following one missing parcel.

**[Open the interactive guide ↗](https://karthikram398.github.io/inference-atlas/)** · 17 chapters, 14 diagrams you can play with and a 3D lab · No sign-in or installation

**In short**

- **The problem:** I got a language model running on my 48 GB Mac. With a long document it took a minute and a half to start answering, and I wanted to know why.
- **What I built:** the guide I wanted that day. It follows one parcel receipt, and each chapter opens up as far as you want to go.
- **What I learned:** the faster setup kept getting one count wrong. I still chose it, and let Python do the counting. [Here's why](MAC.md).

## Pick where to start

- **I'm new to this.** Read [the parcel story](https://karthikram398.github.io/inference-atlas/#start) from top to bottom. You can stop there and still get the idea.
- **I want to run a model on my own computer.** Go to [inside a local workstation](https://karthikram398.github.io/inference-atlas/#mac).
- **Mine is slow.** Go to [where the seconds go](https://karthikram398.github.io/inference-atlas/#time).
- **I have to decide if it's good enough.** Go to [did the system get it right](https://karthikram398.github.io/inference-atlas/#quality).
- **Just show me what you tried.** Read [what I hand to my Mac, and what I don't](MAC.md).

## Why I built it

Most explanations I found were either "AI is like a brain" or a page of equations. I understood the words and still couldn't answer a simple question: should I buy more memory, pick a smaller model or write a shorter prompt?

So I kept one small example and asked everything through it. A receipt says a parcel was promised for Thursday. The delivery date is blank. Did it arrive on time? A careful person says "I can't tell". Getting a model to say the same thing takes you through almost everything in this guide.

## All 17 chapters

**Follow the parcel**

| | Chapter | What you'll understand |
| ---: | --- | --- |
| 0 | [Did the parcel arrive?](https://karthikram398.github.io/inference-atlas/#start) | The whole story, start to finish. Read this one first |

**How a model works**

| | Chapter | What you'll understand |
| ---: | --- | --- |
| 1 | [Inside inference](https://karthikram398.github.io/inference-atlas/#map) | A map of everything that happens after you press send |
| 2 | [How a model writes an answer](https://karthikram398.github.io/inference-atlas/#model) | Tokens, attention, and why a confident answer can be wrong |
| 3 | [What the model can perceive](https://karthikram398.github.io/inference-atlas/#media) | Images, voice and video, and what gets lost on the way in |
| 4 | [How an answer becomes work](https://karthikram398.github.io/inference-atlas/#agent) | Agents, tools and looking things up |
| 5 | [When to think longer](https://karthikram398.github.io/inference-atlas/#reason) | When a second pass helps, and when it repeats the mistake |

**What runs on your machine**

| | Chapter | What you'll understand |
| ---: | --- | --- |
| 6 | [From a download to a service](https://karthikram398.github.io/inference-atlas/#tools) | Model files, engines and apps, pulled apart |
| 7 | [Inside a local workstation](https://karthikram398.github.io/inference-atlas/#mac) | What fits on a 48 GB Mac, and what leaves it |
| 8 | [Why moving data takes time](https://karthikram398.github.io/inference-atlas/#chip) | Why a model can fit and still feel slow |
| 9 | [From a Mac to a model](https://karthikram398.github.io/inference-atlas/#space) | The 3D lab. Watch one request move through memory |

**Why it feels slow**

| | Chapter | What you'll understand |
| ---: | --- | --- |
| 10 | [Where the seconds go](https://karthikram398.github.io/inference-atlas/#time) | Reading your prompt, then writing the answer |
| 11 | [What does a faster run buy you?](https://karthikram398.github.io/inference-atlas/#measure) | Speed numbers, and what they hide |
| 12 | [When requests compete](https://karthikram398.github.io/inference-atlas/#serve) | Queues, batches and sharing one model |
| 13 | [Why keep a long history?](https://karthikram398.github.io/inference-atlas/#paper) | How to read a research paper, with one worked example |

**Deciding if it's good enough**

| | Chapter | What you'll understand |
| ---: | --- | --- |
| 14 | [Did the system get it right?](https://karthikram398.github.io/inference-atlas/#quality) | Evals, and finding the first step that went wrong |
| 15 | [Who gets paid for the answer?](https://karthikram398.github.io/inference-atlas/#market) | What a correct answer really costs |
| 16 | [Where the evidence comes from](https://karthikram398.github.io/inference-atlas/#sources) | Every source, with its limits |

Short on time? [The short version](GUIDE.md) tells the same parcel story in plain text.

## What I learned on my own Mac

- **Most of the wait was reading.** With a prompt of about 100,000 tokens (a token is a word or part of one), one setup started answering after 242 seconds and the other after 81.
- **Free memory shrinks as you work.** Three long jobs ran on a fresh start. After a batch of tests the same three were refused, because less memory was free.
- **Some jobs don't need a model.** In a [small test](lab/README.md), simple rules handled two thirds of the decisions, and the model was only needed for the rest.

The full story, with what went wrong, is in [What I hand to my Mac, and what I don't](MAC.md).

## What I used

| Part | Choice |
| --- | --- |
| Guide | One HTML file, with [Excaliflow](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/advanced_llm_apps/excaliflow) diagrams inside |
| Model | Qwen4-35B-A3B, compressed to about 4 bits |
| Engines | Splash every day, llama.cpp when I need a second opinion |
| Machine | MacBook Pro, M5 Pro, 48 GB |
| Building it | Claude Code and Codex wrote most of the page with me. The questions, the experiments and the decisions are mine |

## Where the ideas came from

Philip Kiely's [Inference Engineering](https://www.baseten.co/inference-engineering/book/) got me started. The [full list of books, talks and papers](CREDITS.md) is here.

The receipt and the routing cases are made up. The Mac timings come from one machine, and the sliders use example numbers, so treat them as a way to think and check your own setup.
