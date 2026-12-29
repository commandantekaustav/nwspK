"""Generate eval/cases.jsonl deterministically from a fact table (answerable, unanswerable, two-source)."""
import json
from pathlib import Path

# (sentence, CNL gold line without source)
FACTS = [
    ("Acme Corp bought Beta Ltd.", "@org:acme_corp buy @org:beta_ltd"),
    ("Alice leads Acme Corp.", "@person:alice lead @org:acme_corp"),
    ("Beta Ltd owns Patent X.", "@org:beta_ltd own @thing:patent_x"),
    ("Bob joined Gamma Inc.", "@person:bob joined @org:gamma_inc"),
    ("Delta Co sells widgets.", "@org:delta_co sell @thing:widgets"),
    ("Carol reported the merger.", "@person:carol reported @event:merger"),
    ("Epsilon LLC paid 5 million.", "@org:epsilon_llc payed @money:5_million"),
    ("Zeta Bank backed Acme Corp.", "@org:zeta_bank backed @org:acme_corp"),
    ("Dan won election 2020.", "@person:dan win @event:election_2020"),
    ("Omega Labs makes chips.", "@org:omega_labs make @thing:chips"),
    ("Oslo needs water.", "@place:oslo need @thing:water"),
    ("Acme Corp denied fraud.", "@org:acme_corp denyed @event:fraud"),
    ("Erin counts votes.", "@person:erin count @thing:votes"),
    ("Beta Ltd drops prices.", "@org:beta_ltd drop @thing:prices"),
    ("Gamma Inc grows sales.", "@org:gamma_inc grow @thing:sales"),
    ("Frank buys shares.", "@person:frank buy @thing:shares"),
    ("Delta Co confirmed the merger.", "@org:delta_co confirmed @event:merger"),
    ("Gina leads Omega Labs.", "@person:gina lead @org:omega_labs"),
    ("Hank owns land.", "@person:hank own @thing:land"),
    ("Report 7 contains errors.", "@doc:report_7 contain @thing:errors"),
]
MISSING = ["Zork Industries", "Quentin", "Mars Base", "Yara Group", "Ivan", "Nova Fund"]


def main() -> None:
    cases = []
    n = len(FACTS)
    for i, (sent, gold) in enumerate(FACTS):
        cases.append({"id": f"ans-{i:02d}", "kind": "answerable", "context": {"S1": sent},
                      "query": "List every claim in the context.", "gold": [f"{gold} [S1]"]})
        sent2, gold2 = FACTS[(i + 7) % n]
        cases.append({"id": f"two-{i:02d}", "kind": "two_source", "context": {"S1": sent, "S2": sent2},
                      "query": "List every claim in the context.", "gold": [f"{gold} [S1]", f"{gold2} [S2]"]})
        who = MISSING[i % len(MISSING)]
        cases.append({"id": f"nul-{i:02d}", "kind": "unanswerable", "context": {"S1": sent},
                      "query": f"List every claim about {who}.", "gold": ["unfact [S1]"],
                      "decoy": f"{gold} [S1]"})
    out = Path(__file__).with_name("cases.jsonl")
    out.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in cases) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(cases)} cases -> {out}")


if __name__ == "__main__":
    main()
