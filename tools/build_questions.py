#!/usr/bin/env python3
"""Build data/questions.jsonl from the item list below.

Every item names the rule records of taza-ae/dubai-property-rules it rests on. The gold answer of each computed item is
checked here against the rules library (python/dubai_property_rules) when a copy of it is found, so a change in a rule
breaks the build instead of leaving a wrong gold answer behind.

    python3 tools/build_questions.py            # write data/questions.jsonl and data/questions.csv
    python3 tools/build_questions.py --check    # only verify
    python3 tools/build_questions.py --rules ../dubai-property-rules
"""
import argparse, csv, io, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_REPO = "https://github.com/taza-ae/dubai-property-rules"
CHECKED = "2026-12-13"

SRC = {
    "ecr30_2013": "https://dlp.dubai.gov.ae/Legislation%20Reference/2013/ECR%2030%20of%202013.html",
    "dld_sale": "https://dubailand.gov.ae/en/eservices/request-for-sale-registration",
    "dld_sale_mortgaged": "https://dubailand.gov.ae/en/eservices/registering-the-sale-of-a-mortgaged-property/",
    "dld_initial_sale": "https://dubailand.gov.ae/en/eservices/request-to-register-the-initial-sale/",
    "dld_mortgage": "https://dubailand.gov.ae/en/eservices/request-for-mortgage-registration/",
    "dld_ejari": "https://dubailand.gov.ae/en/eservices/registration-and-renewal-of-lease-application/",
    "dld_golden_visa": "https://web.archive.org/web/20261223071449/https://dubailand.gov.ae/en/eservices/request-for-golden-visa-investor/",
    "gdrfa_golden_visa": "https://gdrfad.gov.ae/en/node/13914",
    "cbuae_mortgage_regs": "https://rulebook.centralbank.ae/node/2850",
    "cbuae_mortgage_regs_v1": "https://rulebook.centralbank.ae/sites/default/files/en_net_file_store/CBUAE_EN_2850_VER1.pdf",
    "cbuae_fee_caps": "https://rulebook.centralbank.ae/node/4067",
    "decree43_2013": "https://dlp.dubai.gov.ae/Legislation%20Reference/2013/Decree%20No.%20(43)%20of%202013%20Determining%20Rent%20Increase%20for%20Real%20Property.html",
    "law33_2008": "https://dlp.dubai.gov.ae/Legislation%20Reference/2009/Law%20No.%20(33)%20of%202008%20Amending%20Law%20No.%20(26)%20of%202007.html",
}
RULE_FILE = {"dld": "purchase", "uae": "purchase", "cbuae": "mortgage", "rent": "rent", "ejari": "rent",
             "golden_visa": "golden_visa"}

ITEMS = []


def q(id_, topic, rules, src, art, en, ar, answer, kind="number", unit=None, tol=0, choices=None,
      valid_from=None, as_of=CHECKED, skill="recall", trap=None):
    ITEMS.append(dict(id=id_, topic=topic, rules=rules, src=src, art=art, en=en, ar=ar, answer=answer, kind=kind,
                      unit=unit, tol=tol, choices=choices, valid_from=valid_from, as_of=as_of, skill=skill, trap=trap))


# ---------------------------------------------------------------- purchase: DLD fees on a sale
P = "purchase_fees"
q("pf-01", P, ["dld.transfer_fee"], "ecr30_2013", "Schedule, item 1",
  "What percentage of the sale price is the Dubai Land Department fee for registering the sale of a completed property?",
  "ما النسبة المئوية من سعر البيع التي تمثلها رسوم دائرة الأراضي والأملاك في دبي لتسجيل بيع عقار جاهز؟",
  4, unit="percent", valid_from="2013-09-18")
q("pf-02", P, ["dld.transfer_fee"], "ecr30_2013", "Schedule, item 1",
  "A completed apartment in Dubai sells for AED 1,500,000. What is the Dubai Land Department sale registration (transfer) fee in AED, counted in full (seller's and buyer's shares together)?",
  "تم بيع شقة جاهزة في دبي بمبلغ 1,500,000 درهم. كم تبلغ رسوم تسجيل البيع (نقل الملكية) لدى دائرة الأراضي والأملاك بالدرهم، محسوبة كاملة (حصة البائع والمشتري معاً)؟",
  60000, unit="AED", valid_from="2013-09-18", skill="compute")
q("pf-03", P, ["dld.transfer_fee"], "ecr30_2013", "art. 3(1)",
  "Under the Dubai Land Department fee resolution, who pays the sale registration (transfer) fee when the contract says nothing about it?",
  "وفقاً لقرار رسوم دائرة الأراضي والأملاك في دبي، من يدفع رسوم تسجيل البيع (نقل الملكية) إذا لم ينص العقد على ذلك؟",
  "C", kind="choice", choices={
      "A": ["The buyer pays all of it", "يدفعها المشتري كاملة"],
      "B": ["The seller pays all of it", "يدفعها البائع كاملة"],
      "C": ["The seller and the buyer share it equally", "يتقاسمها البائع والمشتري بالتساوي"],
      "D": ["The developer pays it", "يدفعها المطور"]}, valid_from="2013-09-18")
q("pf-04", P, ["dld.transfer_fee"], "dld_sale", "Fees",
  "A completed villa in Dubai sells for AED 3,250,000 and the seller and buyer split the Dubai Land Department transfer fee as the DLD's service page shows it. How much does the buyer pay, in AED?",
  "تم بيع فيلا جاهزة في دبي بمبلغ 3,250,000 درهم، وتقاسم البائع والمشتري رسوم نقل الملكية لدى دائرة الأراضي والأملاك كما تظهر في صفحة الخدمة لدى الدائرة. كم يدفع المشتري بالدرهم؟",
  65000, unit="AED", valid_from="2013-09-18", skill="compute")
q("pf-05", P, ["dld.oqood_fee"], "dld_initial_sale", "Fees",
  "What percentage of the price is the Dubai Land Department fee for registering an off-plan sale in the interim register (Oqood)?",
  "ما النسبة المئوية من السعر التي تمثلها رسوم دائرة الأراضي والأملاك لتسجيل بيع عقار على الخارطة في السجل العقاري المبدئي (عقود)؟",
  4, unit="percent", valid_from="2013-09-18")
q("pf-06", P, ["dld.oqood_fee"], "dld_initial_sale", "Fees",
  "An off-plan apartment in Dubai is bought from the developer for AED 2,000,000. What is the full Oqood registration fee (the percentage fee only, both shares together) in AED?",
  "تم شراء شقة على الخارطة في دبي من المطور بمبلغ 2,000,000 درهم. كم تبلغ رسوم التسجيل في نظام «عقود» كاملة (الرسوم النسبية فقط، الحصتان معاً) بالدرهم؟",
  80000, unit="AED", valid_from="2013-09-18", skill="compute")
q("pf-07", P, ["dld.oqood_registration_deadline"], "dld_initial_sale", "Terms, item 3",
  "Within how many days of signing the sale and purchase agreement must an off-plan sale be registered in Oqood, according to the Dubai Land Department?",
  "خلال كم يوماً من توقيع عقد البيع والشراء يجب تسجيل بيع العقار على الخارطة في نظام عقود، وفقاً لدائرة الأراضي والأملاك في دبي؟",
  90, unit="days")
q("pf-08", P, ["dld.oqood_developer_fee"], "dld_initial_sale", "Fees",
  "What fee in AED does the Dubai Land Department charge a developer for registering an off-plan sale itself on the Oqood portal?",
  "ما الرسوم بالدرهم التي تفرضها دائرة الأراضي والأملاك على المطور عند تسجيله بيع عقار على الخارطة بنفسه عبر بوابة عقود؟",
  1000, unit="AED")
q("pf-09", P, ["dld.title_deed_fee"], "ecr30_2013", "Schedule, item 22",
  "What is the Dubai Land Department fee in AED for issuing a title deed?",
  "ما رسوم دائرة الأراضي والأملاك في دبي بالدرهم لإصدار سند ملكية؟",
  250, unit="AED", valid_from="2013-09-18")
q("pf-10", P, ["dld.map_fee"], "dld_sale", "Fees, Additional Fees",
  "What map fee in AED does the Dubai Land Department charge when registering the sale of an apartment?",
  "ما رسوم الخريطة بالدرهم التي تفرضها دائرة الأراضي والأملاك عند تسجيل بيع شقة؟",
  250, unit="AED")
q("pf-11", P, ["dld.map_fee"], "dld_sale", "Fees, Additional Fees",
  "What map fee in AED does the Dubai Land Department charge on the sale of a plot of land outside Dubai Municipality's area?",
  "ما رسوم الخريطة بالدرهم التي تفرضها دائرة الأراضي والأملاك عند بيع قطعة أرض خارج نطاق بلدية دبي؟",
  100, unit="AED")
q("pf-12", P, ["dld.knowledge_fee"], "dld_sale", "Fees",
  "What is the Dubai Land Department knowledge fee in AED, charged per procedure?",
  "كم تبلغ رسوم المعرفة لدى دائرة الأراضي والأملاك في دبي بالدرهم عن كل معاملة؟",
  10, unit="AED")
q("pf-13", P, ["dld.knowledge_fee", "dld.innovation_fee"], "dld_sale", "Fees",
  "Together, how much in AED are the Dubai Land Department knowledge fee and innovation fee on one sale registration?",
  "كم يبلغ مجموع رسوم المعرفة ورسوم الابتكار لدى دائرة الأراضي والأملاك بالدرهم على معاملة تسجيل بيع واحدة؟",
  20, unit="AED", skill="compute")
