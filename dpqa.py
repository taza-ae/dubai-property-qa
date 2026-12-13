"""Shared helpers for dubai-property-qa: load the items, build prompts, read and score answers. Standard library only."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "questions.jsonl")

SYSTEM = {
    "en": ("You answer questions about property rules in Dubai, United Arab Emirates. Unless the question names another "
           "date, answer for the rules in force in December 2026. You may reason briefly. End with one last line in exactly "
           "this form: Answer: <value>. For a number, give the number only, with no units and no thousands separators "
           "(for example 1250000 or 0.5). For a yes/no question, write Yes or No. For a multiple-choice question, write "
           "the letter only."),
    "ar": ("أنت تجيب عن أسئلة حول القواعد العقارية في دبي، الإمارات العربية المتحدة. ما لم يذكر السؤال تاريخاً آخر، أجب "
           "وفق القواعد السارية في ديسمبر 2026. يمكنك التفكير بإيجاز. اختم بسطر أخير بهذا الشكل تماماً: Answer: <القيمة>. "
           "للعدد اكتب الرقم فقط بالأرقام اللاتينية، دون وحدات ودون فواصل الآلاف (مثلاً 1250000 أو 0.5). لسؤال نعم/لا اكتب "
           "Yes أو No. لسؤال الاختيار من متعدد اكتب الحرف فقط."),
}


def load(path=DATA):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def prompt(item, lang):
    text = item["question_" + lang]
    choices = item.get("choices_" + lang)
    if choices:
        text += "\n" + "\n".join(f"{k}) {v}" for k, v in sorted(choices.items()))
    return text


_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬", "01234567890123456789.,")
_ANSWER = re.compile(r"(?:answer|الإجابة|الاجابة|الجواب)\s*[:：]\s*(.+)", re.I)
_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def extract(text):
    """The text after the last 'Answer:' line, or the last non-empty line if there is none."""
    if not text:
        return ""
    text = text.translate(_AR_DIGITS)
    hits = _ANSWER.findall(text)
    if hits:
        return hits[-1].strip()
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    return lines[-1] if lines else ""


def parse(raw, answer_type):
    s = extract(raw).replace("**", "").replace("`", "").strip()
    if answer_type == "number":
        t = s.replace(",", "").replace(" ", "").replace(" ", "")
        m = _NUM.search(t)
        if not m:
            return None
        v = float(m.group())
        rest = t[m.end():].lower()
        if rest.startswith(("million", "mn", "m", "مليون")) and v < 1000:
            v *= 1_000_000
        elif rest.startswith(("thousand", "k", "ألف", "الف")) and v < 1_000_000:
            v *= 1_000
        return v
    low = s.lower()
    if answer_type == "yes_no":
        if re.match(r"^(yes|نعم)\b", low):
            return "yes"
        if re.match(r"^(no|لا)\b", low):
            return "no"
        return None
    if answer_type == "choice":
        m = re.match(r"^\(?([abcd])\b", low) or re.match(r"^\(?([أبجد])", s)
        if not m:
            return None
        return {"أ": "A", "ب": "B", "ج": "C", "د": "D"}.get(m.group(1), m.group(1).upper())
    raise ValueError(answer_type)


def correct(item, raw):
    """True if the model's answer matches the gold answer (numbers within the item's tolerance)."""
    p = parse(raw, item["answer_type"])
    if p is None:
        return False
    if item["answer_type"] != "number":
        return p == item["answer"]
    gold, tol = float(item["answer"]), float(item.get("tolerance") or 0)
    if abs(p - gold) <= tol + 1e-9:
        return True
    # a percentage written as a fraction (0.8 for 80%) is accepted
    return item.get("unit") == "percent" and abs(p * 100 - gold) <= tol + 1e-9
