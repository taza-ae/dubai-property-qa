"""lighteval community task for dubai-property-qa (https://github.com/taza-ae/dubai-property-qa).

Two tasks, English and Arabic, each 116 generative questions scored by exact match with the item's tolerance.

    lighteval endpoint litellm "model_name=openai/gpt-4o-mini" \
        "community|dubai_property_qa_en|0|0,community|dubai_property_qa_ar|0|0" \
        --custom-tasks integrations/lighteval/dubai_property_qa.py

Written against the lighteval 0.10+ task API (Doc, LightevalTaskConfig, SampleLevelMetric); older releases are
handled below. Source: Taza (https://taza.ae), dubai-property-qa, CC BY 4.0. Code MIT.
"""
import dataclasses
import importlib.util
import os

import numpy as np
from lighteval.tasks.lighteval_task import LightevalTaskConfig
from lighteval.tasks.requests import Doc

_spec = importlib.util.spec_from_file_location("dpqa_common", os.path.join(os.path.dirname(__file__), "dpqa_common.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)

HF_REPO = "taza-ae/dubai-property-qa"


def _prompt(lang):
    def fn(line, task_name: str = None):
        return Doc(task_name=task_name, query=c.SYSTEM[lang] + "\n\n" + c.prompt(line, lang) + "\n",
                   choices=[line["answer"]], gold_index=0, specific={"item": dict(line)})
    return fn


def _text(x):
    if isinstance(x, str):
        return x
    for attr in ("final_text", "text"):  # ModelResponse in lighteval 0.10+
        v = getattr(x, attr, None)
        if v:
            return v[0] if isinstance(v, (list, tuple)) else v
    if isinstance(x, (list, tuple)) and x:
        return _text(x[0])
    return ""


def _score(*args, **kwargs):
    doc = kwargs.get("doc") or kwargs.get("formatted_doc")
    resp = kwargs.get("model_response") or kwargs.get("predictions")
    for a in args:
        if isinstance(a, Doc):
            doc = doc or a
        elif resp is None:
            resp = a
    return 1.0 if c.correct(doc.specific["item"], _text(resp)) else 0.0


try:  # lighteval 0.10+
    from lighteval.metrics.utils.metric_utils import SampleLevelMetric
    from lighteval.tasks.requests import SamplingMethod
    METRIC = SampleLevelMetric(metric_name="dpqa_acc", higher_is_better=True, category=SamplingMethod.GENERATIVE,
                               sample_level_fn=_score, corpus_level_fn=np.mean)
except ImportError:  # older releases
    from lighteval.metrics.utils.metric_utils import MetricCategory, MetricUseCase, SampleLevelMetric
    METRIC = SampleLevelMetric(metric_name="dpqa_acc", higher_is_better=True, category=MetricCategory.GENERATIVE,
                               use_case=MetricUseCase.ACCURACY, sample_level_fn=_score, corpus_level_fn=np.mean)

_FIELDS = {f.name for f in dataclasses.fields(LightevalTaskConfig)}


def _config(lang):
    kw = dict(name=f"dubai_property_qa_{lang}", prompt_function=_prompt(lang), hf_repo=HF_REPO, hf_subset="default",
              hf_avail_splits=["test"], evaluation_splits=["test"], few_shots_split=None, few_shots_select=None,
              generation_size=1024, metrics=[METRIC], stop_sequence=[], version=0, suite=["community"])
    return LightevalTaskConfig(**{k: v for k, v in kw.items() if k in _FIELDS})


TASKS_TABLE = [_config("en"), _config("ar")]
