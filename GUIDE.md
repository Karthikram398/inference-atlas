# Inference engineering, the short version

How a language model answers a question, explained with one parcel receipt. The [full Atlas](https://karthikram398.github.io/inference-atlas/) follows the same missing delivery in much more depth, with diagrams you can play with.

**In five minutes**

- A model predicts the next word from everything in front of it. If a fact is missing, it can still sound sure. (Chapters 1 to 4)
- Searching for the right record, or letting the model say "I don't know", often helps more than a bigger model. (5 and 6)
- On your own computer, memory decides what runs. The model takes most of it, and long conversations take more. (7 to 10)
- The wait has two parts: reading your prompt, then writing the answer. Find out which one is slow before you fix anything. (11 to 13)
- A cheaper model can cost more once you count the time spent checking its work. (14 to 17)

## Chapters

**Start here: how a model works**

| | The question | What you’ll understand |
| ---: | --- | --- |
| 1 | [Did my parcel arrive on time?](#1-did-my-parcel-arrive-on-time) | The one example the whole guide uses |
| 2 | [What does a machine learn?](#2-what-does-a-machine-learn) | Weights, loss and training |
| 3 | [What changes with a language model?](#3-what-changes-with-a-language-model) | Tokens, attention, and why a confident answer can be wrong |
| 4 | [What if the photo cuts off a word?](#4-what-if-the-photo-cuts-off-a-word) | How a model reads images, and what OCR loses |
| 5 | [How does the answer reach beyond the receipt?](#5-how-does-the-answer-reach-beyond-the-receipt) | Search, tools and retrieval |
| 6 | [Would thinking longer settle the dispute?](#6-would-thinking-longer-settle-the-dispute) | When a second pass helps and when it repeats the mistake |

**What runs on your machine**

| | The question | What you’ll understand |
| ---: | --- | --- |
| 7 | [What actually runs the model?](#7-what-actually-runs-the-model) | Weights, tokenizer, chat template and engine |
| 8 | [Where does the buyer’s data travel?](#8-where-does-the-buyers-data-travel) | What leaves your machine, even with a local model |
| 9 | [What has to fit in memory?](#9-what-has-to-fit-in-memory) | Quantization, and why long chats need more room |
| 10 | [What does the model keep between words?](#10-what-does-the-model-keep-between-words) | The KV cache, and sharing it |

**Why it feels slow**

| | The question | What you’ll understand |
| ---: | --- | --- |
| 11 | [Where did the time go?](#11-where-did-the-time-go) | Reading the prompt (prefill) and writing the answer (decode) |
| 12 | [Why did a twice-as-fast model save only two seconds?](#12-why-did-a-twice-as-fast-model-save-only-two-seconds) | Amdahl’s law, and fixing the right wait |
| 13 | [What changes when other people show up?](#13-what-changes-when-other-people-show-up) | Batching, queues and caches |

**Deciding if it’s good enough**

| | The question | What you’ll understand |
| ---: | --- | --- |
| 14 | [How do you read a paper about this problem?](#14-how-do-you-read-a-paper-about-this-problem) | Turning a benchmark into a decision |
| 15 | [What would convince me it works?](#15-what-would-convince-me-it-works) | Evals, and testing one step at a time |
| 16 | [When does the cheaper answer cost more?](#16-when-does-the-cheaper-answer-cost-more) | Price per call against price per correct answer |
| 17 | [What should the buyer hear?](#17-what-should-the-buyer-hear) | Saying what you know and what you don’t |

## 1. Did my parcel arrive on time?

Here’s the receipt I use to explain most of what I’ve learned about language models.

> Ordered Tuesday · Promised Thursday · Delivered —

A person reads this and asks for the delivery scan. A model might confidently answer Thursday. Before buying a bigger model, I’d look at the prompt. Does it give the model a way to say “I don’t know”?

## 2. What does a machine learn?

Start with a simpler job. A receipt contains two dates. For each date, predict whether it describes a promise. Suppose a tiny classifier gives two points for a nearby “promised”, subtracts one for a nearby “ordered” and starts at minus one. Thursday scores one. Tuesday scores minus two.

A **weight** is a number that changes how strongly a feature influences the score. The starting offset is a **bias**. Feed a score into the sigmoid function, 1 / (1 + exp(−score)), and one becomes about 0.73. Minus two becomes about 0.12. Those are this toy model’s estimates. To check whether 0.73 is meaningful, look at many unseen examples near that score. How often are they actually promises?

### Where the weights come from

For a positive example with predicted probability 0.73, the negative log loss is about 0.31. At 0.12 the same positive example costs about 2.12. A confident mistake provides a strong reason to change the model.

For this classifier the derivative of that loss with respect to a weight is (prediction − label) × feature. If “promised” is present, the label is one and the prediction is 0.73, that derivative is −0.27. A gradient descent step with learning rate 0.1 increases the weight by 0.027. Backpropagation applies the chain rule to find gradients through many layers. An optimizer uses those gradients to update parameters.

I’d split test receipts by merchant. Randomly splitting rows can put the same layout on both sides and make a template reader look surprisingly clever. A cropped receipt missing the label is a different problem again. Changing a weight can’t restore a missing word.

## 3. What changes with a language model?

A language model can learn from the next token in text. During pretraining, the model assigns probabilities to possible continuations. The observed next token supplies a target. During ordinary inference I use the learned weights without updating them. The context changes as the answer grows.

A **tokenizer** maps text to vocabulary entries. Each token ID selects a row in an embedding table, a vector of learned numbers. The model also needs information about order. “Thursday followed Tuesday” and “Tuesday followed Thursday” contain the same words. Swapping them changes the claim.

### Why attention has three parts

Think about a position near the end of the receipt. A query represents what that position is looking for. A key describes what another position can match. A value carries information that the other position can contribute. In causal attention each position can use itself and earlier positions.

Suppose the allowed query–key scores after scaling are 0 and 2. Softmax exponentiates each score and divides by the total. The two shares are about 12% and 88%. If the corresponding values are the single numbers 5 and 10, the result is about 9.4. Real heads combine vectors. The scaling divides the dot product by the square root of the key dimension, which helps prevent very large scores from overwhelming softmax.

Multiple heads mix information in parallel. A projection combines their results. Residual connections add updates to the running representation, and a feed-forward network transforms each position. Many such blocks contribute to the answer. A high attention score on Thursday doesn’t prove the parcel arrived that day.

### Why a confident answer can still be wrong

The model produces a score, or logit, for each possible next token. Temperature changes how strongly the sampler favors higher scores. If Thursday is already the favorite, lowering temperature can make the same mistake more consistent. I’d add the delivery scan or explicitly allow “unknown” before adjusting sampling.

[Read the original attention paper](https://arxiv.org/abs/1706.03762)

## 4. What if the photo cuts off a word?

Crop the left side of the receipt until all you can see is “Thursday”. I can read every letter. I still have no idea whether the seller promised Thursday or the courier arrived on Thursday.

### How the date lost its meaning

Optical character recognition (OCR) turns marks on the page into text. Suppose the receipt has two columns, one for the labels and one for the dates. Reading down each column gives me “Ordered, Promised, Delivered, Tuesday, Thursday”. A blank cell has disappeared. Which row was empty?

I’d keep each word’s position on the page. If Thursday sits beside Promised and the Delivered row is visible and empty, I can record both observations. If the entire left column is missing, I’d ask for a wider photo. A sharper crop of the date won’t help.

A vision model can use the layout directly. One common design divides the image into patches and turns each patch into a vector the model can use alongside text. Shrink a whole page too far and the letters in a small label may blur together before the model ever sees them.

### A quick test

Make a second receipt with Thursday moved down one row. The set of words stays identical. If the answer stays identical too, inspect what reached the model. Did the extraction preserve the empty cell? Could you tell the two receipts apart from that input alone?

## 5. How does the answer reach beyond the receipt?

The buyer ordered two parcels on Tuesday. A search for “Thursday delivery” finds a Thursday scan for the other parcel. That’s a good match for the words in the question and a terrible answer for the buyer.

### Which record would settle this?

I’d let the buyer select the parcel from their orders. The application can check access and look up that shipment’s events by its exact identifier. A model can ask for a lookup, but the application decides which records the buyer can see.

Now suppose the buyer asks whether leaving the parcel in a locker counts as delivery. The carrier’s terms use the phrase “collection point”. This is where I’d try semantic search. An embedding model represents passages and questions as vectors. Similarity can surface a passage even when the wording differs. I’d narrow the search to the applicable carrier, service and policy date first, then keep the clause with the answer so I can check the interpretation.

### When to stop

Imagine the carrier returns “label created” and nothing else. Rephrasing the query five ways may keep finding that very same event. I’d tell the buyer which event I found and leave delivery unconfirmed. A failed lookup needs a different message. “I couldn’t reach the carrier” gives the buyer a reason to try again. “The carrier has no delivery scan” claims a check I never completed.

## 6. Would thinking longer settle the dispute?

Suppose three attempts give me Thursday, Thursday and “unknown”. A majority vote picks Thursday. All three attempts saw the same receipt with an empty delivery field. Counting votes gives the same mistaken reading two chances to win.

### A case where a second look helps

Now give the model a delivery scan stamped Friday at 01:10 UTC. The promise runs through Thursday at 23:59 at the destination. For this example the destination is four hours behind UTC.

A quick comparison of Friday with Thursday makes the parcel look late. Subtract four hours from the scan and it’s Thursday at 21:10 locally. The parcel arrived two hours and 49 minutes before the deadline.

An extra pass could catch the mismatch if I ask it to check which clock each date uses. Once I understand the mistake, I’d put the conversion in code and test it around midnight. For a real shipment I’d use the destination’s time zone and the date of the event, since the offset can change over the year.

### What would I pay for another pass?

I’d save the first answer and compare it with the revised one on cases with known outcomes. Suppose a review fixes six answers and breaks four that were correct. That buys two extra correct answers across the batch. Before paying for review on every request, I’d look at those four reversals. Did review turn an honest “unknown” into a promise to a buyer?

## 7. What actually runs the model?

I want to try the same receipt in two local apps. Both show the same model name. One answers “unknown”. The other keeps writing and eventually guesses Thursday. What did I actually change?

### What the download includes

A model’s weights are arrays of numbers. The configuration tells the engine how to use them, including how many layers to build. The tokenizer maps text to token IDs. A chat template formats the conversation, marking where the buyer’s question ends and the assistant should begin. These pieces can ship together or come from different places.

The inference engine loads the weights, allocates working memory and runs operations on the available hardware. A server can expose that engine to several apps. Each app can still add its own instructions or decide when to stop reading the answer.

### Where I’d start comparing

Suppose one app silently adds “If the date is missing, answer unknown”. The buyer sees the same text box in both apps, but the engines received different tasks. I’d compare the formatted prompts and token IDs on a fictional receipt before timing anything.

Then I’d hold the model revision, weight precision, sampling settings and output limit steady. I’d record the first request after loading separately from repeat requests. If one app keeps the model ready between questions, I want to know both how long I’ll wait tomorrow morning and how quickly I can ask the next question today.

## 8. Where does the buyer’s data travel?

Suppose I run the model on my laptop. I take a picture of the receipt and send it to an online service that reads the text. By the time my local model sees the word “Thursday,” another company has already received the buyer’s address.

### Who needs the original?

I’d start with the question the buyer asked. To check whether the parcel arrived on time, I need the promised deadline and a delivery event for the same parcel. I can read the receipt locally and ask the courier for the event using a tracking reference. That lookup still tells the courier which parcel I’m asking about.

If a separate model helps plan the work, I can give it a fictional receipt and ask how it would handle a missing scan. I can test its suggestion locally. To show where the plan failed, I could send back “three missing scans were counted as late.” Sending the three receipts would tell the planner a great deal more.

### What happens on a bad day?

I’d put a made-up street name in a test image, then deliberately let the lookup time out. Does the app quietly switch to a hosted reader? Does the error report include the image or extracted text?

I’d check outbound requests and saved logs during both runs. Finding the street name would tell me exactly where to investigate. Its absence alone wouldn’t clear the app. An uploaded photo could still contain the address as pixels.

## 9. What has to fit in memory?

A model with 35 billion parameters at exactly four bits each would need 17.5 billion bytes for weights alone. That’s about 16.3 GiB. Quantized files also need scales and other metadata. Some layers may stay at higher precision. The file size is only a starting point.

In a mixture of experts, a learned router selects a subset of networks for each token. Different tokens may select different experts. A small active parameter count can reduce arithmetic while the runtime still needs access to the full set of weights. This router operates inside a model. Choosing whether to call Qwen at all happens in the application.

### What a longer conversation costs

During generation the engine can keep keys and values for earlier tokens. Without that cache, a straightforward decoder would recompute earlier states on every step. The trade is memory. For a simple full-attention decoder, approximate the bytes as

```text
2 × layers × KV heads × head dimension
  × bytes per element × cached tokens × sequences
```

The two counts keys and values. At 32 layers, 8 KV heads, 128 numbers per head and 2 bytes per number, each token uses 128 KiB. At 32,768 tokens that’s 4 GiB for one sequence. Four independent conversations would take 16 GiB under these assumptions. Grouped-query attention shares keys and values across query heads. Count KV heads in this calculation.

The calculator uses this invented architecture. Sliding windows, hybrid layers, cache quantization, sharing and preallocation can all change what a real engine reserves. Check the runtime before deciding what will fit.

[How the KV cache works](https://huggingface.co/docs/transformers/en/cache_explanation)

## 10. What does the model keep between words?

The model has read the receipt and started writing “The parcel was”. When it processes “was,” it needs to work out which earlier details matter. Does it have to compute a fresh key and value for “Thursday” again?

In a causal decoder, adding a word at the end can’t change what an earlier position saw. Each layer can keep its earlier keys and values in a **KV cache**. The new position still has work to do. Its query scores the available keys and uses those scores to mix the values. With full attention, a longer history means more entries to consult on each step.

### How much can two requests share?

Suppose two buyers ask about different parcels. Both prompts start with the same 1,024 tokens of public delivery policy. Each ends with 128 tokens specific to one parcel. Assume 128 KiB per token and ignore allocation overhead.

Two separate copies use 2 × 1,152 × 128 KiB, or **288 MiB**. An engine that can share the entire policy prefix needs one copy of those 1,024 tokens plus two separate endings. That comes to **160 MiB**.

Now put the parcel details first. Even if the policy reads exactly the same afterward, its tokens can attend to different details. Their cached values may differ. I’d keep the stable instructions first where that preserves the meaning, then check the answers again. Changing the order can change which details the model follows.

## 11. Where did the time go?

**Prefill** is the work of processing the prompt. The engine has all the input tokens and can work on many positions in parallel. **Decode** generates a continuation. The next input depends on the token just chosen. The first output token can come from the logits at the end of prefill.

Consider a warm worker, a 12,000-token prompt, a prefill rate of 1,500 tokens per second and 101 output tokens. Prefill takes eight seconds. At 25 tokens per second, the remaining 100 tokens take four. A two-second queue puts the first token near ten seconds and the final token near fourteen. A user waiting for a JSON object may need all fourteen.

Doubling decode speed saves two seconds. Removing 6,000 irrelevant input tokens saves four at the assumed rate. But if I removed the delivery scan, I just paid for a quicker wrong answer.

### Why adding arithmetic can save time

A chip moves data between different kinds of memory. With a small batch, decoding can spend much of its time reading weights for one token. With many prompt positions, matrix operations can reuse weights across positions. The expensive part changes with the workload.

A simple attention implementation writes a large table of scores to memory. FlashAttention works in tiles and keeps running normalization statistics. When a new block contains a larger maximum score, it rescales earlier sums before combining them. That lets it compute exact attention in real arithmetic while avoiding a full intermediate table in slower memory. Floating-point results can still vary.

[FlashAttention paper](https://arxiv.org/abs/2205.14135) · [Transformer inference math](https://jax-ml.github.io/scaling-book/inference/)

## 12. Why did a twice-as-fast model save only two seconds?

Take the fourteen-second example from the last chapter. I wait two seconds in a queue, eight for the prompt and four for the rest of the answer. A benchmark says a new engine doubles the rate at which it generates tokens. How much sooner can I show the buyer a result?

Only those last four seconds shrink. The buyer now waits twelve seconds. Even if the engine could finish the answer instantly, the first ten seconds would still be there.

### Put a ceiling on the payoff

This is Amdahl’s law. If a fraction *f* of elapsed time gets faster by a factor *s*, the new time divided by the old time is (1 − f) + f / s. It assumes the pieces run in sequence and the remaining work stays unchanged. If a search runs while the model reads, measure the overlap before adding times together.

### Which wait would I fix?

If the buyer sees text as it arrives, I’d time the first sentence that tells them something useful. An instant “Happy to help” can hide a long wait for the answer. If a downstream program needs a complete record, I’d stop the clock when that record passes its checks.

Before switching engines I’d replay the same receipts, including long ones, with the same output requirements. I’d include the time spent retrying mistakes. That last check is why I kept two engines around on my Mac.

## 13. What changes when other people show up?

Imagine a long summary and several one-line receipt questions reaching one worker. A fixed batch can leave short requests waiting for the longest answer. Continuous batching lets new work enter when a sequence finishes. Chunking a long prefill can give existing requests a turn to decode sooner. Each change can affect both throughput and the pauses people notice.

### Three kinds of reuse

A search index can find the delivery scan. A prefix cache can save work on an identical opening sequence. A response cache can return a previous answer. If the scan has just arrived, the previous answer may be stale. Access rights and data versions matter even when the questions sound identical.

Suppose worker A has a reusable prefix, a three-second queue and one second of prompt work left. Worker B is idle but needs six seconds to process everything. A wins by two seconds. If its queue grows to seven seconds, B wins. The crossover is five seconds, assuming equal decode speed and no transfer cost.

PagedAttention divides cache storage into blocks so growing sequences can use noncontiguous memory. It helps with allocation and sharing. A block allocator still has to find room for the next block. When the service is full, decide whether to queue, defer or reject work before the machine starts struggling.

[How PagedAttention works](https://arxiv.org/abs/2309.06180)

## 14. How do you read a paper about this problem?

I’d like the buyer to spend less time waiting. The [PagedAttention paper](https://arxiv.org/abs/2309.06180) reports that vLLM handled two to four times the throughput of the systems it compared against at similar latency. What can I promise the buyer?

### Read the units first

Imagine one server finishes ten requests a second and another finishes twenty. On both, a typical buyer waits one second. The second server gets through twice as much work by handling more requests together. A buyer who has the server to herself may see no difference at all.

That’s an invented example. To understand the paper’s result, I’d look at what limited the earlier systems. Reserving room for long answers can leave a lot of memory unused when most answers end early. Allocating cache in smaller blocks as answers grow can make room for more requests at once.

### Would I see it on my receipts?

I’d pick two workloads. In one, a single buyer asks for a delivery date. In the other, many buyers arrive together, some with a line of text and others with pages of tracking history.

I’d keep the model, hardware and set of prompts fixed across engines. For each workload I’d record how many correct answers finish each second and how long the slowest five percent take. I’d also count dropped requests. If the gain only appears in the busy period, I’ve learned when the change could help and why a quiet laptop test might miss it.

## 15. What would convince me it works?

Suppose the input is a video of someone opening the parcel. A transcript might say “it finally came” while the date is only visible on a phone. Sampling every ten seconds can miss the one useful frame. OCR can misread a digit. I’d keep the original timestamp and surrounding frames so someone can check it. The same principle applies to a model extracting facts from saved videos.

I’d separate three tests. Did retrieval include the scan? Given the scan, did the model distinguish promised from delivered? Given a correct extraction, did the application compare the dates under the right rule? Each failure calls for a different repair.

### A test I’d run before changing models

Keep the promised date constant. Try an earlier delivery, a later delivery, a missing scan and two conflicting scans. Shuffle the records. Require the answer to point to the evidence it used. Keep related variations together when splitting evaluation data.

Report wrong answers, unnecessary holds and unsupported claims separately. Track time to first token, time to a usable result and slow requests. Include cold starts and deferred runs. A benchmark that drops every job that failed to start can make a machine look excellent on the very days it was least useful.

[Read the 48 GB Mac experiments](MAC.md) · [Sources and further reading](CREDITS.md)

## 16. When does the cheaper answer cost more?

Suppose I have 1,000 delivery questions. One model costs a cent per question. Another costs three cents. I’d happily pay the extra $20 if it saves enough work checking the answers.

### Put a price on the second look

Imagine the first model sends 80 cases to a person and the second sends 30. Each review costs $2. Assume both routes ultimately resolve every case correctly and all other costs are equal.

The first route costs $10 for inference plus $160 for review, or **$170**. The second costs $30 plus $60, or **$90**. I only have to avoid ten reviews to break even. In this example I avoid fifty.

### Which fifty disappeared?

A buyer sends a receipt with a blank delivery field. The first model asks someone to check the tracking history. The second declares the parcel arrived on Thursday. That looks like one fewer review until the buyer writes back.

I’d compare the same cases side by side, starting with those where one model asked for help and the other gave an answer. How many had a delivery scan the first model missed? How many had no scan at all? I’d also sample cases both models answered, since they could share the same mistake.

If the second route creates more than $80 in extra follow-up work, its apparent savings disappear. I’d track unsupported answers separately. A buyer who gives up may never show up in the follow-up bill.

## 17. What should the buyer hear?

We started with a receipt that promised Thursday and left the delivery date blank. Here’s what I’d send with only that evidence.

> The receipt says delivery was due Thursday. I can’t tell when it arrived. Do you have the carrier’s delivery confirmation?

That last question costs the buyer time. If I already have permission to look up the shipment, I should check it myself first.

### Change one fact

Suppose the carrier records a Friday delivery for the same parcel, the day after the Thursday deadline. Now I can say “The carrier marked it delivered on Friday, one day late.” If the buyer says they never received it, the carrier’s record is exactly what they’re disputing. Repeating the date won’t settle that question.

I’d keep the promised date, the carrier event and the buyer’s report separate. A summary that collapses all three into “delivered” makes the next person start the investigation over.

### What I’d test before shipping

Give someone the response without the underlying records. Ask them what happened, how we know and what they’d do next. Then show them the records. If they thought a refund had been approved or a person had signed for the package, find the sentence that gave them that impression. A correct date can still leave someone with the wrong idea.
