"""The lighteval task without lighteval itself: the same scorer, the same task names, and an install line that works.

lighteval 0.13.0 does not pin the libraries under it, and their newest versions break it; the README names versions that
work together. Standard library only.
"""
import glob
import json
import os
import re
import sys
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import dpqa  # noqa: E402

TASK_FILE = os.path.join("integrations", "lighteval", "dubai_property_qa.py")


def read(*name):
    with open(os.path.join(ROOT, *name), encoding="utf-8") as f:
        return f.read()


def load_task():
    """Run the task file with empty stand-ins for the libraries it imports."""
    class Stub:
        GENERATIVE = "GENERATIVE"

        def __init__(self, *_, **fields):
            self.__dict__.update(fields)

    names = {"numpy": ["mean"], "lighteval": [], "lighteval.metrics": [], "lighteval.metrics.utils": [], "lighteval.models": [],
             "lighteval.tasks": [], "lighteval.metrics.metrics_sample": ["SampleLevelComputation"],
             "lighteval.metrics.utils.metric_utils": ["SampleLevelMetric"], "lighteval.models.model_output": ["ModelResponse"],
             "lighteval.tasks.lighteval_task": ["LightevalTaskConfig"], "lighteval.tasks.requests": ["Doc", "SamplingMethod"]}
    before = {n: sys.modules.get(n) for n in names}
    for n, members in names.items():
        sys.modules[n] = types.ModuleType(n)
        for m in members:
            setattr(sys.modules[n], m, Stub)
    space = {}
    try:
        exec(compile(read(TASK_FILE), TASK_FILE, "exec"), space)
    finally:
        for n, module in before.items():
            if module is None:
                del sys.modules[n]
            else:
                sys.modules[n] = module
    return space


class LightevalTask(unittest.TestCase):
    def setUp(self):
        self.task = load_task()

    def test_same_verdict_on_every_published_answer(self):
        items = {i["id"]: i for i in dpqa.load()}
        seen = 0
        for path in glob.glob(os.path.join(ROOT, "results", "raw", "**", "*.jsonl"), recursive=True):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    r = json.loads(line)
                    item, text = items[r["id"]], r.get("raw") or r.get("response") or r.get("text") or ""
                    self.assertEqual(self.task["is_correct"](item, text), bool(dpqa.correct(item, text)), (path, r["id"]))
                    seen += 1
        self.assertIn("all {:,} published raw answers".format(seen), re.sub(r"\s+", " ", read("README.md")))

    def test_readme_names_the_tasks_and_versions_that_work_together(self):
        names = [t.name for t in self.task["TASKS_TABLE"]]
        for page in (read("README.md"), read("hf", "README.md")):
            for name in names:
                self.assertIn(name + "|0", page)
            install = re.search(r"pip install (.*lighteval.*)", page)
            self.assertIsNotNone(install, "no install line for lighteval")
            tested = re.search(r"with lighteval (\d+\.\d+\.\d+)", re.sub(r"\s+", " ", page)).group(1)
            self.assertIn('"lighteval==%s"' % tested, install.group(1))
            for library in ("huggingface_hub", "transformers", "datasets", "xxhash"):
                self.assertRegex(install.group(1), '"%s[^"]*<' % library)


if __name__ == "__main__":
    unittest.main()
