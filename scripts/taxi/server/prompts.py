"""prompts.py — system prompt per page, cached for 1 hour
Order = most stable first (instructions · rule base · GI schema · page notes) so the cached prefix stays valid.
Edit the text in prompts/*.md; restart the server to load it.
"""
import gi_store
from settings import PROMPTS

BASE = "\n\n".join([(PROMPTS / "assistant_th.md").read_text(encoding="utf-8"),
                    (PROMPTS / "rules_ev.md").read_text(encoding="utf-8"),
                    "# GI Core summary tables\n" + gi_store.schema_text()])

PAGE = {
    # page notes in English on purpose: Thai costs 2–3× the tokens (the model still answers in Thai)
    "gi": "Page: GI sales dashboard (Aion + EV7 taxi applications). A message may start with [page: period A → B] = the date range on screen; use it when the user gives no period.",
    "map": (PROMPTS / "page_map.md").read_text(encoding="utf-8"),
}

# 1-hour cache on tools + system: questions minutes apart no longer rewrite the prefix (writes cost 2×, reads 0.05×)
SYSTEM = {p: [{"type": "text", "text": BASE}, {"type": "text", "text": PAGE[p], "cache_control": {"type": "ephemeral", "ttl": "1h"}}]
          for p in PAGE}
