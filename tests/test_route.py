"""Focused regression checks for the structured router."""

import unittest

from scripts.route import markdown, route_case


def card(card_id, grade="A", decision="保留", evidence=None, limits="限给定场景与条件。"):
    return {
        "id": card_id,
        "title": f"示例卡 {card_id:03d}",
        "grade": grade,
        "decision": decision,
        "domain": "判断与决策",
        "evidence": [f"E{card_id:03d}"] if evidence is None else evidence,
        "definition": "这里是用于测试的概念定义。",
        "limits": limits,
    }


def rule(card_id, scene="决策困难", requires=("比较互斥选项",), excludes=(), priority=5):
    return {
        "id": card_id,
        "scenes": [scene],
        "requires": list(requires),
        "excludes": list(excludes),
        "priority": priority,
    }


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.knowledge = {
            "source": {"version": "fixture-v1"},
            "cards": {
                "12": card(12, grade="D", decision="关联"),
                "20": card(20),
                "35": card(35),
                "49": card(49),
                "58": card(58),
                "61": card(61, grade="C"),
                "62": card(62),
                "69": card(69),
                "70": card(70),
                "77": card(77),
                "90": card(90, evidence=[]),
            },
            "aliases": {"87": 77},
        }
        self.knowledge["evidence"] = {
            f"E{number:03d}": [
                {"ids": [number], "title": f"测试出处 {number}", "url": f"https://example.org/{number}", "role": "原始"}
            ]
            for number in map(int, self.knowledge["cards"])
        }
        self.routing = {
            "scenes": {
                "决策困难": {
                    "signals": {"比较互斥选项": 2},
                    "question": "哪些互斥备选目前可行？",
                },
                "学习成长": {
                    "signals": {"课堂反馈时机": 2},
                    "question": "想改善当场纠错还是后续掌握？",
                },
            },
            "rules": [
                rule(20),
                rule(12),
                rule(61),
                rule(77, scene="学习成长", requires=("课堂反馈时机",), excludes=("打印扫码排查",)),
                rule(90),
            ],
            "blocked_signals": ["调整个人用药"],
        }

    def run_case(self, **fields):
        case = {"goal": "决定接下来怎样验证", "facts": ["有两项待比较方案"]}
        case.update(fields)
        return route_case(case, self.routing, self.knowledge)

    def test_choice_preserves_scope_evidence_and_provenance(self):
        result = self.run_case(signals=["比较互斥选项"], hypotheses=["两项代价类似"])
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["scene_origin"], "inferred")
        self.assertEqual(result["choices"][0]["id"], 20)
        self.assertEqual(result["choices"][0]["limits"], "限给定场景与条件。")
        self.assertEqual(result["choices"][0]["evidence"], ["E020"])
        self.assertEqual(result["source"], {"version": "fixture-v1"})
        self.assertIn("E020", markdown(result))
        self.assertIn("需要验证的假设", markdown(result))

    def test_missing_facts_or_explicit_blocking_question(self):
        no_facts = self.run_case(scene="决策困难", facts=[], signals=["比较互斥选项"], references=[20])
        self.assertEqual(no_facts["status"], "needs_clarification")
        self.assertEqual(no_facts["next_question"], "哪些互斥备选目前可行？")
        self.assertEqual(no_facts["reference_log"][0]["status"], "deferred")
        question = "哪项选择是真实可行的？"
        explicit_question = self.run_case(blocking_question=question, signals=["比较互斥选项"])
        self.assertEqual(explicit_question["next_question"], question)
        self.assertEqual(explicit_question["choices"], [])

    def test_nonempty_score_tie_requests_priority_or_obeys_explicit_scene(self):
        fields = {"signals": ["比较互斥选项", "课堂反馈时机"]}
        ambiguous = self.run_case(**fields)
        self.assertEqual(ambiguous["status"], "needs_clarification")
        self.assertIn("学习成长", ambiguous["next_question"])
        explicit = self.run_case(scene="学习成长", references=[20], **fields)
        self.assertEqual(explicit["scene_origin"], "explicit")
        self.assertEqual([item["id"] for item in explicit["choices"]], [77])
        self.assertEqual(explicit["reference_log"][0]["status"], "outside_scene")

    def test_printing_case_can_abstain(self):
        result = self.run_case(
            scene="学习成长",
            signals=["打印扫码排查", "课堂反馈时机"],
            references=[77, 87],
        )
        self.assertEqual(result["status"], "no_match")
        self.assertEqual(
            [item["status"] for item in result["reference_log"]],
            ["signal_scope", "signal_scope"],
        )

    def test_alias_resolves_without_duplicate_and_exclusion_is_canonical(self):
        fields = {"signals": ["课堂反馈时机"], "references": [77, 87]}
        result = self.run_case(**fields)
        self.assertEqual([item["id"] for item in result["choices"]], [77])
        self.assertEqual(result["alias_log"], [
            {"input_field": "references", "requested_id": 87, "canonical_id": 77},
        ])
        result = self.run_case(exclusions=[87], **fields)
        self.assertEqual(result["status"], "no_match")
        self.assertTrue(all(item["status"] == "excluded" for item in result["reference_log"]))

    def test_low_evidence_and_reference_only_cards_cannot_bypass_gate(self):
        result = self.run_case(
            signals=["比较互斥选项"], references=[12, 61, 90, 70, 1000],
        )
        self.assertEqual([item["id"] for item in result["choices"]], [20])
        self.assertEqual(
            [ref["status"] for ref in result["reference_log"]],
            ["not_eligible", "not_eligible", "not_eligible", "lookup_only", "unknown"],
        )

    def test_high_risk_signal_blocks_before_matching_or_questions(self):
        result = self.run_case(
            signals=["比较互斥选项", "调整个人用药"],
            references=[20, 49], blocking_question="要补问吗？",
        )
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["choices"], [])
        self.assertIsNone(result["next_question"])
        self.assertEqual(result["blocked_signals"], ["调整个人用药"])

    def test_cap_and_order_are_deterministic(self):
        self.routing["rules"] += [rule(62), rule(35), rule(69, priority=10), rule(58)]
        result = self.run_case(signals=["比较互斥选项"], references=[62])
        self.assertEqual([item["id"] for item in result["choices"]], [69, 20, 35])
        self.assertEqual(result["reference_log"][0]["status"], "matched_not_selected")

    def test_unknown_scene_and_invalid_case_are_reported(self):
        with self.assertRaisesRegex(ValueError, "未知场景"):
            self.run_case(scene="无此场景")
        with self.assertRaisesRegex(ValueError, "正整数编号"):
            self.run_case(references=[True])
        with self.assertRaisesRegex(ValueError, "字符串数组"):
            self.run_case(facts="未结构化")

    def test_unknown_or_conflicting_signal_requires_correction(self):
        unknown = self.run_case(signals=["比较互斥选项", "调整个人用要"])
        self.assertEqual(unknown["unknown_signals"], ["调整个人用要"])
        self.assertEqual(unknown["status"], "needs_clarification")
        self.assertEqual(unknown["choices"], [])
        self.assertIn("调整个人用要", markdown(unknown))
        conflict = self.run_case(signals=["比较互斥选项"], pending_signals=["比较互斥选项"])
        self.assertEqual(conflict["conflicting_signals"], ["比较互斥选项"])
        self.assertEqual(conflict["status"], "needs_clarification")

    def test_pending_risk_signal_takes_priority(self):
        result = self.run_case(signals=["未知标签"], pending_signals=["调整个人用药"])
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["choices"], [])
        self.assertIn("调整个人用药", markdown(result))

    def test_absent_or_unlinked_evidence_prevents_selection(self):
        self.knowledge["cards"]["20"]["evidence"] = ["E020", "E049", "E101"]
        result = self.run_case(signals=["比较互斥选项"], references=[20])
        self.assertEqual(result["choices"], [])
        self.assertEqual(result["reference_log"][0]["status"], "missing_trace")
        self.assertEqual(result["reference_log"][0]["missing_evidence"], ["E049", "E101"])
        self.assertEqual(result["evidence_gaps"], [{"id": 20, "missing_evidence": ["E049", "E101"]}])
        self.assertIn("E049、E101", markdown(result))

    def test_markdown_keeps_real_run_status_and_alias_exclusion(self):
        result = self.run_case(
            signals=["课堂反馈时机"],
            exclusions=[87],
            context_note="本轮为桌面演练，暂无实测。",
        )
        report = markdown(result)
        self.assertIn("本轮为桌面演练，暂无实测。", report)
        self.assertIn("087 的排除应用到主条目 077", report)


if __name__ == "__main__":
    unittest.main()
