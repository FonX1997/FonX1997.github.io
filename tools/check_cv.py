"""Compare the ordered website references with the local Chinese and English TeX CVs."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
papers = json.loads((ROOT / "data/publications.json").read_text(encoding="utf-8"))


def citation(p):
    names = []
    for author in p["authors"]:
        initials = "-".join(part[0] + "." for part in author["given"].split("-"))
        name = initials + " " + author["family"]
        if name == "F. Li" and p["role"] == "corresponding":
            name += "*"
        names.append(name)
    text = f"{', '.join(names)}. {p['title']}. {p['journal']}, {p['year']}"
    if p.get("volume"):
        text += ", " + p["volume"]
    if p.get("number"):
        text += "(" + p["number"] + ")"
    if p.get("articleNumber") and p.get("pages") and p["articleNumber"] != p["pages"]:
        text += f", Art. {p['articleNumber']}, pp. {p['pages']}"
    elif p.get("articleNumber") or p.get("pages"):
        text += (": " if p.get("volume") else ", pp. ") + (p.get("articleNumber") or p["pages"])
    return text.replace("–", "-") + "."


def check(path):
    raw = path.read_text(encoding="utf-8")
    entries = [line for line in raw.splitlines() if r"\item " in line and "JCR Q" in line and "IF " in line]
    if len(entries) != len(papers):
        raise ValueError(f"{path.name}: {len(entries)} references for {len(papers)} website records")
    for line, p in zip(entries, papers):
        ref = line.split(r"\item ", 1)[1].split(r"\mbox{", 1)[0]
        ref = re.sub(r"\\(?:textbf|underline|textsuperscript|textit)|[{}]", "", ref)
        ref = ref.strip().replace("~", " ").replace("--", "-")
        checks = {
            "citation": ref == citation(p),
            "DOI": (r"\href{https://doi.org/%s}{%s}" % (p["doi"], p["doi"]) in line
                    if p.get("doi") else "doi.org/" not in line and "DOI:" not in line),
            "accepted": any(label in line for label in ("已录用", "已接收", "Accepted for publication")) == p["accepted"],
            "metrics": f"JCR {p['quartile']}, IF {p['impact']:.1f}" in line,
            "CAS": ("Top" in line.split("JCR Q")[-1]) == p["top"],
            "ESI": ("ESI" in line) == p["esi"],
            "CCF": ("CCF-A" in line) == (p.get("ccf") == "A"),
        }
        failed = [field for field, valid in checks.items() if not valid]
        if failed:
            raise ValueError(f"{path.name}: {p['id']} differs in {', '.join(failed)}")
    print(f"{path.name}: {len(entries)} references match")


if __name__ == "__main__":
    folder = ROOT.parent / "李峰的个人简历"
    for name in ("李峰个人简历-北京航空航天大学.tex", "Feng-Li-CV-Beihang-University.tex"):
        check(folder / name)