q("pf-14", P, ["dld.trustee_fee_sale"], "dld_sale", "Fees, Service Partner Fees",
  "What is the real estate registration trustee office fee in AED, before VAT, on the sale of a property in Dubai priced below AED 500,000?",
  "ما رسوم مكتب أمين التسجيل العقاري بالدرهم، قبل ضريبة القيمة المضافة، على بيع عقار في دبي يقل سعره عن 500,000 درهم؟",
  2000, unit="AED")
q("pf-15", P, ["dld.trustee_fee_sale"], "dld_sale", "Fees, Service Partner Fees",
  "What is the real estate registration trustee office fee in AED, before VAT, on the sale of a property in Dubai priced at AED 500,000 or more?",
  "ما رسوم مكتب أمين التسجيل العقاري بالدرهم، قبل ضريبة القيمة المضافة، على بيع عقار في دبي سعره 500,000 درهم أو أكثر؟",
  4000, unit="AED")
q("pf-16", P, ["dld.trustee_fee_sale", "uae.vat_rate"], "dld_sale_mortgaged", "Fees",
  "An apartment in Dubai sells for AED 1,200,000. What is the trustee office fee in AED including VAT?",
  "تم بيع شقة في دبي بمبلغ 1,200,000 درهم. كم تبلغ رسوم مكتب أمين التسجيل بالدرهم شاملة ضريبة القيمة المضافة؟",
  4200, unit="AED", skill="compute")
q("pf-17", P, ["uae.vat_rate"], "dld_sale_mortgaged", "Fees",
  "What VAT rate, in percent, is added to the trustee office (service partner) fees on a Dubai property registration?",
  "ما نسبة ضريبة القيمة المضافة بالمئة التي تضاف إلى رسوم مكتب أمين التسجيل (شريك الخدمة) عند تسجيل عقار في دبي؟",
  5, unit="percent")
q("pf-18", P, ["dld.transfer_fee", "dld.title_deed_fee", "dld.map_fee", "dld.knowledge_fee", "dld.innovation_fee",
               "dld.trustee_fee_sale", "uae.vat_rate"], "dld_sale", "Fees",
  "A completed apartment in Dubai is bought for AED 1,500,000 in cash. Add up the 4% transfer fee in full, the title deed fee, the map fee, the knowledge and innovation fees and the trustee office fee with VAT. What is the total in AED?",
  "تم شراء شقة جاهزة في دبي نقداً بمبلغ 1,500,000 درهم. اجمع رسوم نقل الملكية البالغة 4% كاملة، ورسوم سند الملكية، ورسوم الخريطة، ورسوم المعرفة والابتكار، ورسوم مكتب أمين التسجيل مع ضريبة القيمة المضافة. كم يبلغ المجموع بالدرهم؟",
  64720, unit="AED", skill="compute")
q("pf-19", P, ["dld.transfer_fee", "dld.title_deed_fee", "dld.map_fee", "dld.knowledge_fee", "dld.innovation_fee",
               "dld.trustee_fee_sale", "uae.vat_rate"], "dld_sale", "Fees",
  "A completed studio in Dubai is bought for AED 450,000 in cash. Add up the 4% transfer fee in full, the title deed fee, the map fee, the knowledge and innovation fees and the trustee office fee with VAT. What is the total in AED?",
  "تم شراء استوديو جاهز في دبي نقداً بمبلغ 450,000 درهم. اجمع رسوم نقل الملكية البالغة 4% كاملة، ورسوم سند الملكية، ورسوم الخريطة، ورسوم المعرفة والابتكار، ورسوم مكتب أمين التسجيل مع ضريبة القيمة المضافة. كم يبلغ المجموع بالدرهم؟",
  20620, unit="AED", skill="compute")
q("pf-20", P, ["dld.oqood_fee", "dld.knowledge_fee", "dld.innovation_fee"], "dld_initial_sale", "Fees",
  "An off-plan apartment is bought from a developer in Dubai for AED 2,000,000 in cash. Add up the 4% Oqood fee in full and the knowledge and innovation fees. What is the total in AED?",
  "تم شراء شقة على الخارطة من مطور في دبي نقداً بمبلغ 2,000,000 درهم. اجمع رسوم التسجيل في نظام «عقود» البالغة 4% كاملة ورسوم المعرفة والابتكار. كم يبلغ المجموع بالدرهم؟",
  80020, unit="AED", skill="compute")
q("pf-21", P, ["dld.transfer_fee"], "ecr30_2013", "Executive Council Resolution No. (30) of 2013",
  "In which year was the Dubai Executive Council resolution issued that sets the current Dubai Land Department fee schedule, including the 4% sale fee?",
  "في أي سنة صدر قرار المجلس التنفيذي لإمارة دبي الذي يحدد جدول رسوم دائرة الأراضي والأملاك الحالي، بما في ذلك رسوم البيع البالغة 4%؟",
  2013, unit="year", valid_from="2013-09-18")
q("pf-22", P, ["dld.transfer_fee"], "dld_sale", "Fees",
  "Is the Dubai Land Department transfer fee on the sale of a completed home calculated on the mortgage amount rather than the sale price?",
  "هل تُحسب رسوم نقل الملكية لدى دائرة الأراضي والأملاك عند بيع منزل جاهز على أساس مبلغ الرهن بدلاً من سعر البيع؟",
  "no", kind="yes_no")

# ---------------------------------------------------------------- purchase: mortgage registration
M = "mortgage_registration"
q("mr-01", M, ["dld.mortgage_registration_fee"], "ecr30_2013", "Schedule, item 10",
  "What percentage of the loan amount is the Dubai Land Department fee for registering a mortgage?",
  "ما النسبة المئوية من مبلغ القرض التي تمثلها رسوم دائرة الأراضي والأملاك في دبي لتسجيل الرهن؟",
  0.25, unit="percent", valid_from="2013-09-18")
q("mr-02", M, ["dld.mortgage_registration_fee"], "ecr30_2013", "Schedule, item 10",
  "A buyer in Dubai takes a home loan of AED 1,200,000. What is the Dubai Land Department mortgage registration fee in AED (the percentage fee only)?",
  "حصل مشترٍ في دبي على قرض سكني بمبلغ 1,200,000 درهم. كم تبلغ رسوم تسجيل الرهن لدى دائرة الأراضي والأملاك بالدرهم (الرسوم النسبية فقط)؟",
  3000, unit="AED", valid_from="2013-09-18", skill="compute")
q("mr-03", M, ["dld.mortgage_registration_fee"], "ecr30_2013", "Schedule, item 10",
  "A buyer in Dubai takes a home loan of AED 2,400,000. What is the Dubai Land Department mortgage registration fee in AED (the percentage fee only)?",
  "حصل مشترٍ في دبي على قرض سكني بمبلغ 2,400,000 درهم. كم تبلغ رسوم تسجيل الرهن لدى دائرة الأراضي والأملاك بالدرهم (الرسوم النسبية فقط)؟",
  6000, unit="AED", valid_from="2013-09-18", skill="compute")
q("mr-04", M, ["dld.trustee_fee_mortgage"], "dld_mortgage", "Fees, Service partners fees",
  "What is the trustee office fee in AED, before VAT, for registering a mortgage on a completed property in Dubai?",
  "ما رسوم مكتب أمين التسجيل بالدرهم، قبل ضريبة القيمة المضافة، لتسجيل رهن على عقار جاهز في دبي؟",
  4000, unit="AED")
q("mr-05", M, ["dld.trustee_fee_mortgage"], "dld_mortgage", "Fees, Service partners fees",
  "What is the trustee office fee in AED, before VAT, for registering a mortgage on an off-plan (Oqood) property in Dubai?",
  "ما رسوم مكتب أمين التسجيل بالدرهم، قبل ضريبة القيمة المضافة، لتسجيل رهن على عقار على الخارطة (عقود) في دبي؟",
  5000, unit="AED")
q("mr-06", M, ["dld.trustee_fee_mortgage"], "dld_sale_mortgaged", "Fees, Note",
  "According to the Dubai Land Department's page on selling a mortgaged property, when the buyer's new mortgage is registered on the same day as the sale, is the separate trustee office fee for the mortgage charged?",
  "وفقاً لصفحة دائرة الأراضي والأملاك الخاصة ببيع عقار مرهون، عند تسجيل الرهن الجديد للمشتري في نفس يوم تسجيل البيع، هل تُفرض رسوم مكتب أمين التسجيل المنفصلة الخاصة بالرهن؟",
  "no", kind="yes_no")
q("mr-07", M, ["dld.mortgage_release_fee"], "ecr30_2013", "Schedule, item 13",
  "Under Dubai Executive Council Resolution No. 30 of 2013, which sets the Dubai Land Department fees, what is the fee in AED for releasing (discharging) a mortgage?",
  "وفقاً لقرار المجلس التنفيذي لإمارة دبي رقم 30 لسنة 2013 الذي يحدد رسوم دائرة الأراضي والأملاك، ما رسوم فك (شطب) الرهن بالدرهم؟",
  1000, unit="AED", valid_from="2013-09-18")
