# Related work boundary

Read [Keren, Einziger and Scalosub, NSDI2026](https://www.usenix.org/conference/nsdi26/presentation/keren) in full:1102 extracted lines including appendices; inspected all4figures,4tables and2algorithms. Local acquisition hashes and reading ranges are retained in the workspace reading receipt. Artifact code was not read or reproduced.

The paper models finite caching with fetch and pending buffers, so outstanding requests share retrieval completion. Its LBU eviction policy estimates burstiness from accumulated latency; an adaptive pipeline combines recency, frequency and burstiness policies using ghost simulations. This establishes additional prior art for burst-aware, latency-aware delayed-hit caching.

This is an object-cache eviction architecture, whereas our proposed integration concerns prefix-dependent LLM scheduling. It does not establish that RFB transfers unchanged to a radix prefix cache, nor that our policy outperforms it. Do not present burst awareness, finite capacity, waiting for an in-flight item, or adaptive allocation alone as new mechanisms. Any transfer would require a separately specified mapping, feasible implementation and fair evaluation. Current upgrade remains an unrun integration/boundary study.
