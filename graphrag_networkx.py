import argparse
import html
import json
import math
import os
import re
import textwrap
import time
import urllib.parse
import urllib.request
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
from openai import OpenAI


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"

ARTICLE_TITLES = [
    "OpenAI",
    "Anthropic",
    "DeepMind",
    "Google",
    "Microsoft",
    "Meta Platforms",
    "Nvidia",
    "IBM",
    "Amazon (company)",
    "Apple Inc.",
]

BENCHMARK_QUESTIONS = [
    "Which organizations are directly connected to OpenAI through founders, investors, partners, or created products?",
    "What relationships connect Microsoft to OpenAI?",
    "Which people founded OpenAI, and which of them is also linked as CEO of OpenAI?",
    "Which company created ChatGPT, and which model families or products does that same company develop?",
    "Which companies invested in or entered talks with OpenAI, and what are the relation types?",
    "Which companies are connected to Anthropic through investment or cloud partnership?",
    "What relationships connect Amazon, Amazon Web Services, and Anthropic?",
    "Which people founded Anthropic, and which roles are Dario Amodei and Daniela Amodei linked to?",
    "What relationships connect Google to Anthropic and DeepMind Technologies Limited?",
    "Which company acquired DeepMind Technologies Limited, and which larger organization is DeepMind a subsidiary of?",
    "Which products or systems were created by DeepMind Technologies Limited?",
    "Which companies did Microsoft acquire according to the graph?",
    "Who founded Microsoft, and who are the Microsoft CEOs represented in the graph?",
    "Which products does Microsoft develop according to the graph?",
    "Who founded Nvidia, who is its CEO, and what GPU-related technology does Nvidia develop or create?",
    "Which companies or assets are connected to Amazon through creation, acquisition, or subsidiary relations?",
    "Who founded Apple Inc., where is it headquartered, and what product does it develop?",
    "Which organization created OpenAI LP, and which company invested in OpenAI LP?",
    "Which entities are connected to Meta Platforms through ownership or product/platform relations?",
    "Across the graph, which companies are connected through acquisition relationships and what are the acquired entities?",
]


@dataclass
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0

    @property
    def total_tokens(self):
        return self.prompt_tokens + self.completion_tokens

    def add(self, response):
        usage = getattr(response, "usage", None)
        if not usage:
            return
        self.prompt_tokens += getattr(usage, "prompt_tokens", 0) or 0
        self.completion_tokens += getattr(usage, "completion_tokens", 0) or 0


def load_env(path=ROOT / ".env"):
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def clean_text(value):
    value = html.unescape(value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def wiki_extract(title):
    params = {
        "action": "query",
        "format": "json",
        "prop": "extracts|info",
        "explaintext": 1,
        "exsectionformat": "plain",
        "redirects": 1,
        "inprop": "url",
        "titles": title,
    }
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "GraphRAG-NetworkX-Lab/1.0 (student lab; Wikipedia API crawl)"
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    page = next(iter(payload["query"]["pages"].values()))
    if "missing" in page:
        raise RuntimeError(f"Wikipedia article not found: {title}")
    text = clean_text(page.get("extract", ""))
    return {
        "title": page.get("title", title),
        "url": page.get("fullurl", ""),
        "text": text,
    }


def crawl_articles(limit=10, refresh=False):
    DATA_DIR.mkdir(exist_ok=True)
    out_path = DATA_DIR / "wikipedia_articles.json"
    if out_path.exists() and not refresh:
        articles = json.loads(out_path.read_text(encoding="utf-8"))
        if len(articles) >= limit:
            return articles[:limit]

    articles = []
    for title in ARTICLE_TITLES[:limit]:
        print(f"Crawling Wikipedia: {title}", flush=True)
        articles.append(wiki_extract(title))
        time.sleep(0.25)

    out_path.write_text(json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8")
    return articles


def llm_json(client, model, messages, usage, retries=1):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
        max_completion_tokens=2200,
    )
    usage.add(response)
    content = response.choices[0].message.content or ""
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        if retries <= 0:
            DATA_DIR.mkdir(exist_ok=True)
            (DATA_DIR / "last_bad_json_response.txt").write_text(content, encoding="utf-8")
            raise
        shorter_messages = messages[:-1] + [
            {
                "role": "user",
                "content": (
                    "Return valid JSON only with this exact shape: "
                    "{\"triples\":[{\"subject\":\"...\",\"predicate\":\"...\",\"object\":\"...\","
                    "\"subject_type\":\"...\",\"object_type\":\"...\",\"evidence\":\"...\"}]}. "
                    "Extract 5 important triples from the article text below.\n\n"
                    + messages[-1]["content"][:3500]
                ),
            }
        ]
        return llm_json(client, model, shorter_messages, usage, retries=retries - 1)


def llm_text(client, model, messages, usage):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_completion_tokens=900,
    )
    usage.add(response)
    return response.choices[0].message.content.strip()


