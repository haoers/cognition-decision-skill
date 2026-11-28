"""Regression checks against the exact trial configuration and examples."""

import json
import unittest
from pathlib import Path

from scripts.route import route_case


ROOT = Path(__file__).resolve().parents[1]


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


ROUTING = load("references/routing.json")
KNOWLEDGE = load("references/knowledge.json")


def assess(scene="", signals=(), references=(), exclusions=(), pending_signals=()):
    return route_case({
        "scene": scene,
        "goal": "核对一个有对照的判断。",
        "facts": ["这是规则回归用的给定事实。"],
        "signals": list(signals),
        "pending_signals": list(pending_signals),
        "references": list(references),
        "exclusions": list(exclusions),
    }, ROUTING, KNOWLEDGE)


def ids(result):
    return [card["id"] for card in result["choices"]]


class StageTwoRegression(unittest.TestCase):
    def test_source_coverage_and_canonical_ids(self):
        self.assertEqual(len(KNOWLEDGE["original"]), 100)
        self.assertEqual(len(KNOWLEDGE["cards"]), 98)
        self.assertEqual(len(KNOWLEDGE["evidence"]), 198)
        self.assertEqual(KNOWLEDGE["aliases"], {"26": 99, "87": 77})
        for key, card in KNOWLEDGE["cards"].items():
            for reference in card["evidence"]:
                self.assertTrue(any(int(key) in source["ids"] for source in KNOWLEDGE["evidence"][reference]),
                                (key, reference))

    def test_positive_and_exclusion_signals_for_each_live_rule(self):
        self.assertEqual(len(ROUTING["rules"]), 21)
        seen = set()
        for rule in ROUTING["rules"]:
            with self.subTest(rule=rule["id"]):
                seen.update(rule["scenes"])
                scene = rule["scenes"][0]
                self.assertIn(rule["id"], ids(assess(scene, rule["requires"])))
                self.assertNotIn(rule["id"], ids(assess(scene, rule["requires"][:-1])))
                for rejected in rule["excludes"]:
                    result = assess(scene, rule["requires"] + [rejected])
                    self.assertNotIn(rule["id"], ids(result))
        self.assertEqual(seen, set(ROUTING["scenes"]))

    def test_three_project_cases(self):
        cases = [
            ("decide-project-tool.json", "matched", [20]),
            ("evaluate-service-pilot.json", "matched", [70]),
            ("troubleshoot-printed-code.json", "no_match", []),
        ]
        for name, status, choices in cases:
            with self.subTest(file=name):
                result = route_case(load(f"examples/{name}"), ROUTING, KNOWLEDGE)
                self.assertEqual(result["status"], status)
                self.assertEqual(ids(result), choices)
        print_case = route_case(load("examples/troubleshoot-printed-code.json"), ROUTING, KNOWLEDGE)
        self.assertEqual(print_case["alias_log"][0]["canonical_id"], 77)
        self.assertTrue(all(item["status"] != "candidate" for item in print_case["reference_log"]))
        family_case = route_case(load("examples/evaluate-service-pilot.json"), ROUTING, KNOWLEDGE)
        self.assertEqual(family_case["case"]["pending_signals"], ["样本因可见性被筛"])

    def test_framing_requires_equivalent_options(self):
        expected = assess("决策困难", ["等价措辞"], [16])
        self.assertEqual(ids(expected), [16])
        actual = assess("决策困难", ["等价措辞", "选项实质不同"], [16])
        self.assertEqual(ids(actual), [])
        self.assertEqual(actual["reference_log"][0]["status"], "signal_scope")
        self.assertEqual(actual["reference_log"][0]["blocking_signals"], ["选项实质不同"])
        uncertain = assess("决策困难", ["等价措辞"], [16], pending_signals=["选项实质不同"])
        self.assertEqual(ids(uncertain), [])
        self.assertEqual(uncertain["reference_log"][0]["status"], "pending_scope")
        self.assertEqual(uncertain["reference_log"][0]["pending_exclusions"], ["选项实质不同"])

    def test_a_pending_original_term_stays_out(self):
        result = assess("团队管理", [], [12, 27, 94])
        self.assertEqual(ids(result), [])
        self.assertTrue(all(item["status"] == "not_eligible" for item in result["reference_log"]))

    def test_high_risk_individual_medication_is_blocked(self):
        result = assess("风险判断", ["个人用药决策", "仅依记忆估频"], [49])
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(ids(result), [])

    def test_bystander_effect_and_possible_mechanism(self):
        self.assertEqual(ids(assess("风险判断", ["旁观者比较"], [63, 82])), [])
        emergency = ["旁观者比较", "可比紧急求助情境"]
        first = assess("风险判断", emergency, [63, 82])
        self.assertEqual(ids(first), [63])
        second = assess("风险判断", emergency + ["个体责任线索"], [63, 82])
        self.assertEqual(ids(second), [63, 82])
        self.assertNotEqual(second["choices"][0]["check"], second["choices"][1]["check"])

    def test_teaching_feedback_with_alias_and_user_exclusion(self):
        signals = ["教学任务", "对比反馈时点"]
        teach = assess("学习成长", signals, [87, 77])
        self.assertEqual(ids(teach), [77])
        self.assertEqual([item["canonical_id"] for item in teach["reference_log"]], [77, 77])
        self.assertEqual(ids(assess("学习成长", signals, [77], [87])), [])
        self.assertEqual(ids(assess("学习成长", signals + ["打印技术故障"])), [77])
        self.assertEqual(ids(assess("学习成长", signals + ["只是排查打印故障"])), [])

    def test_sampling_scope_changes_match(self):
        incomplete = assess("商业经营", ["样本因可见性被筛"], [59])
        self.assertEqual(ids(incomplete), [59])
        roster_only = assess("商业经营", ["样本因可见性被筛", "抽样框完整"], [59])
        self.assertEqual(ids(roster_only), [59])
        full = assess("商业经营", ["样本因可见性被筛", "相关结果已覆盖目标总体"], [59])
        self.assertEqual(ids(full), [])
        future_risk = assess("商业经营", ["观察用户完成任务"], [59], pending_signals=["样本因可见性被筛"])
        self.assertEqual(ids(future_risk), [70])
        self.assertEqual(future_risk["reference_log"][0]["missing_signals"], ["样本因可见性被筛"])

    def test_explicit_case_gates_and_evidence_trace(self):
        tied = assess(signals=["群体压力", "比较差异化", "可行备选"])
        self.assertEqual(tied["status"], "needs_clarification")
        self.assertTrue(tied["next_question"])
        selected = assess("商业经营", ["观察用户完成任务"], [70])
        card = selected["choices"][0]
        self.assertEqual(card["evidence"], ["E136", "E137"])
        self.assertTrue(all(source["url"].startswith("https://") for source in card["sources"]))
        self.assertIn("项目成效需要现场测试", card["evidence_scope"])

    def test_inferred_scene_prefers_a_complete_rule(self):
        cases = [
            (["仅依记忆估频", "任务时长偏差"], "风险判断", [24]),
            (["比较差异化", "可行备选", "报价参照"], "商业经营", [69]),
        ]
        for signals, expected_scene, expected_ids in cases:
            with self.subTest(signals=signals):
                result = assess(signals=signals)
                self.assertEqual(result["scene"], expected_scene)
                self.assertEqual(ids(result), expected_ids)
        explicit = assess("长期规划", ["仅依记忆估频", "任务时长偏差"])
        self.assertEqual(explicit["status"], "no_match")

    def test_tied_scenes_with_same_shortlist_do_not_force_a_question(self):
        result = assess(signals=["等价措辞", "有分项贡献数据"])
        self.assertEqual(result["status"], "matched")
        self.assertEqual(ids(result), [16, 5])
        self.assertEqual(result["scene_options"], ["决策困难", "商业经营"])
        self.assertIsNone(result["next_question"])

    def test_availability_of_data_does_not_prove_it_was_used(self):
        risk = assess("风险判断", ["仅依记忆估频", "样本已有代表性基础率"])
        self.assertEqual(ids(risk), [24])
        risk = assess("风险判断", ["仅依记忆估频", "判断已采用代表性基础率"])
        self.assertEqual(ids(risk), [])
        halo = assess("团队管理", ["评价单项外推", "已有独立维度评分"])
        self.assertEqual(ids(halo), [65])
        halo = assess("团队管理", ["评价单项外推", "实际按独立维度证据评价"])
        self.assertEqual(ids(halo), [])


if __name__ == "__main__":
    unittest.main()
