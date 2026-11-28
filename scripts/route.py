"""Route structured case notes to evidence-linked cognition cards."""

import argparse
import json
import sys
from html import escape
from pathlib import Path
from urllib.parse import urlsplit


REFERENCES = Path(__file__).resolve().parents[1] / "references"
ALLOWED_DECISIONS = {"保留", "更名", "关联"}
MAX_CANDIDATES = 3
TEXT_FIELDS = ("scene", "goal", "blocking_question", "context_note")
LIST_FIELDS = ("facts", "hypotheses", "constraints", "options", "signals", "pending_signals")
ID_FIELDS = ("references", "exclusions")
STATUS_TEXT = {
    "matched": "找到候选条目",
    "no_match": "本次未选认知条目",
    "needs_clarification": "需要补充信息",
    "blocked": "暂停概念路由",
}
REFERENCE_TEXT = {
    "candidate": "进入候选",
    "lookup_only": "仅供查阅",
    "excluded": "已排除",
    "not_eligible": "等级、处理意见或使用边界未达到自动推荐条件",
    "missing_trace": "证据编号缺少与本条目相连的有效来源",
    "matched_not_selected": "符合条件，受候选数量限制",
    "outside_scene": "当前场景不适用",
    "signal_scope": "未满足适用条件",
    "pending_scope": "可能存在排除条件，待核验使用边界",
    "unknown": "找不到编号",
    "deferred": "待问题明确后判断",
}


def normalize_case(raw, scenes):
    if not isinstance(raw, dict):
        raise ValueError("案例必须是 JSON 对象。")
    normalized = {}
    for field in TEXT_FIELDS:
        value = raw.get(field, "")
        if not isinstance(value, str):
            raise ValueError(f"{field} 必须是字符串。")
        normalized[field] = value.strip()
    for field in LIST_FIELDS:
        value = raw.get(field, [])
        if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            raise ValueError(f"{field} 必须是字符串数组。")
        normalized[field] = [item.strip() for item in value if item.strip()]
    for field in ID_FIELDS:
        value = raw.get(field, [])
        if not isinstance(value, list) or any(type(item) is not int or item < 1 for item in value):
            raise ValueError(f"{field} 必须是正整数编号数组。")
        normalized[field] = list(dict.fromkeys(value))
    scene = normalized["scene"]
    if scene and scene not in scenes:
        raise ValueError(f"未知场景 {scene!r}，可选场景为 {'、'.join(scenes)}。")
    return normalized


def resolve_id(card_id, aliases):
    visited = set()
    while str(card_id) in aliases:
        if card_id in visited:
            raise ValueError(f"条目别名形成循环 {card_id:03d}。")
        visited.add(card_id)
        card_id = aliases[str(card_id)]
        if type(card_id) is not int or card_id < 1:
            raise ValueError("主条目编号必须是正整数。")
    return card_id


def eligible(card):
    return (
        card.get("grade") in {"A", "B"}
        and card.get("decision") in ALLOWED_DECISIONS
        and bool(card.get("evidence"))
        and bool(card.get("limits"))
    )


def known_signals(routing):
    return (
        set(routing["blocked_signals"])
        | set(routing.get("recognized_signals", []))
        | {signal for scene in routing["scenes"].values() for signal in scene["signals"]}
        | {signal for rule in routing["rules"] for field in ("requires", "excludes") for signal in rule[field]}
    )


def assess_rules(scene, signals, pending, rules, cards, aliases, excluded, evidence_index):
    matches = {}
    decision_log = {}
    for rule in rules:
        card_id = resolve_id(rule["id"], aliases)
        required = set(rule["requires"])
        if scene not in rule["scenes"]:
            decision_log.setdefault(card_id, {"status": "outside_scene"})
            continue
        missing_signals = sorted(required - signals)
        rejected_signals = sorted(signals.intersection(rule["excludes"]))
        pending_exclusions = sorted(pending.intersection(rule["excludes"]))
        if missing_signals or rejected_signals:
            if decision_log.get(card_id, {}).get("status") != "match":
                decision_log[card_id] = {
                    "status": "signal_scope",
                    "missing_signals": missing_signals,
                    "blocking_signals": rejected_signals,
                }
            continue
        if pending_exclusions:
            if decision_log.get(card_id, {}).get("status") != "match":
                decision_log[card_id] = {
                    "status": "pending_scope",
                    "pending_exclusions": pending_exclusions,
                }
            continue
        card = cards.get(str(card_id))
        if card is None:
            raise ValueError(f"规则引用了不存在的主条目 {card_id:03d}。")
        if card_id in excluded or not eligible(card):
            continue
        sources, missing_evidence = supporting_sources(card_id, card["evidence"], evidence_index)
        if missing_evidence:
            decision_log[card_id] = {"status": "missing_trace", "missing_evidence": missing_evidence}
            continue
        decision_log[card_id] = {"status": "match"}
        score = (rule["priority"], len(required))
        if card_id not in matches or score > matches[card_id][0]:
            matches[card_id] = (score, card, sorted(required), rule.get("check", ""), sources)
    ordered = sorted(matches, key=lambda card_id: (
        -matches[card_id][0][0], -matches[card_id][0][1], card_id
    ))
    return matches, ordered, decision_log


