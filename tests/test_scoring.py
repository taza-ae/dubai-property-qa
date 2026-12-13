import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dpqa  # noqa: E402


class Scoring(unittest.TestCase):
    def test_gold_answers_score_as_correct(self):
        for it in dpqa.load():
            self.assertTrue(dpqa.correct(it, "Some reasoning.\nAnswer: " + it["answer"]), it["id"])

    def test_wrong_answers_score_as_wrong(self):
        for it in dpqa.load():
            wrong = {"yes": "No", "no": "Yes"}.get(it["answer"]) or ("A" if it["answer"] != "A" else "B") \
                if it["answer_type"] != "number" else str(float(it["answer"]) + 1 + 10 * float(it["tolerance"]))
            self.assertFalse(dpqa.correct(it, "Answer: " + wrong), it["id"])

    def test_parse_forms(self):
        cases = [("Answer: 1,200,000", "number", 1200000.0), ("الإجابة: ١٢٠٠٠٠٠", "number", 1200000.0),
                 ("Answer: AED 4,200", "number", 4200.0), ("Answer: 1.2 million", "number", 1200000.0),
                 ("Answer: **Yes**", "yes_no", "yes"), ("Answer: لا", "yes_no", "no"),
                 ("Answer: (B)", "choice", "B"), ("Answer: ب", "choice", "B"), ("", "number", None)]
        for text, kind, want in cases:
            self.assertEqual(dpqa.parse(text, kind), want, text)

    def test_items_have_sources(self):
        items = dpqa.load()
        self.assertEqual(len({i["id"] for i in items}), len(items))
        for it in items:
            self.assertTrue(it["source_url"].startswith("https://"), it["id"])
            self.assertTrue(it["rule_ids"], it["id"])
            self.assertTrue(it["question_ar"] and it["question_en"], it["id"])


if __name__ == "__main__":
    unittest.main()