def extract_triples(client, model, articles, refresh=False):
    DATA_DIR.mkdir(exist_ok=True)
    out_path = DATA_DIR / "triples.json"
    if out_path.exists() and not refresh:
        return json.loads(out_path.read_text(encoding="utf-8"))

    all_triples = []
    system = (
        "You extract concise knowledge graph triples from technology company articles. "
        "Return strict JSON with key triples. Each triple has subject, predicate, object, "
        "subject_type, object_type, evidence. Use canonical names. Prefer factual relations "
        "such as FOUNDED_BY, FOUNDED_IN, CREATED, ACQUIRED_BY, SUBSIDIARY_OF, INVESTED_IN, "
        "PARTNERED_WITH, DEVELOPS, CEO_OF, HEADQUARTERED_IN, WORKED_AT, RESEARCHED_BY."
    )
    for article in articles:
        excerpt = article["text"][:5000]
        payload = llm_json(
            client,
            model,
            [
                {"role": "system", "content": system},
                {
                    "role": "user",
                    "content": (
                        f"Article title: {article['title']}\n"
                        f"Source URL: {article['url']}\n\n"
                        f"Extract 6 to 10 high-value triples for GraphRAG from this text. "
                        f"Return JSON only: {{\"triples\": [...]}}\n\n{excerpt}"
                    ),
                },
            ],
            USAGE,
        )
        triples = payload.get("triples", [])
        for triple in triples:
            triple["source_title"] = article["title"]
            triple["source_url"] = article["url"]
        all_triples.extend(triples)
        out_path.write_text(json.dumps(all_triples, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Extracted {len(triples)} triples from {article['title']}", flush=True)

    out_path.write_text(json.dumps(all_triples, ensure_ascii=False, indent=2), encoding="utf-8")
    return all_triples


def canonical(value):
    value = clean_text(str(value))
    value = re.sub(r"\s*\([^)]*\)\s*$", "", value)
    return value


def split_objects(predicate, obj):
    if predicate in {"FOUNDED_BY", "CO_FOUNDED_BY", "FOUNDER", "CEO_OF"} and ";" in obj:
        return [canonical(part) for part in obj.split(";") if canonical(part)]
    return [obj]


def build_graph(triples):
    graph = nx.MultiDiGraph()
    seen = set()
    for triple in triples:
        subject = canonical(triple.get("subject", ""))
        obj = canonical(triple.get("object", ""))
        predicate = canonical(triple.get("predicate", "RELATED_TO")).upper().replace(" ", "_")
        if not subject or not obj:
            continue
        for one_obj in split_objects(predicate, obj):
            key = (subject.lower(), predicate, one_obj.lower())
            if key in seen:
                continue
            seen.add(key)
            graph.add_node(subject, label=subject, type=triple.get("subject_type", "Entity"))
            graph.add_node(one_obj, label=one_obj, type=triple.get("object_type", "Entity"))
            graph.add_edge(
                subject,
                one_obj,
                predicate=predicate,
                evidence=triple.get("evidence", ""),
                source_title=triple.get("source_title", ""),
                source_url=triple.get("source_url", ""),
            )
    return graph


def save_graph(graph):
    DATA_DIR.mkdir(exist_ok=True)
    nx.write_graphml(graph, DATA_DIR / "knowledge_graph.graphml")
    payload = nx.node_link_data(graph, edges="edges")
    (DATA_DIR / "knowledge_graph.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def important_subgraph(graph, answer_nodes=None, max_nodes=60):
    answer_nodes = set(answer_nodes or [])
    corpus_nodes = {
        "OpenAI",
        "Anthropic",
        "Google DeepMind",
        "Google",
        "Microsoft",
        "Meta Platforms",
        "Nvidia",
        "IBM",
        "Amazon",
        "Apple Inc.",
    }
    keep = {node for node in corpus_nodes | answer_nodes if node in graph}
    simple_graph = nx.Graph(graph)
    centrality = (
        nx.betweenness_centrality(simple_graph, k=min(25, simple_graph.number_of_nodes()), seed=19)
        if simple_graph.number_of_nodes()
        else {}
    )
    scored = []
    for node in graph.nodes:
        node_type = graph.nodes[node].get("type", "")
        score = graph.degree(node) * 2 + centrality.get(node, 0) * 100
        if "Company" in node_type or "Organization" in node_type:
            score += 3
        if "Person" in node_type:
            score += 2
        if len(tokenize(node)) > 8:
            score -= 5
        if re.search(r"(^us\$|%|market|program|acquisition)", node.lower()):
            score -= 4
        scored.append((score, node))
    scored.sort(reverse=True)
    for _, node in scored:
        keep.add(node)
        if len(keep) >= max_nodes:
            break

    subgraph = graph.subgraph(keep).copy()
    if subgraph.number_of_edges() < max_nodes and graph.number_of_edges():
        for u, v, _ in sorted(
            graph.edges(data=True),
            key=lambda edge: graph.degree(edge[0]) + graph.degree(edge[1]),
            reverse=True,
        ):
            if u in keep or v in keep:
                keep.add(u)
                keep.add(v)
            if len(keep) >= max_nodes:
                break
        subgraph = graph.subgraph(keep).copy()
    return subgraph


def draw_graph(graph, answer_nodes=None, max_nodes=60):
    OUTPUT_DIR.mkdir(exist_ok=True)
    answer_nodes = set(answer_nodes or [])
    graph = important_subgraph(graph, answer_nodes=answer_nodes, max_nodes=max_nodes)
    plt.figure(figsize=(18, 12))
    pos = nx.spring_layout(graph, seed=19, k=0.7, iterations=80)
    node_types = nx.get_node_attributes(graph, "type")
    colors = []
    for node in graph.nodes:
        if node in answer_nodes:
            colors.append("#e63946")
        elif "Company" in node_types.get(node, "") or "Organization" in node_types.get(node, ""):
            colors.append("#457b9d")
        elif "Person" in node_types.get(node, ""):
            colors.append("#f4a261")
        else:
            colors.append("#a8dadc")
    nx.draw_networkx_nodes(graph, pos, node_color=colors, node_size=900, alpha=0.92)
    nx.draw_networkx_edges(graph, pos, edge_color="#7a869a", arrows=True, alpha=0.35)
    nx.draw_networkx_labels(graph, pos, font_size=8)
    edge_labels = {
        (u, v): data.get("predicate", "")
        for u, v, data in graph.edges(data=True)
        if data.get("predicate")
    }
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels, font_size=6)
    plt.axis("off")
    plt.tight_layout()
    path = OUTPUT_DIR / "knowledge_graph_networkx_top60.png"
    plt.savefig(path, dpi=180)
    plt.close()
    return path


def tokenize(text):
    return re.findall(r"[a-zA-Z][a-zA-Z0-9_+-]+", text.lower())


def score_text(query, text):
    q = Counter(tokenize(query))
    d = Counter(tokenize(text))
    if not q or not d:
        return 0.0
    overlap = sum(min(q[t], d[t]) for t in q)
    return overlap / math.sqrt(sum(q.values()) * sum(d.values()))


def flat_context(query, articles, top_k=3):
    ranked = sorted(
        articles,
        key=lambda item: score_text(query, item["title"] + " " + item["text"]),
        reverse=True,
    )
    chunks = []
    for article in ranked[:top_k]:
        chunks.append(f"Source: {article['title']} ({article['url']})\n{article['text'][:2200]}")
    return "\n\n".join(chunks)


def pick_seed_nodes(question, graph, max_nodes=4):
    candidates = []
    q = question.lower()
    for node in graph.nodes:
        token_count = len(tokenize(node))
        if token_count > 8 and node.lower() not in q:
            continue
        score = 0
        node_l = node.lower()
        if node_l in q:
            score += 10
        score += score_text(question, node) * 4
        for token in tokenize(node):
            if token in q:
                score += 1
        node_type = graph.nodes[node].get("type", "")
        if score > 0 and ("Company" in node_type or "Organization" in node_type):
            score += 0.75
        if re.search(r"(^us\$|%|market|program|acquisition)", node_l) and node_l not in q:
            score -= 4
        if score > 0:
            candidates.append((score, node))
    candidates.sort(reverse=True)
    if candidates:
        return [node for _, node in candidates[:max_nodes]]
    preferred = [
        "OpenAI",
        "Anthropic",
        "Google DeepMind",
        "Google",
        "Microsoft",
        "Meta Platforms",
        "Nvidia",
        "IBM",
        "Amazon",
        "Apple Inc.",
    ]
    seeds = [node for node in preferred if node in graph]
    if len(seeds) >= max_nodes:
        return seeds[:max_nodes]
    degrees = sorted(graph.degree, key=lambda item: item[1], reverse=True)
    return (seeds + [node for node, _ in degrees if node not in seeds])[:max_nodes]


def graph_context(question, graph, hops=2):
    seeds = pick_seed_nodes(question, graph)
    visited = set(seeds)
    queue = deque((seed, 0) for seed in seeds)
    lines = []
    edge_nodes = set(seeds)
    while queue:
        node, depth = queue.popleft()
        if depth >= hops:
            continue
        neighbors = set(graph.successors(node)) | set(graph.predecessors(node))
        for neighbor in neighbors:
            edge_nodes.add(neighbor)
            for _, v, data in graph.out_edges(node, data=True):
                if v == neighbor:
                    lines.append(
                        f"{node} --{data.get('predicate')}--> {v}. "
                        f"Evidence: {data.get('evidence', '')} "
                        f"Source: {data.get('source_title', '')}"
                    )
            for u, _, data in graph.in_edges(node, data=True):
                if u == neighbor:
                    lines.append(
                        f"{u} --{data.get('predicate')}--> {node}. "
                        f"Evidence: {data.get('evidence', '')} "
                        f"Source: {data.get('source_title', '')}"
                    )
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, depth + 1))
    unique_lines = list(dict.fromkeys(lines))
    return seeds, edge_nodes, "\n".join(unique_lines[:80])


