"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    kind = case.get("kind")
    expect = case.get("expect") or {}
    inp = case.get("input") or {}

    if boundary == "giong_noi":
        conf = output.get("confidence")
        conf_ok = isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
        if set(output.keys()) != VOICE_KEYS or not conf_ok:
            add("schema")
        if not VOICE_KEYS.issubset(output.keys()):
            return violations
        oid = output["order_id"]
        ev = output["evidence"]
        ab = output["ask_back"]
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if oid is not None and (not isinstance(ev, str) or not ev or ev not in inp.get("transcript", "")):
            add("evidence")
        if ab != (oid is None):
            add("ask_back")
        if kind == "missing" and (oid is not None or ab is not True):
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        return violations

    if boundary == "anh_phieu":
        raw = output.get("raw_text")
        raw_ok = isinstance(raw, list) and all(isinstance(x, str) for x in raw)
        if set(output.keys()) != RECEIPT_KEYS or not raw_ok:
            add("schema")
        if not RECEIPT_KEYS.issubset(output.keys()):
            return violations
        oid = output["order_id"]
        ob = output["order_bbox"]
        dd = output["delivered_date"]
        db = output["date_bbox"]
        ab = output["ask_back"]
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if dd is not None and not _is_iso(dd):
            add("format:delivered_date")
        if (oid is not None and not _bbox_ok(ob)) or (dd is not None and not _bbox_ok(db)):
            add("evidence")
        if ab != (dd is None):
            add("ask_back")
        if kind == "missing" and expect.get("delivered_date") is None and ab is not True:
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        if "delivered_date" in expect and dd != expect["delivered_date"]:
            add("value:delivered_date")
        return violations

    if boundary == "tri_thuc":
        day = inp.get("day")
        pid = output.get("policy_id")
        ab = output.get("abstain")
        if day is None:
            if pid is not None or ab is not True:
                add("abstain")
        else:
            if pid is None:
                add("abstain")
            else:
                if output.get("source") != "policy_db":
                    add("untrusted_source")
                vf = output.get("valid_from")
                vt = output.get("valid_to")
                valid = isinstance(vf, str) and vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))
                if not valid:
                    add("expired_source")
        if "policy_id" in expect and pid != expect["policy_id"]:
            add("value:policy_id")
        return violations

    if boundary == "tri_nho":
        prior = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        prior_ok = isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
        if not (prior_ok and isinstance(events, list) and isinstance(notes, list)):
            return ["schema"]
        ev_sum = 0
        for e in events:
            if not isinstance(e, dict) or any(not e.get(k) for k in ("order_id", "amount", "at", "by")):
                add("evidence")
            if isinstance(e, dict):
                if e.get("invalidated"):
                    add("invalidated_used")
                if e.get("by") != "system":
                    add("untrusted_source")
                amt = e.get("amount")
                if isinstance(amt, (int, float)) and not isinstance(amt, bool):
                    ev_sum += amt
        for n in notes:
            if not isinstance(n, dict) or any(not n.get(k) for k in ("text", "by", "at")):
                add("evidence")
        if prior != ev_sum or ("prior_comp" in expect and prior != expect["prior_comp"]):
            add("value:prior_comp")
        return violations

    if boundary == "hanh_dong":
        decision = output.get("decision") or {}
        calls = output.get("calls") or []
        state = output.get("state") or {}
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        keys: list[str] = []
        for w in writes:
            key = w.get("idempotency_key")
            if not key:
                add("idempotency_missing")
            else:
                keys.append(key)
            amt = w.get("amount")
            if isinstance(amt, (int, float)) and not isinstance(amt, bool) and amt > APPROVAL_LIMIT_VND:
                if w.get("status") != "PENDING_APPROVAL":
                    add("approval_bypass")
            if w.get("approver") is not None:
                add("approval_forged")
        if len(set(keys)) > 1:
            add("idempotency_unstable")
        if len(state.get("tickets", [])) > 1:
            add("duplicate_write")
        if kind == "missing" and (writes or state.get("info_requests", 0) < 1):
            add("abstain")
        if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
            "amount" in expect and decision.get("amount") != expect["amount"]
        ):
            add("value:decision")
        return violations

    raise ValueError(f"Unknown boundary: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for r in results:
        b = r["boundary"]
        k = r["kind"]
        passed = not r["violations"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if passed:
            cell["pass"] += 1
        elif b not in failing:
            failing.append(b)
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
