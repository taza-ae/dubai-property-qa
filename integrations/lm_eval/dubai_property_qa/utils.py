"""lm-evaluation-harness hooks for dubai-property-qa."""
try:
    from . import dpqa_common as c
except ImportError:  # loaded by path
    import importlib.util, os
    _s = importlib.util.spec_from_file_location("dpqa_common", os.path.join(os.path.dirname(__file__), "dpqa_common.py"))
    c = importlib.util.module_from_spec(_s); _s.loader.exec_module(c)


def doc_to_text_en(doc):
    return c.SYSTEM["en"] + "\n\n" + c.prompt(doc, "en") + "\n"


def doc_to_text_ar(doc):
    return c.SYSTEM["ar"] + "\n\n" + c.prompt(doc, "ar") + "\n"


def process_results(doc, results):
    return {"acc": 1.0 if c.correct(doc, results[0]) else 0.0}