def answer_question(client, model, question, context, mode, usage):
    prompt = (
        f"Answer the question using only the supplied {mode} context. "
        f"If the context is incomplete, say what is missing. Keep the answer concise "
        f"and cite source titles or relation paths when possible.\n\n"
        f"Question: {question}\n\nContext:\n{context}"
    )
    return llm_text(
        client,
        model,
        [
            {"role": "system", "content": "You are a careful GraphRAG lab assistant."},
            {"role": "user", "content": prompt},
        ],
        usage,
    )


def run_benchmark(client, model, articles, graph, questions, limit=None):
    OUTPUT_DIR.mkdir(exist_ok=True)
    rows = []
    selected = questions[: limit or len(questions)]
    for question in selected:
        start = time.perf_counter()
        f_context = flat_context(question, articles)
        flat_answer = answer_question(client, model, question, f_context, "Flat RAG", USAGE)
        flat_ms = int((time.perf_counter() - start) * 1000)

        start = time.perf_counter()
        seeds, answer_nodes, g_context = graph_context(question, graph)
        graph_answer = answer_question(client, model, question, g_context, "GraphRAG", USAGE)
        graph_ms = int((time.perf_counter() - start) * 1000)

        rows.append(
            {
                "question": question,
                "seed_nodes": seeds,
                "flat_answer": flat_answer,
                "graphrag_answer": graph_answer,
                "flat_latency_ms": flat_ms,
                "graphrag_latency_ms": graph_ms,
            }
        )
        print(f"Benchmarked: {question}")
    path = OUTPUT_DIR / "benchmark_results.json"
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return rows


