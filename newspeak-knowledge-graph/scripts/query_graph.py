#!/usr/bin/env python3
"""
CLI query helper for the Newspeak Lexical Knowledge Graph.
Examples:
  python3 scripts/query_graph.py --type Rule
  python3 scripts/query_graph.py --layer "Later Enhancements & Scholarship"
  python3 scripts/query_graph.py --node R_EUPHONY
  python3 scripts/query_graph.py --search doubleplus
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH_PATH = ROOT / "graph" / "newspeak_graph.json"
SOURCES_PATH = ROOT / "citations" / "sources.json"


def main() -> None:
    parser = argparse.ArgumentParser(description="Query the Newspeak Lexical Knowledge Graph")
    parser.add_argument("--type", help="Filter nodes by type (e.g., Rule, Affix, Lexeme, Enhancement)")
    parser.add_argument("--layer", help="Filter nodes by provenance layer")
    parser.add_argument("--node", help="Inspect a specific node ID and its incoming/outgoing edges")
    parser.add_argument("--search", help="Case-insensitive substring search in labels/descriptions/examples")
    args = parser.parse_args()

    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    sources = {s["id"]: s for s in json.loads(SOURCES_PATH.read_text(encoding="utf-8"))["sources"]}
    nodes_by_id = {n["id"]: n for n in graph["nodes"]}

    if args.node:
        n = nodes_by_id.get(args.node)
        if not n:
            print(f"Node not found: {args.node}")
            return
        print(f"=== {n['id']}: {n['label']} [{n['type']}] ===")
        print(f"Layer: {n['layer']}")
        if n.get("formal_pattern"):
            print(f"Pattern: {n['formal_pattern']}")
        print(f"Description: {n['description']}")
        if n.get("examples"):
            print(f"Examples: {', '.join(n['examples'])}")
        print("Citations:")
        for cid in n["citation_ids"]:
            s = sources[cid]
            print(f"  - [{cid}] {', '.join(s['authors'])} ({s['year']}). {s['title']}")
        print("Outgoing Edges:")
        for e in graph["edges"]:
            if e["source"] == args.node:
                tgt = nodes_by_id[e["target"]]["label"]
                print(f"  --{e['relation']}--> {e['target']} ({tgt})")
        print("Incoming Edges:")
        for e in graph["edges"]:
            if e["target"] == args.node:
                src = nodes_by_id[e["source"]]["label"]
                print(f"  <--{e['relation']}-- {e['source']} ({src})")
        return

    results = graph["nodes"]
    if args.type:
        results = [n for n in results if n["type"].lower() == args.type.lower()]
    if args.layer:
        results = [n for n in results if args.layer.lower() in n["layer"].lower()]
    if args.search:
        q = args.search.lower()
        results = [
            n
            for n in results
            if q in n["label"].lower()
            or q in n["description"].lower()
            or any(q in ex.lower() for ex in n.get("examples", []))
        ]

    print(f"Matched {len(results)} node(s):")
    for n in results:
        print(f"  [{n['type']}] {n['id']}: {n['label']}  (citations: {', '.join(n['citation_ids'])})")


if __name__ == "__main__":
    main()
