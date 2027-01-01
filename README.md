# Inference Atlas

I gave a language model a long document. It took more than a minute and a half to start answering. Then I ran the same model on the same Mac using a different program. This time it started answering in under 40 seconds.

I wanted to understand where that minute went. I started taking notes as I read Philip Kiely’s [*Inference Engineering*](https://www.baseten.co/inference-engineering/book/) and watched talks about how language models work. Those notes grew into a guide to what happens between pressing Send and getting an answer you can use.

**[Read Inference Atlas](https://karthikram398.github.io/inference-atlas/)** · [Short text edition](GUIDE.md) · [My Mac experiments](MAC.md)

## Two rules tied on accuracy. Which one would I use?

A support ticket names Cedar as the owner. A note on that same record says Cedar withdrew and Atlas took over. My first rule sent it to Cedar without reading the note.

I [tested four tickets with both an owner and a note](lab/README.md#when-the-field-and-the-note-disagree). Trusting the field made two wrong assignments. Holding all four for review prevented those mistakes but delayed two clear assignments. Both rules got two decisions right.

I chose review for these mixed records because a wrong handoff can leave someone waiting on a team that has already stepped away. If most notes simply confirm the owner, I’d revisit how much extra work that creates.

## Why the guide starts with a missing parcel

It’s Friday. A buyer says their order hasn’t arrived. The receipt says delivery was promised for Thursday. What can you tell them?

The date is easy to read. The hard part is noticing what it means. The receipt tells you when the seller promised delivery. You’d need another record to know whether the carrier delivered the parcel.

I kept coming back to that example because it helped me decide what to fix. If a photo cuts off the word *promised*, I want to see what the model actually received. If the delivery scan belongs to a different order, I want to know how the system picked that record. Giving the model longer to think won’t recover the missing word or find the right order on its own.

[Follow the buyer’s question](https://karthikram398.github.io/inference-atlas/#start) for the whole story. Open a diagram when you want more detail, then use **Back to story** to pick up where you left off. **Terms** explains unfamiliar words.

## What I changed on my Mac

I measured how long it took two programs to produce the first token, the first piece of the answer. I timed two runs per program with the same compressed Qwen model on one 48 GB Mac.

| Approximate prompt length | llama.cpp | Splash |
| --- | ---: | ---: |
| 15,000 tokens | 28–29 seconds | 11 seconds |
| 48,000 tokens | 92–98 seconds | 36–38 seconds |

I often want a short answer from a long document, so I chose Splash for everyday use. If I were writing long reports, I’d also time how long it takes to finish one. The two setups used different ways of accelerating the work, so these numbers describe my machine and settings.

I kept llama.cpp installed. On a separate task, I asked the model to find and count items in a long list. Splash missed the same example eight times in eight attempts. With llama.cpp it got that example right four times in four attempts.

That changed what I ask for. I want to see which items the model selected before I trust the total. Python can count a list perfectly even when the model left something out.

## Where to go next

| If you’re wondering… | Start here |
| --- | --- |
| Why does the first word take so long? | [Time spent reading and writing](https://karthikram398.github.io/inference-atlas/#time) |
| How much can I run on my computer? | [Inside a 48 GB Mac](https://karthikram398.github.io/inference-atlas/#mac) |
| What actually moves through memory? | [The 3D lab](https://karthikram398.github.io/inference-atlas/#space) |
| How do I trace a wrong answer? | [Evidence and reliability](https://karthikram398.github.io/inference-atlas/#quality) |
| When can I skip a model call? | [Compare rules and a local model on 12 fictional tickets](lab/README.md) |

<details>
<summary>All 17 chapters, in reading order</summary>

- 00 · [Did the parcel arrive?](https://karthikram398.github.io/inference-atlas/#start)
- 01 · [Inside inference](https://karthikram398.github.io/inference-atlas/#map)
- 02 · [How a model writes an answer](https://karthikram398.github.io/inference-atlas/#model)
- 03 · [What the model can perceive](https://karthikram398.github.io/inference-atlas/#media)
- 04 · [How an answer becomes work](https://karthikram398.github.io/inference-atlas/#agent)
- 05 · [When to think longer](https://karthikram398.github.io/inference-atlas/#reason)
- 06 · [From a download to a service](https://karthikram398.github.io/inference-atlas/#tools)
- 07 · [Inside a local workstation](https://karthikram398.github.io/inference-atlas/#mac)
- 08 · [Why moving data takes time](https://karthikram398.github.io/inference-atlas/#chip)
- 09 · [From a Mac to a model](https://karthikram398.github.io/inference-atlas/#space)
- 10 · [Where the seconds go](https://karthikram398.github.io/inference-atlas/#time)
- 11 · [What does a faster run buy you?](https://karthikram398.github.io/inference-atlas/#measure)
- 12 · [When requests compete](https://karthikram398.github.io/inference-atlas/#serve)
- 13 · [Reading the MFlashKV paper](https://karthikram398.github.io/inference-atlas/#paper)
- 14 · [Did the system get it right?](https://karthikram398.github.io/inference-atlas/#quality)
- 15 · [Who gets paid for the answer?](https://karthikram398.github.io/inference-atlas/#market)
- 16 · [Where the evidence comes from](https://karthikram398.github.io/inference-atlas/#sources)

</details>

## Reading offline and checking the sources

The guide fits in [one HTML file](index.html). Download the raw file and open it in a browser. The diagrams and calculators work offline. You’ll need a connection to follow links to the original papers and talks.

The parcel is fictional. The sliders use illustrative numbers. The [experiment notes](MAC.md) explain what I measured on my own machine.

I used [Excaliflow](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/advanced_llm_apps/excaliflow) for the diagrams and AI coding tools to help build the guide. To show which component calls which, I contributed [sequence diagram support](https://github.com/Shubhamsaboo/awesome-llm-apps/pull/1442) to Excaliflow. I’ve collected the [books, talks and papers](CREDITS.md) that helped me, with [more detailed notes on the sources](https://karthikram398.github.io/inference-atlas/#sources).
