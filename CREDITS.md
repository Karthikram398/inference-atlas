# What I read and watched

Philip Kiely’s [Inference Engineering](https://www.baseten.co/inference-engineering/book/) (Baseten Books) was a big influence on these notes. It got me thinking about what happens between choosing a model and getting a useful answer back on my own machine.

## Where I’d start

- **What changes with an LLM?** Linda Vivah’s [six-minute conversation with Robert Nishihara](https://www.youtube.com/watch?v=RVaD2sxTbrA) compares generating text with making a single prediction.
- **What matters on a laptop?** Hugging Face’s [Local AI 201](https://www.youtube.com/watch?v=90k2HRT8Ito) covers inference engines and hardware.
- **Why does a longer conversation cost more?** Computerphile’s [Why AI Tokens Are So Expensive](https://www.youtube.com/watch?v=-0HRzXk8vlk) explores what the model has to keep track of as context grows.

## How the examples work

- Vaswani and colleagues, [Attention Is All You Need](https://arxiv.org/abs/1706.03762). The scaled dot product and multiple attention heads.
- Hugging Face, [How caching works](https://huggingface.co/docs/transformers/en/cache_explanation). Reusing keys and values while generating a sequence.
- Dao and colleagues, [FlashAttention](https://arxiv.org/abs/2205.14135). How avoiding trips to slower memory can make attention faster.
- Kwon and colleagues, [PagedAttention](https://arxiv.org/abs/2309.06180). Allocating memory for concurrent requests.
- The milestone illustration was drawn with my adaptation of [Excaliflow](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/advanced_llm_apps/excaliflow).

## A closer look

- Jacob Austin and coauthors, [All About Transformer Inference](https://jax-ml.github.io/scaling-book/inference/). The math behind processing a prompt and generating tokens one at a time.
- Eric Zhang, [Inference Routing](https://ss.ekzhang.com/p/inference-routing). When reusing a cached prompt can outweigh a shorter queue.
- Cerebras, [Behind the scenes of the CS-4](https://www.youtube.com/watch?v=ViBWRctuDV4). An engineering team’s account of the physical challenges of cooling a wafer-scale processor.

The local experiments and their limitations are mine. The links above credit the people whose work helped me understand the questions.
