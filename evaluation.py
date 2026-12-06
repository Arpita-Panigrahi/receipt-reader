import json
from decimal import Decimal, InvalidOperation
import pandas as pd
from number_utils import normalize_number_string


def num(v):
    if v is None:
        return None
    if isinstance(v, str):
        v = normalize_number_string(v)
    try:
        return Decimal(str(v))
    except InvalidOperation:
        return None


def text(v):
    return " ".join(str(v).lower().split()) if v else None


def evaluate(gt_jsons, receipts):
    rows = []

    def add(idx, field, g, p):
        rows.append(dict(receipt=idx, field=field, gt=g, pred=p,
                         gt_present=g is not None, pred_present=p is not None,
                         correct=g is not None and g == p))

    for idx, (gj, r) in enumerate(zip(gt_jsons, receipts)):
        parse = json.loads(gj)["gt_parse"]
        menu = parse.get("menu") or []
        menu = [menu] if isinstance(menu, dict) else menu
        preds = r.items if r else []

        for i, gi in enumerate(menu):
            pi = preds[i] if i < len(preds) else None
            add(idx, "item_name", text(gi.get("nm")), text(pi.item_name) if pi else None)
            add(idx, "quantity", num(gi.get("cnt")), num(pi.quantity) if pi else None)
            add(idx, "item_total", num(gi.get("price")), num(pi.total_price) if pi else None)
            if "unitprice" in gi:
                add(idx, "unit_price", num(gi["unitprice"]), num(pi.unit_price) if pi else None)

        sub = parse.get("sub_total") or {}
        add(idx, "subtotal", num(sub.get("subtotal_price")), num(r.subtotal) if r else None)
        add(idx, "tax", num(sub.get("tax_price")), num(r.tax) if r else None)
        add(idx, "total", num((parse.get("total") or {}).get("total_price")), num(r.total) if r else None)

    return pd.DataFrame(rows)


def summarize(df):
    g = df[df.gt_present].groupby("field").correct.agg(n="size", correct="sum")
    g["accuracy"] = g.correct / g.n
    p = df[df.pred_present].groupby("field").correct.agg(pred_n="size", pred_correct="sum")
    g = g.join(p)
    g["precision"] = g.pred_correct / g.pred_n
    return g[["n", "correct", "accuracy", "precision"]], df[df.gt_present].correct.mean()