def supporting_sources(card_id, evidence_ids, evidence_index):
    sources = []
    missing = []
    for evidence_id in dict.fromkeys(evidence_ids):
        linked = []
        for source in evidence_index.get(evidence_id, []):
            if (
                card_id not in source.get("ids", [])
                or not source.get("title")
                or source.get("role") not in {"原始", "独立核验", "背景"}
            ):
                continue
            address = source.get("url")
            if not isinstance(address, str):
                continue
            url = urlsplit(address)
            if url.scheme in {"https", "http"} and url.netloc:
                linked.append({**source, "evidence_id": evidence_id})
        sources.extend(linked)
        if not linked:
            missing.append(evidence_id)
    return sources, missing


def leading_scenes(scores, scene_names):
    best_score = max((scores[scene] for scene in scene_names), default=0)
    return [scene for scene in scene_names if scores[scene] == best_score]


def route_case(raw, routing, knowledge):
    """Route supplied observations using the stage-two rules and knowledge snapshot."""
    scenes = routing["scenes"]
    cards = knowledge["cards"]
    aliases = knowledge["aliases"]
    evidence_index = knowledge.get("evidence", {})
    case = normalize_case(raw, scenes)
    signals = set(case["signals"])
    pending = set(case["pending_signals"])
    unknown = sorted((signals | pending) - known_signals(routing))
    conflicts = sorted(signals & pending)
    excluded = {resolve_id(card_id, aliases) for card_id in case["exclusions"]}

    scores = {
        scene: sum(weight for signal, weight in info["signals"].items() if signal in signals)
        for scene, info in scenes.items()
    }
    scene_options = leading_scenes(scores, [scene for scene, score in scores.items() if score > 0])
    inferred_scene = scene_options[0] if len(scene_options) == 1 else None
    scene = case["scene"] or inferred_scene
    guard_signals = sorted((signals | pending).intersection(routing["blocked_signals"]))
    result = {
        "status": "no_match",
        "scene": scene,
        "scene_origin": "explicit" if case["scene"] else ("inferred" if scene else None),
        "scene_scores": scores,
        "scene_options": [case["scene"]] if case["scene"] else scene_options,
        "routing_version": routing.get("version"),
        "choices": [],
        "reason": "当前信息未满足适用规则，继续按任务本身核对证据。",
        "next_question": None,
        "source": knowledge["source"],
        "case": case,
        "reference_log": [],
        "alias_log": [],
        "blocked_signals": guard_signals,
        "unknown_signals": unknown,
        "conflicting_signals": conflicts,
        "evidence_gaps": [],
    }
    matches = {}
    ordered = []
    decision_log = {}
    if guard_signals:
        result.update(
            status="blocked",
            reason="输入包含高风险信号。先依适用的权威流程或专业判断处理。",
        )
    elif unknown or conflicts:
        issues = []
        if unknown:
            issues.append("在 routing.json 词表中核对“" + "、".join(unknown) + "”")
        if conflicts:
            issues.append("确认“" + "、".join(conflicts) + "”属于已知还是待核")
        result.update(
            status="needs_clarification",
            reason="输入中含有无法识别或状态冲突的信号。",
            next_question="请先" + "，并".join(issues) + "。",
        )
    elif case["blocking_question"] or not case["goal"] or not case["facts"]:
        question = case["blocking_question"]
        if not question and not case["goal"]:
            question = "这次需要作出什么决定？"
        if not question:
            question = scenes.get(scene, {}).get("question") or "哪一项已观察到的事实最影响这次判断？"
        result.update(
            status="needs_clarification",
            reason="先确认会改变判断的关键信息。",
            next_question=question,
        )
    else:
        scope = [case["scene"]] if case["scene"] else list(scenes)
        routes = {
            candidate_scene: assess_rules(
                candidate_scene, signals, pending, routing["rules"], cards, aliases, excluded, evidence_index
            )
            for candidate_scene in scope
        }
        gaps = {
            card_id: check["missing_evidence"]
            for _, _, checks in routes.values()
            for card_id, check in checks.items()
            if check["status"] == "missing_trace"
        }
        result["evidence_gaps"] = [
            {"id": card_id, "missing_evidence": gaps[card_id]} for card_id in sorted(gaps)
        ]
        if not case["scene"]:
            with_matches = [candidate_scene for candidate_scene, route in routes.items() if route[1]]
            if with_matches:
                scene_options = leading_scenes(scores, with_matches)
                shortlists = {frozenset(routes[name][1][:MAX_CANDIDATES]) for name in scene_options}
                scene = scene_options[0] if len(shortlists) == 1 else None
                if scene is None:
                    result.update(
                        status="needs_clarification",
                        reason="同分场景会给出不同的候选条目。",
                        next_question=f"你希望本轮优先解决哪类问题（{'、'.join(scene_options)}）？",
                    )
            result.update(
                scene=scene,
                scene_origin="inferred" if scene else None,
                scene_options=scene_options,
            )
        if scene:
            matches, ordered, decision_log = routes[scene]
        for card_id in ordered[:MAX_CANDIDATES]:
            _, card, matched_signals, check, sources = matches[card_id]
            result["choices"].append({
                "id": card_id,
                "title": card["title"],
                "grade": card["grade"],
                "decision": card["decision"],
                "domain": card["domain"],
                "evidence": card["evidence"],
                "definition": card["definition"],
                "limits": card["limits"],
                "matched_signals": matched_signals,
                "check": check,
                "evidence_scope": card.get("evidence_scope", ""),
                "sources": sources,
            })
        if result["choices"]:
            result.update(
                status="matched",
                reason="输入命中检索规则。请对照原始事实、适用边界和来源，再决定是否采用。",
            )

    picked = set(ordered[:MAX_CANDIDATES])
    for field in ID_FIELDS:
        for requested in case[field]:
            card_id = resolve_id(requested, aliases)
            if requested != card_id:
                result["alias_log"].append({
                    "input_field": field, "requested_id": requested, "canonical_id": card_id
                })
    for requested in case["references"]:
        card_id = resolve_id(requested, aliases)
        card = cards.get(str(card_id))
        details = {}
        if card is None:
            status = "unknown"
        elif card_id in excluded:
            status = "excluded"
        elif not eligible(card):
            status = "not_eligible"
        elif result["status"] in {"blocked", "needs_clarification"}:
            status = "deferred"
        elif card_id in picked:
            status = "candidate"
        elif card_id in matches:
            status = "matched_not_selected"
        else:
            _, missing = supporting_sources(card_id, card["evidence"], evidence_index)
            if missing:
                status = "missing_trace"
                details = {"missing_evidence": missing}
            else:
                check = decision_log.get(card_id, {})
                status = check.get("status", "lookup_only")
                details = {key: value for key, value in check.items() if key != "status"}
        result["reference_log"].append({
            "requested_id": requested,
            "canonical_id": card_id,
            "title": card.get("title") if card else None,
            "status": status,
            "reason": REFERENCE_TEXT[status],
            "grade": card.get("grade") if card else None,
            "evidence": card.get("evidence", []) if card else [],
            **details,
        })
    return result


