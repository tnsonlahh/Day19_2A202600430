# Lab 19: GraphRAG on Tech Company Corpus with NetworkX

This repo implements the NetworkX version of the lab:

- Crawl 10 real Wikipedia articles about technology and AI companies.
- Use the OpenAI API key from `.env` to extract entity-relation triples.
- Build a NetworkX knowledge graph.
- Run 2-hop GraphRAG retrieval with BFS.
- Compare Flat RAG vs GraphRAG on 20 benchmark questions.
- Export graph visualization and a short report.

## Setup

Create `.env`:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

Build the graph and run all 20 benchmark questions:

```bash
python graphrag_networkx.py --articles 10 --benchmark 20 --refresh
```

For a cheaper smoke test:

```bash
python graphrag_networkx.py --articles 10 --benchmark 2 --refresh
```

Build graph only:

```bash
python graphrag_networkx.py --articles 10 --skip-benchmark --refresh
```

## Outputs

- `data/wikipedia_articles.json`: real crawled Wikipedia articles.
- `data/triples.json`: OpenAI-extracted triples.
- `data/knowledge_graph.json`: NetworkX node-link graph.
- `data/knowledge_graph.graphml`: GraphML export.
- `outputs/knowledge_graph_networkx.png`: NetworkX visualization.
- `outputs/benchmark_results.json`: Flat RAG vs GraphRAG answers and latency.
- `outputs/report.md`: submission-ready lab report summary.

