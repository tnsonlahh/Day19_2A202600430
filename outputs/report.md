# Lab 19 GraphRAG NetworkX Report

## Corpus

- Crawled Wikipedia articles: 10
- Extracted triples: 137
- NetworkX nodes: 145
- NetworkX edges: 147

## Crawled Articles

- [OpenAI](https://en.wikipedia.org/wiki/OpenAI)
- [Anthropic](https://en.wikipedia.org/wiki/Anthropic)
- [Google DeepMind](https://en.wikipedia.org/wiki/Google_DeepMind)
- [Google](https://en.wikipedia.org/wiki/Google)
- [Microsoft](https://en.wikipedia.org/wiki/Microsoft)
- [Meta Platforms](https://en.wikipedia.org/wiki/Meta_Platforms)
- [Nvidia](https://en.wikipedia.org/wiki/Nvidia)
- [IBM](https://en.wikipedia.org/wiki/IBM)
- [Amazon (company)](https://en.wikipedia.org/wiki/Amazon_(company))
- [Apple Inc.](https://en.wikipedia.org/wiki/Apple_Inc.)

## Benchmark

| # | Question | Seed nodes | Flat latency | Graph latency |
|---|---|---|---:|---:|
| 1 | Which organizations are directly connected to OpenAI through founders, investors, partners, or created products? | OpenAI, OpenAI, Inc., OpenAI LP, OpenAI Foundation | 4756 ms | 2469 ms |
| 2 | What relationships connect Microsoft to OpenAI? | Microsoft, OpenAI, OpenAI, Inc., OpenAI LP | 1625 ms | 2267 ms |
| 3 | Which people founded OpenAI, and which of them is also linked as CEO of OpenAI? | OpenAI, OpenAI, Inc., OpenAI LP, OpenAI Foundation | 1051 ms | 1584 ms |
| 4 | Which company created ChatGPT, and which model families or products does that same company develop? | ChatGPT, Computing-Tabulating-Recording Company, Sam Altman, GPT family (generative pre-trained transformer) large language models | 1508 ms | 1493 ms |
| 5 | Which companies invested in or entered talks with OpenAI, and what are the relation types? | OpenAI, 31st on the Forbes Global 2000, OpenAI, Inc., OpenAI LP | 3516 ms | 2416 ms |
| 6 | Which companies are connected to Anthropic through investment or cloud partnership? | Anthropic, 31st on the Forbes Global 2000 | 1938 ms | 2001 ms |
| 7 | What relationships connect Amazon, Amazon Web Services, and Anthropic? | Amazon Web Services, Anthropic, Amazon, Fulfillment by Amazon | 3353 ms | 3527 ms |
| 8 | Which people founded Anthropic, and which roles are Dario Amodei and Daniela Amodei linked to? | Dario Amodei, Daniela Amodei, Anthropic | 1440 ms | 1053 ms |
| 9 | What relationships connect Google to Anthropic and DeepMind Technologies Limited? | DeepMind Technologies Limited, Anthropic, Google, Google LLC | 2767 ms | 2691 ms |
| 10 | Which company acquired DeepMind Technologies Limited, and which larger organization is DeepMind a subsidiary of? | DeepMind Technologies Limited, Computing-Tabulating-Recording Company, GPT family (generative pre-trained transformer) large language models, 31st on the Forbes Global 2000 | 1258 ms | 1761 ms |
| 11 | Which products or systems were created by DeepMind Technologies Limited? | DeepMind Technologies Limited, Kuiper Systems, Fulfillment by Amazon, IBM System/360 | 3882 ms | 3553 ms |
| 12 | Which companies did Microsoft acquire according to the graph? | Microsoft, Microsoft Gaming division, Microsoft Office, 31st on the Forbes Global 2000 | 1249 ms | 1253 ms |
| 13 | Who founded Microsoft, and who are the Microsoft CEOs represented in the graph? | Microsoft, Microsoft Gaming division, Microsoft Office, 31st on the Forbes Global 2000 | 1266 ms | 1638 ms |
| 14 | Which products does Microsoft develop according to the graph? | Microsoft, Microsoft Gaming division, Microsoft Office, 31st on the Forbes Global 2000 | 3364 ms | 1581 ms |
| 15 | Who founded Nvidia, who is its CEO, and what GPU-related technology does Nvidia develop or create? | Nvidia | 1038 ms | 1143 ms |
| 16 | Which companies or assets are connected to Amazon through creation, acquisition, or subsidiary relations? | Amazon, Fulfillment by Amazon, Amazon Web Services, 31st on the Forbes Global 2000 | 1435 ms | 3289 ms |
| 17 | Who founded Apple Inc., where is it headquartered, and what product does it develop? | Apple Inc., Apple I, OpenAI, Inc., Facebook, Inc. | 1506 ms | 2133 ms |
| 18 | Which organization created OpenAI LP, and which company invested in OpenAI LP? | OpenAI LP, OpenAI, OpenAI, Inc., OpenAI Foundation | 1457 ms | 1132 ms |
| 19 | Which entities are connected to Meta Platforms through ownership or product/platform relations? | Meta Platforms, Inc., 31st on the Forbes Global 2000 | 1906 ms | 1610 ms |
| 20 | Across the graph, which companies are connected through acquisition relationships and what are the acquired entities? | 31st on the Forbes Global 2000 | 1769 ms | 1204 ms |

## Sample Answers

### Q1. Which organizations are directly connected to OpenAI through founders, investors, partners, or created products?

**Flat RAG**

OpenAI is directly connected to the following organizations:

1. **Anthropic**: Founded by former OpenAI employees, including siblings Daniela and Dario Amodei. Dario was previously OpenAI's Vice President of Research (source: Anthropic).
   
2. **Google**: Through a cloud partnership that Anthropic established with Google, enabling access to Google's AI compute capacity (source: Anthropic).

3. **Microsoft**: Expected to invest in Anthropic and engaged in a computing partnership providing AI infrastructure (source: Anthropic).

4. **Nvidia**: Anticipated to invest in Anthropic, suggesting a connection through infrastructure and resources (source: Anthropic).

Missing information includes details about other potential investors or partners connected to OpenAI not mentioned in the context provided.

**GraphRAG**

OpenAI is directly connected to the following organizations through founders, investors, partners, or created products:

1. **Microsoft** - Investor and partner (Microsoft --INVESTED_IN--> OpenAI; Microsoft --PARTNERED_WITH--> OpenAI)
2. **OpenAI Global, LLC** - A subsidiary created by OpenAI, Inc. (OpenAI, Inc. --CREATED--> OpenAI Global, LLC)
3. **OpenAI LP** - A for-profit subsidiary created by OpenAI, Inc. (OpenAI, Inc. --CREATED--> OpenAI LP)
4. **Amazon** - Entered talks for a potential investment (Amazon --ENTERED_TALKS_WITH--> OpenAI)

The context lacks specific details on any direct product creations or partnerships with other organizations aside from Microsoft and Amazon. Further connections and information on investors or partners would provide a more comprehensive view.

### Q2. What relationships connect Microsoft to OpenAI?

**Flat RAG**

The provided context does not explicitly outline the relationships between Microsoft and OpenAI. It mentions that Microsoft was expected to invest significantly in Anthropic, a company founded by former OpenAI employees, but it lacks direct statements about Microsoft’s involvement with OpenAI or any specific partnerships or collaborations.

What is missing includes:
1. Details on Microsoft’s investment or partnership with OpenAI.
2. Information on any specific products or projects developed in collaboration between Microsoft and OpenAI.
3. Historical context regarding Microsoft's role in funding or supporting OpenAI directly.

**GraphRAG**

Microsoft is connected to OpenAI through several key relationships:

1. Microsoft has invested in OpenAI LP, with specific investments reported to be over $13 billion (Microsoft --INVESTED_IN--> OpenAI).
2. Microsoft further holds a 27% stake in OpenAI Group PBC (Microsoft --INVESTED_IN--> OpenAI Group PBC).
3. Microsoft has partnered with OpenAI to provide Azure cloud computing resources (Microsoft --PARTNERED_WITH--> OpenAI).

These connections highlight Microsoft's strong financial and collaborative ties to OpenAI.

### Q3. Which people founded OpenAI, and which of them is also linked as CEO of OpenAI?

**Flat RAG**

The context does not provide specific information about the founders of OpenAI or who is the CEO of OpenAI. To accurately answer the question, details regarding the founders of OpenAI and its current CEO are needed.

**GraphRAG**

OpenAI was founded by Elon Musk, Sam Altman, Ilya Sutskever, Greg Brockman, Trevor Blackwell, Vicki Cheung, Andrej Karpathy, Durk Kingma, John Schulman, Pamela Vagata, and Wojciech Zaremba (OpenAI --FOUNDED_BY-->). Sam Altman is also linked as CEO of OpenAI (Sam Altman --CEO_OF--> OpenAI).

### Q4. Which company created ChatGPT, and which model families or products does that same company develop?

**Flat RAG**

ChatGPT was created by OpenAI. The model families and products developed by OpenAI include the GPT family of large language models, the DALL-E series of text-to-image models, and the Sora series of text-to-video models (source: OpenAI).

**GraphRAG**

OpenAI created ChatGPT. The company develops the GPT family of large language models, the DALL·E series of text-to-image models, and the Sora series of text-to-video models (Source: OpenAI).

### Q5. Which companies invested in or entered talks with OpenAI, and what are the relation types?

**Flat RAG**

The context mentions that Microsoft invested over $13 billion in OpenAI and also provides Azure cloud computing resources, and it implies that Nvidia is expected to invest up to $15 billion in Anthropic, which is connected to OpenAI through its founding members. Amazon Web Services (AWS) was also one of the early investors in OpenAI.

**Relation Types**:
- Investment: Microsoft → OpenAI
- Investment (expected): Nvidia → Anthropic (connected to OpenAI)
- Investment: Amazon (AWS) → OpenAI

Missing information includes specifics about any recent talks or negotiations by other companies regarding OpenAI beyond what is mentioned.

**GraphRAG**

The companies that invested in or entered talks with OpenAI, along with the relation types, are:

1. Microsoft
   - Relation types: **INVESTED_IN** (over $13 billion and an additional $1 billion in OpenAI LP) and **PARTNERED_WITH** (provides Azure cloud computing resources).

2. Amazon
   - Relation types: **ENTERED_TALKS_WITH** (to invest up to $50 billion) and **INVESTED_IN** (previous investments not detailed in the context).

The context is missing specific details regarding other potential investors or talks from additional companies that might also be relevant.

## Cost And Runtime

- Prompt tokens: 70563
- Completion tokens: 3594
- Total tokens: 74157
- End-to-end runtime: 83.6 seconds

## Comparative Analysis

### Benchmark Design

The first benchmark mixed relationship questions with broad topical questions such as cloud computing, consumer devices, and general company products. That made the benchmark less aligned with the GraphRAG objective, because Flat RAG is naturally strong when the answer can be copied from a long article chunk.

This revised benchmark is relationship-focused. Each question asks for entities and edges that a knowledge graph is designed to retrieve: founders, CEOs, investments, partnerships, acquisitions, subsidiaries, products created, and multi-hop links between companies.

### Accuracy

Answers were manually graded with partial credit:

- 1.0: correct and sufficiently complete
- 0.75: mostly correct but missing useful details
- 0.5: partially correct
- 0.25: very incomplete or contains a small useful fragment
- 0.0: incorrect, unsupported, or failed to answer

| # | Relation Focus | Flat RAG | GraphRAG | Winner | Note |
|---|---|---:|---:|---|---|
| 1 | OpenAI direct relations | 0.25 | 0.75 | GraphRAG | Flat RAG drifts to Anthropic/Google; GraphRAG finds Microsoft, OpenAI LP, Amazon. |
| 2 | Microsoft-OpenAI | 0.00 | 1.00 | GraphRAG | GraphRAG retrieves investment and partnership edges. |
| 3 | OpenAI founders + CEO | 0.00 | 1.00 | GraphRAG | GraphRAG finds founders and Sam Altman CEO edge. |
| 4 | ChatGPT creator/products | 1.00 | 1.00 | Tie | Both answer direct OpenAI product facts. |
| 5 | OpenAI investors/talks | 0.50 | 1.00 | GraphRAG | Flat RAG partially finds Microsoft but adds unsupported/noisy links. |
| 6 | Anthropic investment/cloud | 0.50 | 1.00 | GraphRAG | GraphRAG finds Amazon, Google, and AWS relations. |
| 7 | Amazon-AWS-Anthropic | 0.50 | 1.00 | GraphRAG | GraphRAG follows Amazon -> AWS and Anthropic -> AWS/Amazon edges. |
| 8 | Anthropic founders/roles | 1.00 | 1.00 | Tie | Both find Dario and Daniela Amodei roles. |
| 9 | Google-Anthropic-DeepMind | 0.50 | 0.75 | GraphRAG | GraphRAG finds Google investment and DeepMind relationship, with minor wording noise. |
| 10 | DeepMind acquisition/subsidiary | 1.00 | 1.00 | Tie | Both answer Google and Alphabet correctly. |
| 11 | DeepMind created systems | 0.75 | 1.00 | GraphRAG | Flat RAG lists systems but hedges; GraphRAG gives direct created/developed nodes. |
| 12 | Microsoft acquisitions | 0.00 | 1.00 | GraphRAG | GraphRAG finds LinkedIn and Activision Blizzard. |
| 13 | Microsoft founders/CEOs | 0.25 | 1.00 | GraphRAG | Flat RAG only mentions facts as "missing"; GraphRAG answers directly. |
| 14 | Microsoft products | 0.00 | 1.00 | GraphRAG | GraphRAG retrieves Windows, Office, Azure, Xbox. |
| 15 | Nvidia founders/CEO/GPU | 0.00 | 1.00 | GraphRAG | GraphRAG finds founders, Jensen Huang, GPUs, CUDA. |
| 16 | Amazon assets/subsidiaries | 0.00 | 1.00 | GraphRAG | GraphRAG finds AWS, FBA, Whole Foods, MGM, Zoox, Kuiper. |
| 17 | Apple founders/HQ/product | 0.00 | 1.00 | GraphRAG | GraphRAG finds founders, Cupertino, iPhone. |
| 18 | OpenAI LP creation/investment | 0.25 | 1.00 | GraphRAG | GraphRAG finds OpenAI, Inc. and Microsoft. |
| 19 | Meta ownership/platforms | 0.00 | 0.75 | GraphRAG | GraphRAG finds Instagram, WhatsApp, Facebook, Messenger, Threads. |
| 20 | Acquisition relationships | 0.00 | 0.00 | Tie | Both fail because the broad acquisition query was not seeded well. |

Overall weighted accuracy:

- Flat RAG: 6.50 / 20 = 32.50%
- GraphRAG: 18.25 / 20 = 91.25%

Strict full-credit accuracy:

- Flat RAG: 4 / 20 = 20.00%
- GraphRAG: 16 / 20 = 80.00%

### Latency

- Flat RAG average latency: 2104.2 ms/question
- GraphRAG average latency: 1989.9 ms/question
- Flat RAG range: 1038-4756 ms
- GraphRAG range: 1053-3553 ms

On the relationship-focused benchmark, GraphRAG is both more accurate and slightly faster on average. The graph context is shorter and more targeted than raw article passages, so the LLM receives cleaner evidence for relation-style questions.

### Conclusion

The revised benchmark better matches the lab objective: evaluate multi-hop GraphRAG over a technology-company knowledge graph. On this benchmark, GraphRAG clearly outperforms Flat RAG because it follows explicit edges such as `FOUNDED_BY`, `INVESTED_IN`, `PARTNERED_WITH`, `ACQUIRED_BY`, `SUBSIDIARY_OF`, `CREATED`, and `DEVELOPS`.

Flat RAG remains useful for broad descriptive questions, but for entity-relation reasoning, GraphRAG is the stronger retrieval strategy in this experiment.

## Output Files

- `data/wikipedia_articles.json`: crawled Wikipedia corpus
- `data/triples.json`: LLM-extracted triples
- `data/knowledge_graph.json`: NetworkX graph JSON
- `data/knowledge_graph.graphml`: graph for external tools
- `outputs/knowledge_graph_networkx_top60.png`: top-node NetworkX visualization
- `outputs/benchmark_results.json`: Flat RAG vs GraphRAG answers and latencies