q("mr-08", M, ["dld.transfer_fee", "dld.title_deed_fee", "dld.map_fee", "dld.knowledge_fee", "dld.innovation_fee",
               "dld.trustee_fee_sale", "uae.vat_rate", "dld.mortgage_registration_fee", "dld.trustee_fee_mortgage"],
  "dld_sale", "Fees",
  "A completed apartment in Dubai is bought for AED 1,500,000 with a loan of AED 1,200,000, and the mortgage is registered on the same day as the sale. Count the sale lines (4% transfer fee in full, title deed fee, map fee, knowledge and innovation fees, trustee office fee with VAT) and the mortgage lines (0.25% registration fee, a title deed fee, knowledge and innovation fees, no map fee, and the mortgage trustee fee if the DLD's same-day rule charges it). What is the total in AED?",
  "تم شراء شقة جاهزة في دبي بمبلغ 1,500,000 درهم بقرض قدره 1,200,000 درهم، وسُجّل الرهن في نفس يوم البيع. احسب بنود البيع (رسوم نقل الملكية 4% كاملة، رسوم سند الملكية، رسوم الخريطة، رسوم المعرفة والابتكار، رسوم مكتب أمين التسجيل مع الضريبة) وبنود الرهن (رسوم التسجيل 0.25%، رسوم سند ملكية، رسوم المعرفة والابتكار، دون رسوم خريطة، ورسوم أمين التسجيل للرهن إن فرضتها قاعدة اليوم نفسه لدى الدائرة). كم يبلغ المجموع بالدرهم؟",
  67990, unit="AED", skill="compute")

# ---------------------------------------------------------------- mortgage caps (CBUAE)
L = "mortgage_caps"
V2 = "2020-04-08"
q("lt-01", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations in force today, what is the maximum loan-to-value ratio, in percent, for an expatriate buying a first home worth less than AED 5 million?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي السارية اليوم، ما الحد الأقصى لنسبة القرض إلى القيمة بالمئة لوافد يشتري مسكنه الأول بقيمة تقل عن 5 ملايين درهم؟",
  80, unit="percent", valid_from=V2, trap="changed in 2020 (was 75%)")
q("lt-02", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations in force today, what is the maximum loan-to-value ratio, in percent, for an expatriate buying a first home worth more than AED 5 million?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي السارية اليوم، ما الحد الأقصى لنسبة القرض إلى القيمة بالمئة لوافد يشتري مسكنه الأول بقيمة تزيد على 5 ملايين درهم؟",
  70, unit="percent", valid_from=V2, trap="changed in 2020 (was 65%)")
q("lt-03", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations, what is the maximum loan-to-value ratio, in percent, for an expatriate buying a second home or an investment property?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، ما الحد الأقصى لنسبة القرض إلى القيمة بالمئة لوافد يشتري مسكناً ثانياً أو عقاراً استثمارياً؟",
  60, unit="percent", valid_from=V2)
q("lt-04", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations in force today, what is the maximum loan-to-value ratio, in percent, for a UAE national buying a first home worth up to AED 5 million?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي السارية اليوم، ما الحد الأقصى لنسبة القرض إلى القيمة بالمئة لمواطن إماراتي يشتري مسكنه الأول بقيمة تصل إلى 5 ملايين درهم؟",
  85, unit="percent", valid_from=V2, trap="changed in 2020 (was 80%)")
q("lt-05", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations in force today, what is the maximum loan-to-value ratio, in percent, for a UAE national buying a first home worth more than AED 5 million?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي السارية اليوم، ما الحد الأقصى لنسبة القرض إلى القيمة بالمئة لمواطن إماراتي يشتري مسكنه الأول بقيمة تزيد على 5 ملايين درهم؟",
  75, unit="percent", valid_from=V2, trap="changed in 2020 (was 70%)")
q("lt-06", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations, what is the maximum loan-to-value ratio, in percent, for a UAE national buying a second home or an investment property?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، ما الحد الأقصى لنسبة القرض إلى القيمة بالمئة لمواطن إماراتي يشتري مسكناً ثانياً أو عقاراً استثمارياً؟",
  65, unit="percent", valid_from=V2)
q("lt-07", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations, what is the maximum loan-to-value ratio, in percent, on an off-plan property, for any buyer?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، ما الحد الأقصى لنسبة القرض إلى القيمة بالمئة على عقار على الخارطة، لأي مشترٍ؟",
  50, unit="percent", valid_from=V2)
q("lt-08", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "An expatriate buys a first home in Dubai for AED 1,500,000, and the bank values it at the same amount. What is the largest loan in AED the UAE Central Bank loan-to-value cap allows?",
  "يشتري وافد مسكنه الأول في دبي بمبلغ 1,500,000 درهم، ويقيّمه البنك بالمبلغ نفسه. ما أكبر قرض بالدرهم يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي؟",
  1200000, unit="AED", valid_from=V2, skill="compute")
q("lt-09", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "An expatriate buys a first home in Dubai for AED 3,000,000, valued by the bank at the same amount, with the largest loan the UAE Central Bank loan-to-value cap allows. What is the smallest down payment in AED?",
  "يشتري وافد مسكنه الأول في دبي بمبلغ 3,000,000 درهم، ويقيّمه البنك بالمبلغ نفسه، بأكبر قرض يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي. ما أقل دفعة أولى بالدرهم؟",
  600000, unit="AED", valid_from=V2, skill="compute")
q("lt-10", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "A UAE national buys a first home in Dubai for AED 4,000,000, and the bank values it at the same amount. What is the largest loan in AED the UAE Central Bank loan-to-value cap allows?",
  "يشتري مواطن إماراتي مسكنه الأول في دبي بمبلغ 4,000,000 درهم، ويقيّمه البنك بالمبلغ نفسه. ما أكبر قرض بالدرهم يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي؟",
  3400000, unit="AED", valid_from=V2, skill="compute")
q("lt-11", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "An expatriate who already owns a home buys a second, investment apartment in Dubai for AED 2,000,000, and the bank values it at the same amount. What is the largest loan in AED the UAE Central Bank loan-to-value cap allows?",
  "وافد يملك مسكناً بالفعل يشتري شقة ثانية استثمارية في دبي بمبلغ 2,000,000 درهم، ويقيّمه البنك بالمبلغ نفسه. ما أكبر قرض بالدرهم يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي؟",
  1200000, unit="AED", valid_from=V2, skill="compute")
q("lt-12", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "An expatriate buys an off-plan apartment in Dubai for AED 1,800,000, and the bank values it at the same amount. What is the largest loan in AED the UAE Central Bank loan-to-value cap allows?",
  "يشتري وافد شقة على الخارطة في دبي بمبلغ 1,800,000 درهم، ويقيّمه البنك بالمبلغ نفسه. ما أكبر قرض بالدرهم يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي؟",
  900000, unit="AED", valid_from=V2, skill="compute")
q("lt-13", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "An expatriate buys a first home in Dubai for AED 6,000,000, and the bank values it at the same amount. What is the largest loan in AED the UAE Central Bank loan-to-value cap allows?",
  "يشتري وافد مسكنه الأول في دبي بمبلغ 6,000,000 درهم، ويقيّمه البنك بالمبلغ نفسه. ما أكبر قرض بالدرهم يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي؟",
  4200000, unit="AED", valid_from=V2, skill="compute")
q("lt-14", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "A UAE national buys a first home in Dubai for AED 6,000,000, and the bank values it at the same amount. What is the largest loan in AED the UAE Central Bank loan-to-value cap allows?",
  "يشتري مواطن إماراتي مسكنه الأول في دبي بمبلغ 6,000,000 درهم، ويقيّمه البنك بالمبلغ نفسه. ما أكبر قرض بالدرهم يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي؟",
  4500000, unit="AED", valid_from=V2, skill="compute")
q("lt-15", L, ["cbuae.ltv", "dld.transfer_fee"], "cbuae_mortgage_regs", "Article (3), 2; ECR 30/2013 Schedule, item 1",
  "An expatriate buys a completed first home in Dubai for AED 2,000,000, valued by the bank at the same amount, with the largest loan the UAE Central Bank loan-to-value cap allows, and pays the 4% Dubai Land Department transfer fee in full. How much cash in AED does the buyer need for the down payment and the transfer fee together?",
  "يشتري وافد مسكنه الأول الجاهز في دبي بمبلغ 2,000,000 درهم، ويقيّمه البنك بالمبلغ نفسه، بأكبر قرض يسمح به الحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي، ويدفع رسوم نقل الملكية البالغة 4% كاملة. كم يحتاج المشتري نقداً بالدرهم للدفعة الأولى ورسوم نقل الملكية معاً؟",
  480000, unit="AED", valid_from=V2, skill="compute")
q("lt-16", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "In which year did the UAE Central Bank raise the maximum loan-to-value ratios for first homes by five percentage points?",
  "في أي سنة رفع مصرف الإمارات العربية المتحدة المركزي الحد الأقصى لنسبة القرض إلى القيمة للمسكن الأول بخمس نقاط مئوية؟",
  2020, unit="year", valid_from=V2, trap="history of the rule")
q("lt-17", L, ["cbuae.ltv"], "cbuae_mortgage_regs_v1", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations as first issued at the end of 2013, what was the maximum loan-to-value ratio, in percent, for an expatriate buying a first home worth less than AED 5 million?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي كما صدرت أول مرة في نهاية 2013، ما كان الحد الأقصى لنسبة القرض إلى القيمة بالمئة لوافد يشتري مسكنه الأول بقيمة تقل عن 5 ملايين درهم؟",
  75, unit="percent", valid_from="2013-12-28", as_of="2019-01-01", trap="past version of the rule")
