# Inference Atlas

**[Open the interactive Atlas ↗](https://karthikram398.github.io/inference-atlas/)** · 17 chapters · No sign-in or installation

I got a language model running on my 48 GB Mac. It took about 37 seconds to start answering a 48,000-token prompt. On a separate test, I asked it to find a few items in a long list and count them. It got the same example wrong eight times.

I wanted to know what was going on between hitting Enter and seeing the first word. These are my notes from studying inference engineering and trying things on my own machine.

**[Read the text edition](GUIDE.md)** or **[skip to the Mac experiments](MAC.md)**. For the interactive edition, download the ZIP from the Code menu, unzip it and open **index.html** in a browser. It works offline. You don’t need a model, a key or a Python installation.

## What you can try

- Give a model a receipt with two dates. Work out which question it can actually answer.
- Change the number of bits per weight and the length of a conversation. See what still fits beside your other apps.
- Compare time to first token with time to finish. Try making the model read faster when the answer itself is long.
- Decide which parts of a batch you’d delegate to a model. Compare your choice with a [small routing experiment](lab/README.md).

## The question I’m still working on

Could Claude Code help set the plan and review a few milestones while a local model and ordinary code handle the work in between? I’ve tested parts of that idea. The full experiment is still open.

Philip Kiely’s [Inference Engineering](https://www.baseten.co/inference-engineering/book/) got me thinking about these questions. I’ve linked the [book, talks and papers](CREDITS.md) that helped me get unstuck.

I rewrote these notes around one question. Can a receipt prove that a parcel arrived on time? The example receipt and routing cases are fictional. The Mac measurements are from one machine. The calculators use illustrative inputs.
