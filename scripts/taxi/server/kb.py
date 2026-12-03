"""kb.py — search the team's Obsidian vault (COM7-Knowledge-Base) for the assistant's kb_search tool

Index built in memory at server start: markdown split by headings into ~1,200-character chunks,
BM25 over Latin words + Thai character bigrams (Thai has no spaces between words).
Lines that look like secrets or personal data are masked before indexing, so they can never reach the API.
"""
import math
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

VAULT = Path(os.environ.get("KB_DIR", Path(__file__).resolve().parents[3] / "COM7-Knowledge-Base"))
SKIP_DIRS = {".obsidian", ".trash", "99_Archive", "_attachments", "attachments"}
CHUNK = 1200

_MASKS = [
    re.compile(r"(?i)\b(password|passwd|pwd|secret|token|api[_ -]?key|pre-?shared ?key|psk)\b\s*[:=：]\s*\S+"),
    re.compile(r"sk-ant-[\w-]{10,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"(?<!\d)0[689]\d{8}(?!\d)"),                     # Thai mobile numbers
    re.compile(r"(?<!\d)\d{13}(?!\d)"),                          # 13-digit ID numbers
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),                     # e-mail addresses
]
_THAI = re.compile(r"[฀-๿]+")
_STOP = re.compile(r"คืออะไร|หมายถึงอะไร|หมายความว่าอะไร|อะไรบ้าง|อะไร|ยังไง|อย่างไร|ทำไม|เพราะอะไร|ได้ไหม|ไหม|บ้าง|หน่อย|ครับ|ค่ะ|คะ|นะ|เท่าไหร่|เท่าไร|กี่|"
                   r"\b(what|why|how|is|are|the|of|does|do|mean|means)\b", re.I)
_LATIN = re.compile(r"[a-z0-9_][a-z0-9_.\-]*[a-z0-9_]|[a-z0-9]")


def _mask(text: str) -> str:
    for rx in _MASKS:
        text = rx.sub("[ซ่อน]", text)
    return text


def _tokens(text: str) -> list[str]:
    t = text.lower()
    out = [w for w in _LATIN.findall(t) if len(w) > 1]
    for run in _THAI.findall(t):
        out += [run[i:i + 2] for i in range(len(run) - 1)] or [run]
    return out


def _chunks(path: Path):
    text = _mask(path.read_text(encoding="utf-8", errors="replace"))
    title = path.stem
    head, buf = title, []
    def flush():
        body = "\n".join(buf).strip()
        if len(body) > 40:
            for i in range(0, len(body), CHUNK):
                yield head, body[i:i + CHUNK]
    for line in text.splitlines():
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            yield from flush()
            head, buf = m.group(2).strip(), []
        else:
            buf.append(line)
    yield from flush()


class KB:
    def __init__(self, root: Path = VAULT):
        self.docs, self.tf, self.df, self.len = [], [], Counter(), []
        if not root.is_dir():
            return
        for p in sorted(root.rglob("*.md")):
            if SKIP_DIRS & set(p.relative_to(root).parts):
                continue
            rel = str(p.relative_to(root)).replace("\\", "/")
            for head, body in _chunks(p):
                toks = _tokens(f"{p.stem} {head} {body}")
                c = Counter(toks)
                self.docs.append({"note": p.stem, "path": rel, "heading": head, "text": body})
                self.tf.append(c)
                self.len.append(len(toks))
                self.df.update(c.keys())
        self.N = len(self.docs)
        self.avg = sum(self.len) / self.N if self.N else 1
        self.post = defaultdict(list)
        for i, c in enumerate(self.tf):
            for t, f in c.items():
                self.post[t].append((i, f))

    def search(self, query: str, k: int = 5, max_chars: int = 900) -> list[dict]:
        if not self.N:
            return []
        query = _STOP.sub(" ", query)              # question words would match every "open questions" note
        q = Counter(_tokens(query))
        score = defaultdict(float)
        for t in q:
            n = self.df.get(t)
            if not n:
                continue
            idf = math.log(1 + (self.N - n + 0.5) / (n + 0.5))
            w = 1.0 if _THAI.match(t) else 2.5         # one Latin term (status_match, booking) outweighs a Thai bigram
            for i, f in self.post[t]:
                score[i] += w * idf * f * 2.5 / (f + 1.5 * (0.25 + 0.75 * self.len[i] / self.avg))
        best = sorted(score.items(), key=lambda x: -x[1])[:k]
        return [dict(self.docs[i], text=self.docs[i]["text"][:max_chars], score=round(s, 1)) for i, s in best]

    def stats(self) -> dict:
        return {"chunks": self.N, "notes": len({d["path"] for d in self.docs}), "vault": str(VAULT)}
