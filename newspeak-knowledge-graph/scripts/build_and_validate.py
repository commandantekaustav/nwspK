#!/usr/bin/env python3
"""
Validate the Newspeak Lexical Knowledge Graph and export:
  - graph/newspeak_nodes.csv
  - graph/newspeak_edges.csv
  - graph/newspeak_graph.ttl (RDF/Turtle)
  - citations/rule_evidence_map.md (traceability matrix)
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH_PATH = ROOT / "graph" / "newspeak_graph.json"
SOURCES_PATH = ROOT / "citations" / "sources.json"
NODES_CSV = ROOT / "graph" / "newspeak_nodes.csv"
EDGES_CSV = ROOT / "graph" / "newspeak_edges.csv"
TTL_PATH = ROOT / "graph" / "newspeak_graph.ttl"
TRACE_MD = ROOT / "citations" / "rule_evidence_map.md"


def ttl_escape(val: str) -> str:
    return (
        val.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
    )


def validate(graph: dict, sources_map: dict) -> list[str]:
    errors: list[str] = []
    valid_node_types = set(graph["node_types"])
    valid_edge_types = set(graph["edge_types"])
    node_ids: set[str] = set()

    for node in graph["nodes"]:
        nid = node.get("id", "")
        if not nid:
            errors.append("Node missing id")
            continue
        if nid in node_ids:
            errors.append(f"Duplicate node id: {nid}")
        node_ids.add(nid)
        if node.get("type") not in valid_node_types:
            errors.append(f"Node {nid} has invalid type: {node.get('type')}")
        cids = node.get("citation_ids", [])
        if not cids:
            errors.append(f"Node {nid} has no citation_ids")
        for cid in cids:
            if cid not in sources_map:
                errors.append(f"Node {nid} references unknown citation_id: {cid}")

    edge_ids: set[str] = set()
    for edge in graph["edges"]:
        eid = edge.get("id", "")
        if eid in edge_ids:
            errors.append(f"Duplicate edge id: {eid}")
        edge_ids.add(eid)
        if edge.get("source") not in node_ids:
            errors.append(f"Edge {eid} references unknown source: {edge.get('source')}")
        if edge.get("target") not in node_ids:
            errors.append(f"Edge {eid} references unknown target: {edge.get('target')}")
        if edge.get("relation") not in valid_edge_types:
            errors.append(f"Edge {eid} has invalid relation: {edge.get('relation')}")
        cids = edge.get("citation_ids", [])
        if not cids:
            errors.append(f"Edge {eid} has no citation_ids")
        for cid in cids:
            if cid not in sources_map:
                errors.append(f"Edge {eid} references unknown citation_id: {cid}")

    return errors


def export_csv(graph: dict) -> None:
    node_fields = [
        "id",
        "label",
        "type",
        "layer",
        "domain",
        "year",
        "formal_pattern",
        "oldspeak_equivalent",
        "examples",
        "description",
        "citation_ids",
    ]
    with NODES_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=node_fields)
        writer.writeheader()
        for n in graph["nodes"]:
            writer.writerow(
                {
                    "id": n["id"],
                    "label": n["label"],
                    "type": n["type"],
                    "layer": n["layer"],
                    "domain": n.get("domain", ""),
                    "year": n.get("year", ""),
                    "formal_pattern": n.get("formal_pattern", ""),
                    "oldspeak_equivalent": n.get("oldspeak_equivalent", ""),
                    "examples": " | ".join(n.get("examples", [])),
                    "description": n["description"],
                    "citation_ids": "; ".join(n["citation_ids"]),
                }
            )

    edge_fields = ["id", "source", "relation", "target", "rationale", "citation_ids"]
    with EDGES_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=edge_fields)
        writer.writeheader()
        for e in graph["edges"]:
            writer.writerow(
                {
                    "id": e["id"],
                    "source": e["source"],
                    "relation": e["relation"],
                    "target": e["target"],
                    "rationale": e.get("rationale", ""),
                    "citation_ids": "; ".join(e["citation_ids"]),
                }
            )


def export_turtle(graph: dict, sources_map: dict) -> None:
    lines = [
        "@prefix ns: <https://example.org/newspeak#> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix dcterms: <http://purl.org/dc/terms/> .",
        "",
        "# Newspeak Lexical Knowledge Graph (RDF/Turtle Export)",
        f"# Generated from {GRAPH_PATH.name}",
        "",
    ]

    for cid, src in sources_map.items():
        lines.append(f"ns:cite_{cid} a dcterms:BibliographicResource ;")
        lines.append(f'    dcterms:title "{ttl_escape(src["title"])}" ;')
        lines.append(f'    dcterms:issued "{src["year"]}" ;')
        lines.append(f'    dcterms:creator "{ttl_escape(", ".join(src["authors"]))}" .')
        lines.append("")

    for n in graph["nodes"]:
        lines.append(f"ns:{n['id']} a ns:{n['type']} ;")
        lines.append(f'    rdfs:label "{ttl_escape(n["label"])}" ;')
        lines.append(f'    ns:layer "{ttl_escape(n["layer"])}" ;')
        lines.append(f'    rdfs:comment "{ttl_escape(n["description"])}" ;')
        if n.get("formal_pattern"):
            lines.append(f'    ns:formalPattern "{ttl_escape(n["formal_pattern"])}" ;')
        if n.get("oldspeak_equivalent"):
            lines.append(f'    ns:oldspeakEquivalent "{ttl_escape(n["oldspeak_equivalent"])}" ;')
        refs = ", ".join(f"ns:cite_{cid}" for cid in n["citation_ids"])
        lines.append(f"    dcterms:source {refs} .")
        lines.append("")

    for e in graph["edges"]:
        pred = f"ns:{e['relation'].lower()}"
        lines.append(f"ns:{e['source']} {pred} ns:{e['target']} .")

    TTL_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def export_traceability_md(graph: dict, sources_map: dict) -> None:
    lines = [
        "# Rule & Enhancement Evidence Traceability Matrix",
        "",
        "Generated automatically by `scripts/build_and_validate.py` from `graph/newspeak_graph.json` and `citations/sources.json`.",
        "",
        "## Core Newspeak Rules (Orwell 1949)",
        "",
        "| ID | Rule | Domain | Formal Pattern | Citations |",
        "| --- | --- | --- | --- | --- |",
    ]
    for n in graph["nodes"]:
        if n["type"] == "Rule":
            pat = f"`{n['formal_pattern']}`" if n.get("formal_pattern") else "—"
            cites = ", ".join(f"`{c}`" for c in n["citation_ids"])
            lines.append(f"| `{n['id']}` | {n['label']} | {n.get('domain', '—')} | {pat} | {cites} |")

    lines.extend(
        [
            "",
            "## Post-1949 Enhancements & Critiques",
            "",
            "| ID | Enhancement / Model | Year | Domain | Citations |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for n in graph["nodes"]:
        if n["type"] == "Enhancement":
            cites = ", ".join(f"`{c}`" for c in n["citation_ids"])
            lines.append(
                f"| `{n['id']}` | {n['label']} | {n.get('year', '—')} | {n.get('domain', '—')} | {cites} |"
            )

    lines.extend(
        [
            "",
            "## Explicit Exceptions",
            "",
            "| ID | Exception | Domain | Citations |",
            "| --- | --- | --- | --- |",
        ]
    )
    for n in graph["nodes"]:
        if n["type"] == "Exception":
            cites = ", ".join(f"`{c}`" for c in n["citation_ids"])
            lines.append(f"| `{n['id']}` | {n['label']} | {n.get('domain', '—')} | {cites} |")

    TRACE_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    sources_data = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    sources_map = {s["id"]: s for s in sources_data["sources"]}

    errors = validate(graph, sources_map)
    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    export_csv(graph)
    export_turtle(graph, sources_map)
    export_traceability_md(graph, sources_map)

    type_counts = Counter(n["type"] for n in graph["nodes"])
    layer_counts = Counter(n["layer"] for n in graph["nodes"])
    print("Validation PASSED: 0 errors.")
    print(f"Total Nodes: {len(graph['nodes'])} | Total Edges: {len(graph['edges'])} | Citations: {len(sources_map)}")
    print("Nodes by Type:")
    for k, v in type_counts.most_common():
        print(f"  - {k}: {v}")
    print("Nodes by Layer:")
    for k, v in layer_counts.most_common():
        print(f"  - {k}: {v}")
    print("Exported:")
    print(f"  - {NODES_CSV.relative_to(ROOT)}")
    print(f"  - {EDGES_CSV.relative_to(ROOT)}")
    print(f"  - {TTL_PATH.relative_to(ROOT)}")
    print(f"  - {TRACE_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
