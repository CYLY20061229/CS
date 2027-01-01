import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from armstrong_relation import construct_armstrong, validate_exact
from fd_utils import find_candidate_keys, minimal_cover, parse_schema
from normal_form import check_3nf, decompose_3nf


def load_sample(name):
    with (ROOT / "samples" / name).open(encoding="utf-8") as handle:
        return parse_schema(handle)


class CandidateKeyTests(unittest.TestCase):
    def test_case_a(self):
        attrs, fds = load_sample("candidate_a.txt")
        self.assertEqual({frozenset("A"), frozenset("B")}, set(find_candidate_keys(attrs, fds)))

    def test_case_b(self):
        attrs, fds = load_sample("candidate_b.txt")
        expected = {
            frozenset("A"),
            frozenset("E"),
            frozenset({"B", "C"}),
            frozenset({"C", "D"}),
        }
        self.assertEqual(expected, set(find_candidate_keys(attrs, fds)))

    def test_case_c(self):
        attrs, fds = load_sample("candidate_c.txt")
        expected = {
            frozenset({"A", "B"}),
            frozenset({"B", "C"}),
            frozenset({"A", "D"}),
            frozenset({"C", "D"}),
        }
        self.assertEqual(expected, set(find_candidate_keys(attrs, fds)))


class NormalFormTests(unittest.TestCase):
    def test_case_a_not_3nf(self):
        attrs, fds = load_sample("normal_a.txt")
        self.assertFalse(check_3nf(attrs, fds)[0])

    def test_case_b_is_3nf(self):
        attrs, fds = load_sample("normal_b.txt")
        self.assertTrue(check_3nf(attrs, fds)[0])

    def test_case_c_decomposition(self):
        attrs, fds = load_sample("normal_c.txt")
        relations = {frozenset(relation) for relation, _ in decompose_3nf(attrs, fds)}
        expected = {
            frozenset({"商品编号", "商品名称"}),
            frozenset({"仓库编号", "所在国家"}),
            frozenset({"商品编号", "仓库编号", "库存数量"}),
        }
        self.assertEqual(expected, relations)

    def test_case_d_adds_key_relation(self):
        attrs, fds = load_sample("normal_d.txt")
        relations = [relation for relation, _ in decompose_3nf(attrs, fds)]
        keys = find_candidate_keys(attrs, fds)
        self.assertTrue(any(any(set(key) <= relation for relation in relations) for key in keys))

    def test_case_e_minimal_cover_removes_redundancy(self):
        _, fds = load_sample("normal_e.txt")
        cover = minimal_cover(fds)
        self.assertLess(len(cover), len(fds))


class ArmstrongTests(unittest.TestCase):
    def test_all_three_cases_are_exact(self):
        domains = json.loads((ROOT / "llm_domains.json").read_text(encoding="utf-8"))
        for sample in ("armstrong_a.txt", "armstrong_b.txt", "armstrong_c.txt"):
            attrs, fds = load_sample(sample)
            rows = construct_armstrong(attrs, fds, domains)
            validate_exact(attrs, fds, rows)


if __name__ == "__main__":
    unittest.main()