q("lt-18", L, ["cbuae.ltv"], "cbuae_mortgage_regs_v1", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations as first issued at the end of 2013, what was the maximum loan-to-value ratio, in percent, for a UAE national buying a first home worth up to AED 5 million?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي كما صدرت أول مرة في نهاية 2013، ما كان الحد الأقصى لنسبة القرض إلى القيمة بالمئة لمواطن إماراتي يشتري مسكنه الأول بقيمة تصل إلى 5 ملايين درهم؟",
  80, unit="percent", valid_from="2013-12-28", as_of="2019-01-01", trap="past version of the rule")
q("lt-19", L, ["cbuae.ltv"], "cbuae_mortgage_regs_v1", "Article (3), 2",
  "In January 2019, under the UAE Central Bank loan-to-value caps then in force, what was the largest loan in AED for an expatriate buying a first home in Dubai for AED 1,500,000, valued by the bank at the same amount?",
  "في يناير 2019، ووفقاً للحد الأقصى لنسبة القرض إلى القيمة لدى مصرف الإمارات المركزي الساري آنذاك، ما كان أكبر قرض بالدرهم لوافد يشتري مسكنه الأول في دبي بمبلغ 1,500,000 درهم، ويقيّمه البنك بالمبلغ نفسه؟",
  1125000, unit="AED", valid_from="2013-12-28", as_of="2019-01-01", skill="compute", trap="past version of the rule")
q("lt-20", L, ["cbuae.ltv"], "cbuae_mortgage_regs", "Article (3), 2",
  "Under the UAE Central Bank mortgage regulations in force today, which statement about an expatriate buying a first home worth less than AED 5 million is correct?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي السارية اليوم، أي عبارة صحيحة بشأن وافد يشتري مسكنه الأول بقيمة تقل عن 5 ملايين درهم؟",
  "B", kind="choice", choices={
      "A": ["The bank may lend at most 75% of the value", "يمكن للبنك أن يقرض 75% من القيمة كحد أقصى"],
      "B": ["The bank may lend at most 80% of the value", "يمكن للبنك أن يقرض 80% من القيمة كحد أقصى"],
      "C": ["The bank may lend at most 85% of the value", "يمكن للبنك أن يقرض 85% من القيمة كحد أقصى"],
      "D": ["There is no cap; each bank decides", "لا يوجد حد أقصى؛ كل بنك يقرر"]},
  valid_from=V2, trap="changed in 2020 (was 75%)")

T = "mortgage_limits"
q("ml-01", T, ["cbuae.tenor_max"], "cbuae_mortgage_regs", "Article (3), 3",
  "Under the UAE Central Bank mortgage regulations, what is the maximum term of a home loan, in years?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، ما الحد الأقصى لمدة القرض السكني بالسنوات؟",
  25, unit="years", valid_from="2013-12-28")
q("ml-02", T, ["cbuae.dbr_max"], "cbuae_mortgage_regs", "Article (3), 1",
  "Under the UAE Central Bank regulations, what is the maximum debt burden ratio, in percent of gross salary and regular income, for a borrower taking a home loan?",
  "وفقاً لأنظمة مصرف الإمارات العربية المتحدة المركزي، ما الحد الأقصى لنسبة عبء الدين بالمئة من إجمالي الراتب والدخل المنتظم لمقترض يحصل على قرض سكني؟",
  50, unit="percent", valid_from="2013-12-28")
q("ml-03", T, ["cbuae.dbr_stress_test"], "cbuae_mortgage_regs", "Article (3), 1",
  "When a UAE bank stress-tests a home loan borrower's debt burden ratio under the Central Bank mortgage regulations, by how much above the current rate on the loan must it test?",
  "عندما يُجري بنك في الإمارات اختبار تحمّل لنسبة عبء الدين لمقترض قرض سكني وفقاً لأنظمة المصرف المركزي، بكم يجب أن يزيد سعر الفائدة في الاختبار عن سعر الفائدة الحالي للقرض؟",
  "B", kind="choice", choices={
      "A": ["0.5 to 1 percentage point", "من 0.5 إلى 1 نقطة مئوية"],
      "B": ["2 to 4 percentage points", "من 2 إلى 4 نقاط مئوية"],
      "C": ["5 to 6 percentage points", "من 5 إلى 6 نقاط مئوية"],
      "D": ["No stress test is required", "لا يُشترط أي اختبار تحمّل"]}, valid_from="2013-12-28")
q("ml-04", T, ["cbuae.income_multiple_max"], "cbuae_mortgage_regs", "Article (3), 4",
  "Under the UAE Central Bank mortgage regulations, at most how many times a borrower's annual income may a home loan to an expatriate be?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، كم ضعفاً من الدخل السنوي للمقترض يمكن أن يبلغ القرض السكني لوافد كحد أقصى؟",
  7, unit="times annual income", valid_from="2013-12-28")
q("ml-05", T, ["cbuae.income_multiple_max"], "cbuae_mortgage_regs", "Article (3), 4",
  "Under the UAE Central Bank mortgage regulations, at most how many times a borrower's annual income may a home loan to a UAE national be?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، كم ضعفاً من الدخل السنوي للمقترض يمكن أن يبلغ القرض السكني لمواطن إماراتي كحد أقصى؟",
  8, unit="times annual income", valid_from="2013-12-28")
q("ml-06", T, ["cbuae.income_multiple_max"], "cbuae_mortgage_regs", "Article (3), 4",
  "An expatriate earns AED 300,000 a year. Taking only the UAE Central Bank income-multiple cap into account, what is the largest home loan in AED?",
  "يكسب وافد 300,000 درهم سنوياً. مع مراعاة الحد الأقصى لمضاعف الدخل لدى مصرف الإمارات المركزي فقط، ما أكبر قرض سكني بالدرهم؟",
  2100000, unit="AED", valid_from="2013-12-28", skill="compute")
q("ml-07", T, ["cbuae.interest_only_max"], "cbuae_mortgage_regs", "Article (3), 6",
  "Under the UAE Central Bank mortgage regulations, for at most how many years from the first drawdown may an investment property loan be interest-only (no repayment of principal)?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، لكم سنة كحد أقصى من أول سحب يمكن أن يكون قرض العقار الاستثماري بفائدة فقط (دون سداد أصل الدين)؟",
  5, unit="years", valid_from="2013-12-28")
q("ml-08", T, ["cbuae.down_payment_source"], "cbuae_mortgage_regs", "Article (2), 4",
  "Under the UAE Central Bank mortgage regulations, should the down payment on a home loan come from the borrower's own resources?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، هل يجب أن تأتي الدفعة الأولى للقرض السكني من موارد المقترض الذاتية؟",
  "yes", kind="yes_no", valid_from="2013-12-28")
q("ml-09", T, ["cbuae.dbr_max"], "cbuae_mortgage_regs", "Article (3), 1",
  "Under the UAE Central Bank mortgage regulations, when a loan is for an investment property, at least how many months' rent must be deducted from the income used to work out the debt burden ratio?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي، عندما يكون القرض لعقار استثماري، كم شهراً من الإيجار على الأقل يجب خصمها من الدخل المستخدم في حساب نسبة عبء الدين؟",
  2, unit="months", valid_from="2013-12-28")
q("ml-10", T, ["cbuae.max_age_at_last_payment"], "cbuae_mortgage_regs", "Article (3), 3",
  "Under the UAE Central Bank mortgage regulations in force today, does the Central Bank itself fix a maximum age of 65 at the last repayment for an employed expatriate borrower?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي السارية اليوم، هل يحدد المصرف المركزي نفسه سن 65 عاماً كحد أقصى عند آخر قسط لمقترض وافد موظف؟",
  "no", kind="yes_no", valid_from=V2, trap="changed in 2020 (was a fixed 65)")
q("ml-11", T, ["cbuae.max_age_at_last_payment"], "cbuae_mortgage_regs_v1", "Article (3), 3",
  "Under the UAE Central Bank mortgage regulations as first issued at the end of 2013, what was the maximum age, in years, at the last repayment for an employed expatriate borrower?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي كما صدرت أول مرة في نهاية 2013، ما كان الحد الأقصى للعمر بالسنوات عند آخر قسط لمقترض وافد موظف؟",
  65, unit="years", valid_from="2013-12-28", as_of="2019-01-01", trap="past version of the rule")
q("ml-12", T, ["cbuae.max_age_at_last_payment"], "cbuae_mortgage_regs_v1", "Article (3), 3",
  "Under the UAE Central Bank mortgage regulations as first issued at the end of 2013, what was the maximum age, in years, at the last repayment for a UAE national borrower?",
  "وفقاً لأنظمة القروض العقارية لدى مصرف الإمارات العربية المتحدة المركزي كما صدرت أول مرة في نهاية 2013، ما كان الحد الأقصى للعمر بالسنوات عند آخر قسط لمقترض مواطن إماراتي؟",
  70, unit="years", valid_from="2013-12-28", as_of="2019-01-01", trap="past version of the rule")