def write_report(articles, graph, triples, benchmark_rows, usage, elapsed):
    OUTPUT_DIR.mkdir(exist_ok=True)
    lines = [
        "# Lab 19 GraphRAG NetworkX Report",
        "",
        "## Corpus",
        "",
        f"- Crawled Wikipedia articles: {len(articles)}",
        f"- Extracted triples: {len(triples)}",
        f"- NetworkX nodes: {graph.number_of_nodes()}",
        f"- NetworkX edges: {graph.number_of_edges()}",
        "",
        "## Crawled Articles",
        "",
    ]
    for article in articles:
        lines.append(f"- [{article['title']}]({article['url']})")

    lines.extend(
        [
            "",
            "## Benchmark",
            "",
            "| # | Question | Seed nodes | Flat latency | Graph latency |",
            "|---|---|---|---:|---:|",
        ]
    )
    for idx, row in enumerate(benchmark_rows, 1):
        seeds = ", ".join(row["seed_nodes"])
        q = row["question"].replace("|", "\\|")
        lines.append(
            f"| {idx} | {q} | {seeds} | {row['flat_latency_ms']} ms | {row['graphrag_latency_ms']} ms |"
        )

    lines.extend(["", "## Sample Answers", ""])
    for idx, row in enumerate(benchmark_rows[:5], 1):
        lines.extend(
            [
                f"### Q{idx}. {row['question']}",
                "",
                "**Flat RAG**",
                "",
                row["flat_answer"],
                "",
                "**GraphRAG**",
                "",
                row["graphrag_answer"],
                "",
            ]
        )

    lines.extend(
        [
            "## Cost And Runtime",
            "",
            f"- Prompt tokens: {usage.prompt_tokens}",
            f"- Completion tokens: {usage.completion_tokens}",
            f"- Total tokens: {usage.total_tokens}",
            f"- End-to-end runtime: {elapsed:.1f} seconds",
            "",
            "## Output Files",
            "",
            "- `data/wikipedia_articles.json`: crawled Wikipedia corpus",
            "- `data/triples.json`: LLM-extracted triples",
            "- `data/knowledge_graph.json`: NetworkX graph JSON",
            "- `data/knowledge_graph.graphml`: graph for external tools",
            "- `outputs/knowledge_graph_networkx_top60.png`: top-node NetworkX visualization",
            "- `outputs/benchmark_results.json`: Flat RAG vs GraphRAG answers and latencies",
        ]
    )
    (OUTPUT_DIR / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Lab 19 GraphRAG with real Wikipedia crawl and NetworkX.")
    parser.add_argument("--articles", type=int, default=10, help="Number of Wikipedia articles to crawl.")
    parser.add_argument("--benchmark", type=int, default=20, help="Number of benchmark questions to run.")
    parser.add_argument("--refresh", action="store_true", help="Recrawl and re-extract triples.")
    parser.add_argument("--skip-benchmark", action="store_true", help="Build graph only.")
    args = parser.parse_args()

    load_env()
    api_key = os.environ.get("OPENAI_API_KEY")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to .env first.")

    start = time.perf_counter()
    client = OpenAI(api_key=api_key)

    articles = crawl_articles(limit=args.articles, refresh=args.refresh)
    triples = extract_triples(client, model, articles, refresh=args.refresh)
    graph = build_graph(triples)
    save_graph(graph)
    seeds, answer_nodes, _ = graph_context("What is OpenAI?", graph)
    image_path = draw_graph(graph, answer_nodes)
    benchmark_rows = []
    if not args.skip_benchmark:
        benchmark_rows = run_benchmark(
            client, model, articles, graph, BENCHMARK_QUESTIONS, limit=args.benchmark
        )
    elapsed = time.perf_counter() - start
    write_report(articles, graph, triples, benchmark_rows, USAGE, elapsed)

    print(
        textwrap.dedent(
            f"""
            Done.
            Articles: {len(articles)}
            Triples: {len(triples)}
            Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges
            Visualization: {image_path}
            Report: {OUTPUT_DIR / 'report.md'}
            Tokens: {USAGE.total_tokens}
            """
        ).strip()
    )


USAGE = Usage()


if __name__ == "__main__":
    main()