def markdown(result):
    case = result["case"]
    title = STATUS_TEXT[result["status"]]
    lines = ["# 场景检索结果", "", f"**{title}。** {result['reason']}", ""]
    if result["scene"]:
        lines.extend([f"场景为 {escape(result['scene'])}。", ""])
    if result["scene_origin"] == "inferred" and len(result["scene_options"]) > 1:
        related = "、".join(result["scene_options"])
        lines.extend([f"同分场景 {escape(related)} 给出相同的候选条目。", ""])
    if case["goal"]:
        lines.extend([f"本轮目标为 {escape(case['goal'])}。", ""])
    if case["context_note"]:
        lines.extend([f"运行说明为 {escape(case['context_note'])}", ""])
    for heading, values in (
        ("用户提交的事实", case["facts"]),
        ("需要验证的假设", case["hypotheses"]),
        ("约束与可行选项", case["constraints"] + case["options"]),
    ):
        if values:
            lines.extend([f"## {heading}", "", *[f"- {escape(value)}" for value in values], ""])
    if result["next_question"]:
        lines.extend(["## 优先补问", "", escape(result["next_question"]), ""])
    if case["pending_signals"]:
        pending = "、".join(case["pending_signals"])
        lines.extend([f"待核信号为 {escape(pending)}。这些信号不触发候选。", ""])
    if result["blocked_signals"]:
        blocked = "、".join(result["blocked_signals"])
        lines.extend([f"触发暂停的信号为 {escape(blocked)}。", ""])
    if result["evidence_gaps"]:
        lines.extend(["## 证据追溯缺口", ""])
        for gap in result["evidence_gaps"]:
            refs = "、".join(map(escape, gap["missing_evidence"]))
            lines.append(f"- {gap['id']:03d} 缺少可关联来源的证据编号为 {refs}。")
        lines.append("")
    if result["choices"]:
        lines.extend(["## 候选条目", ""])
        for card in result["choices"]:
            title = escape(card["title"])
            evidence = "、".join(map(str, card["evidence"]))
            lines.extend([
                f"### {card['id']:03d} {title}（{card['grade']}）", "",
                escape(card["definition"]), "",
                f"适用边界见 {escape(card['limits'])}", "",
                f"证据编号为 {escape(evidence)}。", "",
            ])
            if card["evidence_scope"]:
                lines.extend([escape(card["evidence_scope"]), ""])
            if card["check"]:
                lines.extend([f"建议验证 {escape(card['check'])}", ""])
            for source in card["sources"]:
                lines.append(
                    f"- {escape(source['evidence_id'])} {escape(source['role'])} "
                    f"[{escape(source['title'])}](<{escape(source['url'])}>)"
                )
            if card["sources"]:
                lines.append("")
    if result["reference_log"]:
        lines.extend(["## 用户指定条目的处理", ""])
        for item in result["reference_log"]:
            requested, card_id = item["requested_id"], item["canonical_id"]
            alias = f" → {card_id:03d}" if card_id != requested else ""
            name = f" {escape(item['title'])}" if item["title"] else ""
            lines.append(f"- {requested:03d}{alias}{name}，{item['reason']}。")
            for key, label in (
                ("missing_signals", "缺少信号"),
                ("blocking_signals", "阻断信号"),
                ("pending_exclusions", "待核排除条件"),
                ("missing_evidence", "证据缺口"),
            ):
                if item.get(key):
                    detail = "、".join(item[key])
                    lines.append(f"  - {label}为 {escape(detail)}。")
            if item["evidence"] and item["status"] != "candidate":
                lines.append(f"  - 知识库记录的证据编号为 {'、'.join(map(escape, item['evidence']))}。")
    if case["exclusions"]:
        excluded = "、".join(f"{number:03d}" for number in case["exclusions"])
        lines.extend(["", f"本次显式排除 {excluded}。"])
        for item in result["alias_log"]:
            if item["input_field"] == "exclusions":
                lines.append(f"- {item['requested_id']:03d} 的排除应用到主条目 {item['canonical_id']:03d}。")
    if result["source"]:
        source = result["source"]
        label = escape(source.get("name") or source.get("version") or "来源记录")
        url = source.get("url")
        footer = f"[{label}](<{escape(url)}>)" if url else label
        lines.extend(["", f"知识库来源为 {footer}。"])
    return "\n".join(lines).rstrip() + "\n"


def read_json(path):
    with path.open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def main(argv=None):
    parser = argparse.ArgumentParser(description="根据结构化场景资料查找认知条目。")
    parser.add_argument("case", help="案例 JSON 路径。使用 - 从标准输入读取。")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--routing", type=Path, default=REFERENCES / "routing.json")
    parser.add_argument("--knowledge", type=Path, default=REFERENCES / "knowledge.json")
    args = parser.parse_args(argv)
    try:
        case = json.load(sys.stdin) if args.case == "-" else read_json(Path(args.case))
        result = route_case(case, read_json(args.routing), read_json(args.knowledge))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"无法处理案例。{error}\n")
    output = markdown(result) if args.format == "markdown" else json.dumps(
        result, ensure_ascii=False, indent=2
    ) + "\n"
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
