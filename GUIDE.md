# Did my parcel arrive on time?

Here’s the receipt I use to explain most of what I’ve learned about language models.

> Ordered Tuesday · Promised Thursday · Delivered —

A person reads this and asks for the delivery scan. A model might confidently answer Thursday. Before buying a bigger model, I’d look at the prompt. Does it give the model a way to say “I don’t know”?

## 1. What does a machine learn?

Start with a simpler job. A receipt contains two dates. For each date, predict whether it describes a promise. Suppose a tiny classifier gives two points for a nearby “promised”, subtracts one for a nearby “ordered” and starts at minus one. Thursday scores one. Tuesday scores minus two.

A **weight** is a number that changes how strongly a feature influences the score. The starting offset is a **bias**. Feed a score into the sigmoid function, 1 / (1 + exp(−score)), and one becomes about 0.73. Minus two becomes about 0.12. Those are this toy model’s estimates. To check whether 0.73 is meaningful, look at many unseen examples near that score. How often are they actually promises?

### Where the weights come from

For a positive example with predicted probability 0.73, the negative log loss is about 0.31. At 0.12 the same positive example costs about 2.12. A confident mistake provides a strong reason to change the model.

For this classifier the derivative of that loss with respect to a weight is (prediction − label) × feature. If “promised” is present, the label is one and the prediction is 0.73, that derivative is −0.27. A gradient descent step with learning rate 0.1 increases the weight by 0.027. Backpropagation applies the chain rule to find gradients through many layers. An optimizer uses those gradients to update parameters.

I’d split test receipts by merchant. Randomly splitting rows can put the same layout on both sides and make a template reader look surprisingly clever. A cropped receipt missing the label is a different problem again. Changing a weight can’t restore a missing word.

## 2. What changes with a language model?

A language model can learn from the next token in text. During pretraining, the model assigns probabilities to possible continuations. The observed next token supplies a target. During ordinary inference I use the learned weights without updating them. The context changes as the answer grows.

A **tokenizer** maps text to vocabulary entries. Each token ID selects a row in an embedding table, a vector of learned numbers. The model also needs information about order. “Thursday followed Tuesday” and “Tuesday followed Thursday” contain the same words. Swapping them changes the claim.

### Why attention has three parts

Think about a position near the end of the receipt. A query represents what that position is looking for. A key describes what another position can match. A value carries information that the other position can contribute. In causal attention each position can use itself and earlier positions.

Suppose the allowed query–key scores after scaling are 0 and 2. Softmax exponentiates each score and divides by the total. The two shares are about 12% and 88%. If the corresponding values are the single numbers 5 and 10, the result is about 9.4. Real heads combine vectors. The scaling divides the dot product by the square root of the key dimension, which helps prevent very large scores from overwhelming softmax.

Multiple heads mix information in parallel. A projection combines their results. Residual connections add updates to the running representation, and a feed-forward network transforms each position. Many such blocks contribute to the answer. A high attention score on Thursday doesn’t prove the parcel arrived that day.

### Why a confident answer can still be wrong

The model produces a score, or logit, for each possible next token. Temperature changes how strongly the sampler favors higher scores. If Thursday is already the favorite, lowering temperature can make the same mistake more consistent. I’d add the delivery scan or explicitly allow “unknown” before adjusting sampling.

[Read the original attention paper](https://arxiv.org/abs/1706.03762)

## 3. What has to fit in memory?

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

## 4. Where did the time go?

**Prefill** is the work of processing the prompt. The engine has all the input tokens and can work on many positions in parallel. **Decode** generates a continuation. The next input depends on the token just chosen. The first output token can come from the logits at the end of prefill.

Consider a warm worker, a 12,000-token prompt, a prefill rate of 1,500 tokens per second and 101 output tokens. Prefill takes eight seconds. At 25 tokens per second, the remaining 100 tokens take four. A two-second queue puts the first token near ten seconds and the final token near fourteen. A user waiting for a JSON object may need all fourteen.

Doubling decode speed saves two seconds. Removing 6,000 irrelevant input tokens saves four at the assumed rate. But if I removed the delivery scan, I just paid for a quicker wrong answer.

### Why adding arithmetic can save time

A chip moves data between different kinds of memory. With a small batch, decoding can spend much of its time reading weights for one token. With many prompt positions, matrix operations can reuse weights across positions. The expensive part changes with the workload.

A simple attention implementation writes a large table of scores to memory. FlashAttention works in tiles and keeps running normalization statistics. When a new block contains a larger maximum score, it rescales earlier sums before combining them. That lets it compute exact attention in real arithmetic while avoiding a full intermediate table in slower memory. Floating-point results can still vary.

[FlashAttention paper](https://arxiv.org/abs/2205.14135) · [Transformer inference math](https://jax-ml.github.io/scaling-book/inference/)

## 5. What changes when other people show up?

Imagine a long summary and several one-line receipt questions reaching one worker. A fixed batch can leave short requests waiting for the longest answer. Continuous batching lets new work enter when a sequence finishes. Chunking a long prefill can give existing requests a turn to decode sooner. Each change can affect both throughput and the pauses people notice.

### Three kinds of reuse

A search index can find the delivery scan. A prefix cache can save work on an identical opening sequence. A response cache can return a previous answer. If the scan has just arrived, the previous answer may be stale. Access rights and data versions matter even when the questions sound identical.

Suppose worker A has a reusable prefix, a three-second queue and one second of prompt work left. Worker B is idle but needs six seconds to process everything. A wins by two seconds. If its queue grows to seven seconds, B wins. The crossover is five seconds, assuming equal decode speed and no transfer cost.

PagedAttention divides cache storage into blocks so growing sequences can use noncontiguous memory. It helps with allocation and sharing. A block allocator still has to find room for the next block. When the service is full, decide whether to queue, defer or reject work before the machine starts struggling.

[How PagedAttention works](https://arxiv.org/abs/2309.06180)

## 6. What would convince me it works?

Suppose the input is a video of someone opening the parcel. A transcript might say “it finally came” while the date is only visible on a phone. Sampling every ten seconds can miss the one useful frame. OCR can misread a digit. I’d keep the original timestamp and surrounding frames so someone can check it. The same principle applies to a model extracting facts from saved videos.

I’d separate three tests. Did retrieval include the scan? Given the scan, did the model distinguish promised from delivered? Given a correct extraction, did the application compare the dates under the right rule? Each failure calls for a different repair.

### A test I’d run before changing models

Keep the promised date constant. Try an earlier delivery, a later delivery, a missing scan and two conflicting scans. Shuffle the records. Require the answer to point to the evidence it used. Keep related variations together when splitting evaluation data.

Report wrong answers, unnecessary holds and unsupported claims separately. Track time to first token, time to a usable result and slow requests. Include cold starts and deferred runs. A benchmark that drops every job that failed to start can make a machine look excellent on the very days it was least useful.

[Read the 48 GB Mac experiments](MAC.md) · [Sources and further reading](CREDITS.md)