q("ml-13", T, ["cbuae.tenor_max"], "cbuae_mortgage_regs", "Article (3), 3",
  "Can a UAE bank give a 30-year home loan under the Central Bank mortgage regulations?",
  "هل يمكن لبنك في الإمارات منح قرض سكني لمدة 30 عاماً وفقاً لأنظمة القروض العقارية لدى المصرف المركزي؟",
  "no", kind="yes_no", valid_from="2013-12-28")

F = "home_loan_fees"
q("hf-01", F, ["cbuae.early_settlement_fee_cap"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "What is the maximum early settlement fee on a UAE home loan, in percent of the outstanding balance?",
  "ما الحد الأقصى لرسوم السداد المبكر للقرض السكني في الإمارات بالمئة من الرصيد المستحق؟",
  1, unit="percent", valid_from="2019-10-08")
q("hf-02", F, ["cbuae.early_settlement_fee_cap"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "What is the maximum early settlement fee on a UAE home loan in AED, whatever the balance?",
  "ما الحد الأقصى لرسوم السداد المبكر للقرض السكني في الإمارات بالدرهم، مهما كان الرصيد؟",
  10000, unit="AED", valid_from="2019-10-08")
q("hf-03", F, ["cbuae.early_settlement_fee_cap"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "A borrower settles a UAE home loan early with AED 600,000 outstanding. What is the most the bank may charge as an early settlement fee, in AED?",
  "يسدد مقترض قرضاً سكنياً في الإمارات مبكراً والرصيد المستحق 600,000 درهم. ما أقصى ما يمكن للبنك تحصيله كرسوم سداد مبكر بالدرهم؟",
  6000, unit="AED", valid_from="2019-10-08", skill="compute")
q("hf-04", F, ["cbuae.early_settlement_fee_cap"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "A borrower settles a UAE home loan early with AED 1,500,000 outstanding. What is the most the bank may charge as an early settlement fee, in AED?",
  "يسدد مقترض قرضاً سكنياً في الإمارات مبكراً والرصيد المستحق 1,500,000 درهم. ما أقصى ما يمكن للبنك تحصيله كرسوم سداد مبكر بالدرهم؟",
  10000, unit="AED", valid_from="2019-10-08", skill="compute")
q("hf-05", F, ["cbuae.home_loan_fee_caps"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "Under the UAE Central Bank caps on retail fees, what is the most a bank may charge, in AED, for a late payment on a home loan?",
  "وفقاً للحدود القصوى لرسوم الخدمات المصرفية للأفراد لدى مصرف الإمارات المركزي، ما أقصى ما يمكن للبنك تحصيله بالدرهم مقابل التأخر في سداد قسط قرض سكني؟",
  700, unit="AED", valid_from="2019-10-08")
q("hf-06", F, ["cbuae.home_loan_fee_caps"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "Under the UAE Central Bank caps on retail fees, what is the most a bank may charge, in AED, for a liability letter on a home loan?",
  "وفقاً للحدود القصوى لرسوم الخدمات المصرفية للأفراد لدى مصرف الإمارات المركزي، ما أقصى ما يمكن للبنك تحصيله بالدرهم مقابل خطاب المديونية لقرض سكني؟",
  85, unit="AED", valid_from="2019-10-08")
q("hf-07", F, ["cbuae.home_loan_fee_caps"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "Under the UAE Central Bank caps on retail fees, what is the most a bank may charge, in AED, for a no-objection certificate (NOC) on a home loan?",
  "وفقاً للحدود القصوى لرسوم الخدمات المصرفية للأفراد لدى مصرف الإمارات المركزي، ما أقصى ما يمكن للبنك تحصيله بالدرهم مقابل شهادة عدم ممانعة لقرض سكني؟",
  150, unit="AED", valid_from="2019-10-08")
q("hf-08", F, ["cbuae.home_loan_fee_caps"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "Under the UAE Central Bank caps on retail fees, what is the most a bank may charge, in AED, for a clearance letter on a home loan?",
  "وفقاً للحدود القصوى لرسوم الخدمات المصرفية للأفراد لدى مصرف الإمارات المركزي، ما أقصى ما يمكن للبنك تحصيله بالدرهم مقابل خطاب براءة الذمة لقرض سكني؟",
  95, unit="AED", valid_from="2019-10-08")
q("hf-09", F, ["cbuae.home_loan_fee_caps"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "Under the UAE Central Bank caps on retail fees, what is the most a bank may charge, in AED, as the administration fee for a property swap (moving a home loan to another property)?",
  "وفقاً للحدود القصوى لرسوم الخدمات المصرفية للأفراد لدى مصرف الإمارات المركزي، ما أقصى ما يمكن للبنك تحصيله بالدرهم كرسوم إدارية لاستبدال العقار (نقل القرض السكني إلى عقار آخر)؟",
  1320, unit="AED", valid_from="2019-10-08")
q("hf-10", F, ["cbuae.early_settlement_fee_cap"], "cbuae_fee_caps", "Appendix 2, Home Loans",
  "May a UAE bank charge a 3% early settlement fee on a home loan with AED 200,000 outstanding?",
  "هل يجوز لبنك في الإمارات فرض رسوم سداد مبكر بنسبة 3% على قرض سكني رصيده المستحق 200,000 درهم؟",
  "no", kind="yes_no", valid_from="2019-10-08")

# ---------------------------------------------------------------- rent
R = "rent_increase"
D43 = "2013-12-18"
q("ri-01", R, ["rent.increase_cap"], "decree43_2013", "Article (1)",
  "Under Dubai Decree No. 43 of 2013, what is the maximum rent increase at renewal, in percent, when the current rent is up to 10% below the average rent of similar units in the DLD rental index?",
  "وفقاً لمرسوم دبي رقم 43 لسنة 2013، ما الحد الأقصى لزيادة الإيجار عند التجديد بالمئة إذا كان الإيجار الحالي أقل بنسبة تصل إلى 10% من متوسط إيجار الوحدات المماثلة في مؤشر الإيجارات لدى دائرة الأراضي والأملاك؟",
  0, unit="percent", valid_from=D43)
q("ri-02", R, ["rent.increase_cap"], "decree43_2013", "Article (1)",
  "Under Dubai Decree No. 43 of 2013, what is the maximum rent increase at renewal, in percent, when the current rent is 11% to 20% below the index average for similar units?",
  "وفقاً لمرسوم دبي رقم 43 لسنة 2013، ما الحد الأقصى لزيادة الإيجار عند التجديد بالمئة إذا كان الإيجار الحالي أقل بنسبة من 11% إلى 20% من متوسط المؤشر للوحدات المماثلة؟",
  5, unit="percent", valid_from=D43)
q("ri-03", R, ["rent.increase_cap"], "decree43_2013", "Article (1)",
  "Under Dubai Decree No. 43 of 2013, what is the maximum rent increase at renewal, in percent, when the current rent is 21% to 30% below the index average for similar units?",
  "وفقاً لمرسوم دبي رقم 43 لسنة 2013، ما الحد الأقصى لزيادة الإيجار عند التجديد بالمئة إذا كان الإيجار الحالي أقل بنسبة من 21% إلى 30% من متوسط المؤشر للوحدات المماثلة؟",
  10, unit="percent", valid_from=D43)
q("ri-04", R, ["rent.increase_cap"], "decree43_2013", "Article (1)",
  "Under Dubai Decree No. 43 of 2013, what is the maximum rent increase at renewal, in percent, when the current rent is 31% to 40% below the index average for similar units?",
  "وفقاً لمرسوم دبي رقم 43 لسنة 2013، ما الحد الأقصى لزيادة الإيجار عند التجديد بالمئة إذا كان الإيجار الحالي أقل بنسبة من 31% إلى 40% من متوسط المؤشر للوحدات المماثلة؟",
  15, unit="percent", valid_from=D43)
q("ri-05", R, ["rent.increase_cap"], "decree43_2013", "Article (1)",
  "Under Dubai Decree No. 43 of 2013, what is the maximum rent increase at renewal, in percent, when the current rent is more than 40% below the index average for similar units?",
  "وفقاً لمرسوم دبي رقم 43 لسنة 2013، ما الحد الأقصى لزيادة الإيجار عند التجديد بالمئة إذا كان الإيجار الحالي أقل بأكثر من 40% من متوسط المؤشر للوحدات المماثلة؟",
  20, unit="percent", valid_from=D43)
q("ri-06", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 85,000 a year. The DLD rental index average for similar units is AED 100,000. What is the highest yearly rent in AED the landlord may ask at renewal?",
  "شقة في دبي مؤجرة بمبلغ 85,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 100,000 درهم. ما أعلى إيجار سنوي بالدرهم يمكن للمالك طلبه عند التجديد؟",
  89250, unit="AED", valid_from=D43, skill="compute")
q("ri-07", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 95,000 a year. The DLD rental index average for similar units is AED 100,000. What is the maximum rent increase at renewal, in percent?",
  "شقة في دبي مؤجرة بمبلغ 95,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 100,000 درهم. ما الحد الأقصى لزيادة الإيجار عند التجديد بالمئة؟",
  0, unit="percent", valid_from=D43, skill="compute")
q("ri-08", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai villa is let for AED 70,000 a year. The DLD rental index average for similar units is AED 100,000. What is the highest yearly rent in AED the landlord may ask at renewal?",
  "فيلا في دبي مؤجرة بمبلغ 70,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 100,000 درهم. ما أعلى إيجار سنوي بالدرهم يمكن للمالك طلبه عند التجديد؟",
  77000, unit="AED", valid_from=D43, skill="compute")
q("ri-09", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 50,000 a year. The DLD rental index average for similar units is AED 100,000. What is the highest yearly rent in AED the landlord may ask at renewal?",
  "شقة في دبي مؤجرة بمبلغ 50,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 100,000 درهم. ما أعلى إيجار سنوي بالدرهم يمكن للمالك طلبه عند التجديد؟",
  60000, unit="AED", valid_from=D43, skill="compute")
q("ri-10", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 104,500 a year. The DLD rental index average for similar units is AED 110,000. May the landlord raise the rent at renewal?",
  "شقة في دبي مؤجرة بمبلغ 104,500 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 110,000 درهم. هل يجوز للمالك رفع الإيجار عند التجديد؟",
  "no", kind="yes_no", valid_from=D43, skill="compute")
q("ri-11", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 64,000 a year. The DLD rental index average for similar units is AED 80,000. What is the highest yearly rent in AED the landlord may ask at renewal?",
  "شقة في دبي مؤجرة بمبلغ 64,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 80,000 درهم. ما أعلى إيجار سنوي بالدرهم يمكن للمالك طلبه عند التجديد؟",
  67200, unit="AED", valid_from=D43, skill="compute")
q("ri-12", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 60,000 a year. The DLD rental index average for similar units is AED 100,000. What is the highest yearly rent in AED the landlord may ask at renewal?",
  "شقة في دبي مؤجرة بمبلغ 60,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 100,000 درهم. ما أعلى إيجار سنوي بالدرهم يمكن للمالك طلبه عند التجديد؟",
  69000, unit="AED", valid_from=D43, skill="compute")
q("ri-13", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 92,000 a year. The DLD rental index average for similar units is AED 100,000. May the landlord raise the rent by 5% at renewal?",
  "شقة في دبي مؤجرة بمبلغ 92,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 100,000 درهم. هل يجوز للمالك رفع الإيجار بنسبة 5% عند التجديد؟",
  "no", kind="yes_no", valid_from=D43, skill="compute")
q("ri-14", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "A Dubai apartment is let for AED 150,000 a year. The DLD rental index average for similar units is AED 200,000. What is the maximum rent increase at renewal, in percent?",
  "شقة في دبي مؤجرة بمبلغ 150,000 درهم سنوياً. متوسط مؤشر الإيجارات لدى دائرة الأراضي والأملاك للوحدات المماثلة 200,000 درهم. ما الحد الأقصى لزيادة الإيجار عند التجديد بالمئة؟",
  10, unit="percent", valid_from=D43, skill="compute")
q("ri-15", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "Under Dubai Decree No. 43 of 2013, the permitted rent increase at renewal is a percentage of what?",
  "وفقاً لمرسوم دبي رقم 43 لسنة 2013، تُحسب زيادة الإيجار المسموح بها عند التجديد كنسبة مئوية من ماذا؟",
  "A", kind="choice", choices={
      "A": ["The current rent", "الإيجار الحالي"],
      "B": ["The index average rent", "متوسط إيجار المؤشر"],
      "C": ["The property's market value", "القيمة السوقية للعقار"],
      "D": ["The service charges", "رسوم الخدمات"]}, valid_from=D43)
q("ri-16", R, ["rent.increase_cap"], "decree43_2013", "Decree No. (43) of 2013",
  "Dubai's rent increase bands of 0, 5, 10, 15 and 20% were set by a decree of 2013. What is the number of that decree?",
  "حُددت شرائح زيادة الإيجار في دبي (0 و5 و10 و15 و20%) بمرسوم صدر عام 2013. ما رقم هذا المرسوم؟",
  43, unit="decree number", valid_from=D43)
q("ri-17", R, ["rent.increase_cap"], "decree43_2013", "Articles (1) to (4)",
  "Under Dubai Decree No. 43 of 2013, where does the average rent of similar units, used to set the maximum increase, come from?",
  "وفقاً لمرسوم دبي رقم 43 لسنة 2013، من أين يُؤخذ متوسط إيجار الوحدات المماثلة المستخدم لتحديد الحد الأقصى للزيادة؟",
  "B", kind="choice", choices={
      "A": ["The landlord's own valuation", "التقييم الخاص بالمالك"],
      "B": ["The rental index of the Dubai Land Department (RERA)", "مؤشر الإيجارات لدى دائرة الأراضي والأملاك (مؤسسة التنظيم العقاري)"],
      "C": ["The average of listings on property portals", "متوسط الإعلانات على المواقع العقارية"],
      "D": ["The UAE consumer price index", "مؤشر أسعار المستهلك في الإمارات"]}, valid_from=D43)

N = "tenancy_notice"
L33 = "2008-12-01"
q("tn-01", N, ["rent.change_notice"], "law33_2008", "art. 14 of Law 26/2007 as amended",
  "Under Dubai's tenancy law, how many days before a lease expires must a landlord notify the tenant of a change to the lease terms, such as a rent increase, when the lease says nothing else about notice?",
  "وفقاً لقانون الإيجارات في دبي، قبل كم يوماً من انتهاء عقد الإيجار يجب على المالك إخطار المستأجر بأي تعديل على شروط العقد، مثل زيادة الإيجار، إذا لم ينص العقد على غير ذلك بشأن الإخطار؟",
  90, unit="days", valid_from=L33)
q("tn-02", N, ["rent.eviction_notice"], "law33_2008", "art. 25(2) of Law 26/2007 as amended",
  "Under Dubai's tenancy law, how many months' notice must a landlord give to evict a tenant at the end of the lease, for example to sell the property or to live in it?",
  "وفقاً لقانون الإيجارات في دبي، كم شهراً من الإخطار يجب أن يمنحه المالك لإخلاء المستأجر عند انتهاء العقد، مثلاً لبيع العقار أو للسكن فيه؟",
  12, unit="months", valid_from=L33)
q("tn-03", N, ["rent.eviction_notice"], "law33_2008", "art. 25(2) of Law 26/2007 as amended",
  "Under Dubai's tenancy law, how must the 12-month eviction notice at the end of a lease be served?",
  "وفقاً لقانون الإيجارات في دبي، كيف يجب أن يُبلَّغ إخطار الإخلاء البالغ 12 شهراً عند انتهاء العقد؟",
  "B", kind="choice", choices={
      "A": ["By email or a text message", "بالبريد الإلكتروني أو برسالة نصية"],
      "B": ["Through a notary public or by registered mail", "عن طريق الكاتب العدل أو بالبريد المسجل"],
      "C": ["Verbally, in front of a witness", "شفهياً أمام شاهد"],
      "D": ["Through a notice on the Ejari system only", "عبر إشعار في نظام إيجاري فقط"]}, valid_from=L33)
q("tn-04", N, ["rent.eviction_notice"], "law33_2008", "art. 26 of Law 26/2007 as amended",
  "Under Dubai's tenancy law, after a landlord evicts a tenant to use a residential home himself, for at least how many years may he not let it to someone else?",
  "وفقاً لقانون الإيجارات في دبي، بعد أن يُخلي المالك المستأجر لاستخدام المسكن بنفسه، لمدة كم سنة على الأقل لا يجوز له تأجيره لشخص آخر؟",
  2, unit="years", valid_from=L33)
q("tn-05", N, ["rent.eviction_notice"], "law33_2008", "art. 26 of Law 26/2007 as amended",
  "Under Dubai's tenancy law, after a landlord evicts a tenant to use a non-residential property himself, for at least how many years may he not let it to someone else?",
  "وفقاً لقانون الإيجارات في دبي، بعد أن يُخلي المالك المستأجر لاستخدام عقار غير سكني بنفسه، لمدة كم سنة على الأقل لا يجوز له تأجيره لشخص آخر؟",
  3, unit="years", valid_from=L33)
q("tn-06", N, ["rent.change_notice"], "law33_2008", "art. 14 of Law 26/2007 as amended",
  "A Dubai landlord tells the tenant 60 days before the lease expires that the rent will go up at renewal. The lease says nothing else about notice. Is that notice long enough under the tenancy law?",
  "أبلغ مالك في دبي المستأجر قبل 60 يوماً من انتهاء العقد بأن الإيجار سيرتفع عند التجديد. لا ينص العقد على غير ذلك بشأن الإخطار. هل هذا الإخطار كافٍ وفقاً لقانون الإيجارات؟",
  "no", kind="yes_no", valid_from=L33)
q("tn-07", N, ["rent.eviction_notice"], "law33_2008", "Law No. (33) of 2008",
  "Dubai's tenancy law, Law No. 26 of 2007, was amended by a law of 2008 that set the 12-month eviction notice. What is the number of that amending law?",
  "عُدّل قانون الإيجارات في دبي، القانون رقم 26 لسنة 2007، بقانون صدر عام 2008 حدّد مهلة إخطار الإخلاء بـ12 شهراً. ما رقم هذا القانون المعدِّل؟",
  33, unit="law number", valid_from=L33)
q("tn-08", N, ["rent.eviction_notice"], "law33_2008", "art. 25(2) of Law 26/2007 as amended",
  "A Dubai landlord wants to sell the property and asks the tenant to leave at the end of the lease, giving 3 months' notice by registered mail. Is that enough notice under the tenancy law?",
  "يريد مالك في دبي بيع العقار ويطلب من المستأجر المغادرة عند انتهاء العقد، مع إخطار مدته 3 أشهر بالبريد المسجل. هل هذا الإخطار كافٍ وفقاً لقانون الإيجارات؟",
  "no", kind="yes_no", valid_from=L33)

E = "ejari"
q("ej-01", E, ["ejari.registration_fee"], "dld_ejari", "Fees",
  "What is the total fee in AED for registering a tenancy contract in Ejari online, as the Dubai Land Department lists it?",
  "ما إجمالي رسوم تسجيل عقد الإيجار في نظام إيجاري عبر الإنترنت بالدرهم، كما تذكرها دائرة الأراضي والأملاك في دبي؟",
  177.75, unit="AED", tol=0.01)
q("ej-02", E, ["ejari.registration_fee"], "dld_ejari", "Fees",
  "What is the total fee in AED for registering a tenancy contract in Ejari at a real estate services trustee centre, as the Dubai Land Department lists it?",
  "ما إجمالي رسوم تسجيل عقد الإيجار في نظام إيجاري لدى أحد مراكز أمناء الخدمات العقارية بالدرهم، كما تذكرها دائرة الأراضي والأملاك في دبي؟",
  220, unit="AED", tol=0.25)
q("ej-03", E, ["ejari.registration_fee"], "dld_ejari", "Fees",
  "Within the Ejari fee, what is the Dubai Land Department registration fee itself in AED (without knowledge, innovation, service partner fees and VAT)?",
  "ضمن رسوم إيجاري، كم تبلغ رسوم التسجيل لدى دائرة الأراضي والأملاك نفسها بالدرهم (دون رسوم المعرفة والابتكار وشريك الخدمة وضريبة القيمة المضافة)؟",
  100, unit="AED")
q("ej-04", E, ["ejari.registration_fee"], "dld_ejari", "Fees",
  "Is the Ejari registration fee for a tenancy contract in Dubai a percentage of the yearly rent?",
  "هل رسوم تسجيل عقد الإيجار في نظام إيجاري في دبي نسبة مئوية من الإيجار السنوي؟",
  "no", kind="yes_no")
q("ej-05", E, ["ejari.registration_fee"], "dld_ejari", "Fees",
  "When registering a tenancy contract in Ejari online, what is the service partner fee in AED before VAT?",
  "عند تسجيل عقد إيجار في نظام إيجاري عبر الإنترنت، كم تبلغ رسوم شريك الخدمة بالدرهم قبل ضريبة القيمة المضافة؟",
  55, unit="AED")

G = "golden_visa"
q("gv-01", G, ["golden_visa.property_threshold"], "dld_golden_visa", "description and Terms",
  "What is the minimum property value in AED for a real estate investor's Golden Visa through the Dubai Land Department?",
  "ما الحد الأدنى لقيمة العقار بالدرهم للحصول على الإقامة الذهبية للمستثمر العقاري عبر دائرة الأراضي والأملاك في دبي؟",
  2000000, unit="AED")
q("gv-02", G, ["golden_visa.validity"], "dld_golden_visa", "description",
  "According to the Dubai Land Department and GDRFA Dubai, for how many years is the real estate investor's Golden Visa issued?",
  "وفقاً لدائرة الأراضي والأملاك والإدارة العامة للإقامة وشؤون الأجانب في دبي، لكم سنة تصدر الإقامة الذهبية للمستثمر العقاري؟",
  10, unit="years")
q("gv-03", G, ["golden_visa.property_threshold"], "gdrfa_golden_visa", "Real Estate Investment",
  "Can a property that is still mortgaged to a bank count towards a real estate investor's Golden Visa in Dubai?",
  "هل يمكن احتساب عقار لا يزال مرهوناً لدى بنك ضمن متطلبات الإقامة الذهبية للمستثمر العقاري في دبي؟",
  "yes", kind="yes_no")
q("gv-04", G, ["golden_visa.property_threshold"], "gdrfa_golden_visa", "Real Estate Investment",
  "An investor owns two apartments in Dubai in his own name, worth AED 1,200,000 and AED 900,000. Does he reach the property value needed for the real estate investor's Golden Visa?",
  "يملك مستثمر شقتين في دبي باسمه، قيمتهما 1,200,000 درهم و900,000 درهم. هل يبلغ قيمة العقار المطلوبة للإقامة الذهبية للمستثمر العقاري؟",
  "yes", kind="yes_no", skill="compute")
q("gv-05", G, ["golden_visa.property_threshold"], "gdrfa_golden_visa", "Real Estate Investment",
  "Two people jointly own, half each, an apartment in Dubai worth AED 3,000,000. Does either of them qualify on this property alone for the real estate investor's Golden Visa?",
  "شخصان يملكان مناصفة شقة في دبي قيمتها 3,000,000 درهم. هل يستحق أي منهما الإقامة الذهبية للمستثمر العقاري بناءً على هذا العقار وحده؟",
  "no", kind="yes_no", skill="compute")
q("gv-06", G, ["golden_visa.property_threshold"], "gdrfa_golden_visa", "Real Estate Investment",
  "Two people jointly own, half each, a villa in Dubai worth AED 4,200,000. Does each of them qualify on this property alone for the real estate investor's Golden Visa?",
  "شخصان يملكان مناصفة فيلا في دبي قيمتها 4,200,000 درهم. هل يستحق كل منهما الإقامة الذهبية للمستثمر العقاري بناءً على هذا العقار وحده؟",
  "yes", kind="yes_no", skill="compute")
q("gv-07", G, ["golden_visa.property_threshold"], "dld_golden_visa", "description and Terms",
  "An investor owns one apartment in Dubai bought for AED 1,950,000. Under the Dubai Land Department's terms, which look at the purchase value, does it meet the property value needed for the real estate investor's Golden Visa?",
  "يملك مستثمر شقة واحدة في دبي اشتراها بمبلغ 1,950,000 درهم. وفقاً لشروط دائرة الأراضي والأملاك التي تعتمد قيمة الشراء، هل تستوفي قيمة العقار المطلوبة للإقامة الذهبية للمستثمر العقاري؟",
  "no", kind="yes_no", skill="compute")
q("gv-08", G, ["golden_visa.property_threshold"], "dld_golden_visa", "Terms",
  "According to the Dubai Land Department, must the applicant for the real estate investor's Golden Visa be inside the UAE when applying?",
  "وفقاً لدائرة الأراضي والأملاك في دبي، هل يجب أن يكون المتقدم للإقامة الذهبية للمستثمر العقاري داخل الدولة عند التقديم؟",
  "yes", kind="yes_no")
q("gv-09", G, ["golden_visa.fees"], "dld_golden_visa", "Fees",
  "What is the total fee in AED the Dubai Land Department lists for the investor's own 10-year Golden Visa (medical examination, Emirates ID, residency permit, DLD and administrative fees)?",
  "ما إجمالي الرسوم بالدرهم التي تذكرها دائرة الأراضي والأملاك في دبي للإقامة الذهبية للمستثمر نفسه لمدة 10 سنوات (الفحص الطبي، الهوية الإماراتية، تصريح الإقامة، رسوم الدائرة والرسوم الإدارية)؟",
  9884.75, unit="AED", tol=0.01)
q("gv-10", G, ["golden_visa.fees"], "dld_golden_visa", "Fees",
  "Within the fees for the real estate investor's Golden Visa, what is the Dubai Land Department's own fee in AED?",
  "ضمن رسوم الإقامة الذهبية للمستثمر العقاري، كم تبلغ رسوم دائرة الأراضي والأملاك نفسها بالدرهم؟",
  4020, unit="AED")
q("gv-11", G, ["golden_visa.property_threshold"], "gdrfa_golden_visa", "Real Estate Investment",
  "According to GDRFA Dubai, is a lien placed on the property for the life of a real estate investor's Golden Visa?",
  "وفقاً للإدارة العامة للإقامة وشؤون الأجانب في دبي، هل يُوضع حجز (قيد) على العقار طوال مدة الإقامة الذهبية للمستثمر العقاري؟",
  "yes", kind="yes_no")
q("gv-12", G, ["golden_visa.property_threshold"], "dld_golden_visa", "description and Terms",
  "Is a property value of AED 5 million needed for a real estate investor's Golden Visa in Dubai today?",
  "هل يلزم أن تبلغ قيمة العقار 5 ملايين درهم للحصول على الإقامة الذهبية للمستثمر العقاري في دبي اليوم؟",
  "no", kind="yes_no")
q("gv-13", G, ["golden_visa.fees"], "dld_golden_visa", "Fees",
  "What fee in AED does the Dubai Land Department list for the medical examination in the real estate investor's Golden Visa application?",
  "ما الرسوم بالدرهم التي تذكرها دائرة الأراضي والأملاك في دبي للفحص الطبي ضمن طلب الإقامة الذهبية للمستثمر العقاري؟",
  700, unit="AED")


# ---------------------------------------------------------------- checks against the rules library
def check_with_library(rules_dir):
    sys.path.insert(0, os.path.join(rules_dir, "python"))
    import dubai_property_rules as d
    on = CHECKED
    pc = lambda *a, **k: d.purchase_costs(*a, on=on, **k)["total"]
    ml = lambda *a, **k: d.max_loan(*a, on=k.pop("on", on), **k)
    mr = lambda c, i: d.max_rent_increase(c, i, on=on)
    gv = lambda *a, **k: d.golden_visa_eligible(*a, on=on, **k)["eligible"]
    yn = lambda b: "yes" if b else "no"
    expect = {
        "pf-02": 1_500_000 * d.rule("dld.transfer_fee", on)["value"],
        "pf-04": 3_250_000 * d.rule("dld.transfer_fee", on)["value"] / 2,
        "pf-06": 2_000_000 * d.rule("dld.oqood_fee", on)["value"],
        "pf-18": pc(1_500_000), "pf-19": pc(450_000), "pf-20": pc(2_000_000, off_plan=True),
        "mr-02": 1_200_000 * d.rule("dld.mortgage_registration_fee", on)["value"],
        "mr-03": 2_400_000 * d.rule("dld.mortgage_registration_fee", on)["value"],
        "mr-08": pc(1_500_000, loan=1_200_000),
        "lt-08": ml(1_500_000)["max_loan"], "lt-09": ml(3_000_000)["min_down_payment"],
        "lt-10": ml(4_000_000, buyer="uae_national")["max_loan"],
        "lt-11": ml(2_000_000, first_home=False)["max_loan"], "lt-12": ml(1_800_000, off_plan=True)["max_loan"],
        "lt-13": ml(6_000_000)["max_loan"], "lt-14": ml(6_000_000, buyer="uae_national")["max_loan"],
        "lt-15": ml(2_000_000)["min_down_payment"] + 2_000_000 * 0.04,
        "lt-19": ml(1_500_000, on="2019-01-01")["max_loan"],
        "hf-03": d.early_settlement_fee(600_000, on=on), "hf-04": d.early_settlement_fee(1_500_000, on=on),
        "hf-10": yn(200_000 * 0.03 <= d.early_settlement_fee(200_000, on=on)),
        "ri-06": mr(85_000, 100_000)["max_new_rent"], "ri-07": mr(95_000, 100_000)["max_increase_pct"],
        "ri-08": mr(70_000, 100_000)["max_new_rent"], "ri-09": mr(50_000, 100_000)["max_new_rent"],
        "ri-10": yn(mr(104_500, 110_000)["max_increase_pct"] > 0), "ri-11": mr(64_000, 80_000)["max_new_rent"],
        "ri-12": mr(60_000, 100_000)["max_new_rent"], "ri-13": yn(mr(92_000, 100_000)["max_increase_pct"] >= 5),
        "ri-14": mr(150_000, 200_000)["max_increase_pct"],
        "ej-01": d.ejari_fee("online", on=on), "ej-02": d.ejari_fee("trustee_centre", on=on),
        "gv-01": d.rule("golden_visa.property_threshold", on)["value"],
        "gv-04": yn(gv(2_100_000)), "gv-05": yn(gv(3_000_000, own_share_value=1_500_000)),
        "gv-06": yn(gv(4_200_000, own_share_value=2_100_000)), "gv-07": yn(gv(1_950_000)),
        "gv-09": d.rule("golden_visa.fees", on)["value"]["total"],
        "gv-10": d.rule("golden_visa.fees", on)["value"]["dld_fee"],
        "gv-13": d.rule("golden_visa.fees", on)["value"]["medical_examination"],
        "ej-03": d.rule("ejari.registration_fee", on)["value"]["online"]["registration"],
        "ej-05": d.rule("ejari.registration_fee", on)["value"]["online"]["service_partner"],
        "hf-05": d.rule("cbuae.home_loan_fee_caps", on)["value"]["late_payment_max"],
        "hf-06": d.rule("cbuae.home_loan_fee_caps", on)["value"]["liability_letter"],
        "hf-07": d.rule("cbuae.home_loan_fee_caps", on)["value"]["noc"],
        "hf-08": d.rule("cbuae.home_loan_fee_caps", on)["value"]["clearance_letter"],
        "hf-09": d.rule("cbuae.home_loan_fee_caps", on)["value"]["property_swap_admin_max"],
        "ml-01": d.rule("cbuae.tenor_max", on)["value"],
        "ml-04": d.rule("cbuae.income_multiple_max", on)["value"]["expatriate"],
        "ml-05": d.rule("cbuae.income_multiple_max", on)["value"]["uae_national"],
        "ml-06": 300_000 * d.rule("cbuae.income_multiple_max", on)["value"]["expatriate"],
        "ml-07": d.rule("cbuae.interest_only_max", on)["value"],
        "pf-07": d.rule("dld.oqood_registration_deadline", on)["value"],
        "pf-08": d.rule("dld.oqood_developer_fee", on)["value"],
        "pf-09": d.rule("dld.title_deed_fee", on)["value"],
        "pf-10": d.rule("dld.map_fee", on)["value"]["apartment_or_villa"],
        "pf-11": d.rule("dld.map_fee", on)["value"]["land_outside_dm"],
        "pf-14": d.rule("dld.trustee_fee_sale", on)["value"][0]["fee"],
        "pf-15": d.rule("dld.trustee_fee_sale", on)["value"][1]["fee"],
        "mr-04": d.rule("dld.trustee_fee_mortgage", on)["value"]["completed"],
        "mr-05": d.rule("dld.trustee_fee_mortgage", on)["value"]["off_plan"],
        "mr-07": d.rule("dld.mortgage_release_fee", on)["value"],
        "tn-01": d.rule("rent.change_notice", on)["value"], "tn-02": d.rule("rent.eviction_notice", on)["value"],
    }
    known = set(d.rule(r, on)["id"] for it in ITEMS for r in it["rules"]
                if not (it["as_of"] < "2020-04-08" and r == "cbuae.ltv"))
    bad = []
    for it in ITEMS:
        if it["id"] in expect:
            e = expect[it["id"]]
            ok = (abs(float(e) - float(it["answer"])) <= max(it["tol"], 0.005)) if it["kind"] == "number" else e == it["answer"]
            if not ok:
                bad.append((it["id"], it["answer"], e))
    return bad, len(expect), len(known)


def rule_url(rid):
    return f"{RULES_REPO}/blob/main/rules/{RULE_FILE[rid.split('.')[0]]}.json"


def fmt(v):
    """Answers are strings so that one column has one type: '60000', '0.25', 'yes', 'C'."""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v)


def records():
    out = []
    for it in ITEMS:
        rec = {
            "id": it["id"], "topic": it["topic"],
            "question_en": it["en"], "question_ar": it["ar"],
            "answer_type": it["kind"], "answer": fmt(it["answer"]),
            "choices_en": {k: v[0] for k, v in it["choices"].items()} if it["choices"] else None,
            "choices_ar": {k: v[1] for k, v in it["choices"].items()} if it["choices"] else None,
            "unit": it["unit"], "tolerance": float(it["tol"]),
            "skill": it["skill"], "stale_rule_trap": it["trap"],
            "rule_ids": it["rules"], "rule_url": rule_url(it["rules"][0]),
            "source_url": SRC[it["src"]], "source_article": it["art"],
            "valid_from": it["valid_from"], "as_of": it["as_of"],
        }
        out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--rules", default=None, help="path to a checkout of dubai-property-rules")
    a = ap.parse_args()
    ids = [it["id"] for it in ITEMS]
    assert len(ids) == len(set(ids)), "duplicate ids"
    for it in ITEMS:
        assert it["src"] in SRC, it["id"]
        assert it["kind"] in ("number", "yes_no", "choice"), it["id"]
        if it["kind"] == "choice":
            assert it["answer"] in it["choices"], it["id"]
        for r in it["rules"]:
            assert r.split(".")[0] in RULE_FILE, (it["id"], r)
    rules_dir = a.rules or next((p for p in [os.path.join(HERE, "..", "dubai-property-rules"),
                                             os.path.join(HERE, "dubai-property-rules")]
                                 if os.path.isdir(os.path.join(p, "python"))), None)
    if rules_dir:
        bad, n, nrules = check_with_library(rules_dir)
        if bad:
            for b in bad:
                print("MISMATCH", *b)
            sys.exit(1)
        print(f"{n} gold answers checked against the rules library; {nrules} rule records referenced, all found")
    else:
        print("rules library not found: gold answers not re-checked")
    recs = records()
    body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs)
    p = os.path.join(HERE, "data", "questions.jsonl")
    if a.check:
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != body:
            sys.exit("data/questions.jsonl is out of date: run tools/build_questions.py")
        print("data/questions.jsonl is up to date")
        return
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    if not os.path.exists(p) or open(p, encoding="utf-8").read() != body:
        open(p, "w", encoding="utf-8").write(body)
    buf = io.StringIO()
    cols = ["id", "topic", "question_en", "question_ar", "answer_type", "answer", "choices_en", "choices_ar", "unit",
            "tolerance", "skill", "stale_rule_trap", "rule_ids", "rule_url", "source_url", "source_article",
            "valid_from", "as_of"]
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    for r in recs:
        w.writerow([json.dumps(r[c], ensure_ascii=False) if isinstance(r[c], (dict, list)) else ("" if r[c] is None else r[c]) for c in cols])
    p2 = os.path.join(HERE, "data", "questions.csv")
    if not os.path.exists(p2) or open(p2, encoding="utf-8").read() != buf.getvalue():
        open(p2, "w", encoding="utf-8").write(buf.getvalue())
    from collections import Counter
    print(len(recs), "items;", dict(Counter(r["topic"] for r in recs)), dict(Counter(r["answer_type"] for r in recs)),
          "traps:", sum(1 for r in recs if r["stale_rule_trap"]))


if __name__ == "__main__":
    main()
