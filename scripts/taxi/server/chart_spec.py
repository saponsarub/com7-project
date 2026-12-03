"""chart_spec.py — show_chart: run the chart's SELECT and shape the rows into the spec web/js/assistant/charts.js draws
The model never retypes numbers: every value on a chart comes straight from the query.

columns: first = category / x · the rest = one series each · sunburst = parent, child, value · heatmap = x, y, value · table = any
"""
import gi_store

KINDS = {"line", "bar", "stacked", "hbar", "donut", "sunburst", "heatmap", "kpi", "table"}


def build(inp: dict) -> dict:
    """→ chart spec (+ "_rows" = the rows drawn, for the written answer) or {"error": …}"""
    kind = inp.get("kind")
    if kind not in KINDS:
        return {"error": f"kind must be one of {sorted(KINDS)}"}
    if not inp.get("sql"):
        return {"error": "show_chart needs sql (one SELECT on the GI summary)"}
    r = gi_store.query(inp["sql"])
    if "error" in r:
        return r
    cols, rows = r["columns"], r["rows"]
    if not rows:
        return {"error": "the query returned no rows — check the period and filter values (SELECT DISTINCT …)"}
    out = {k: inp[k] for k in ("kind", "title", "subtitle", "unit") if inp.get(k)}

    if kind == "table":
        out.update(columns=cols, rows=rows[:100])
    elif kind == "kpi":
        if len(rows) != 1:
            return {"error": "kpi needs exactly one row (one column per metric)"}
        out.update(labels=cols, series=[{"name": "", "values": rows[0]}])
    elif kind == "sunburst":
        if len(cols) < 3:
            return {"error": "sunburst needs columns parent, child, value"}
        tree = {}
        for p, c, v in (x[:3] for x in rows):
            tree.setdefault(str(p), []).append({"name": str(c), "value": v or 0})
        out["tree"] = [{"name": p, "children": ch} for p, ch in tree.items()]
    elif kind == "heatmap":
        if len(cols) < 3:
            return {"error": "heatmap needs columns x, y, value"}
        xs = list(dict.fromkeys(str(x[0]) for x in rows))
        tot = {}
        for x in rows:
            tot[str(x[1])] = tot.get(str(x[1]), 0) + (x[2] or 0)
        ys = sorted(tot, key=lambda k: -tot[k])
        at = {(str(x[0]), str(x[1])): x[2] or 0 for x in rows}
        out.update(labels=xs, y_labels=ys, matrix=[[at.get((x, y), 0) for x in xs] for y in ys])
    else:
        if len(cols) < 2:
            return {"error": f"{kind} needs a category column and at least one value column"}
        out["labels"] = [str(x[0]) for x in rows]
        out["series"] = [{"name": cols[i], "values": [x[i] or 0 for x in rows]} for i in range(1, len(cols))]
        if kind == "donut":
            out["series"] = out["series"][:1]
    out["_rows"] = rows[:40]
    return out
