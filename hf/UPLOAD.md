# Uploading to Hugging Face

1. Create the dataset repository `taza-ae/dubai-property-qa` (public, licence CC BY 4.0) under the Taza account.
2. Upload two files, keeping their paths:
   - `hf/README.md` → `README.md` (the dataset card)
   - `data/questions.jsonl` → `data/questions.jsonl`
3. Check the dataset viewer shows 116 rows in the `test` split.

If the account or organisation name is not `taza-ae`, change `taza-ae/dubai-property-qa` in `hf/README.md`,
`integrations/lm_eval/dubai_property_qa/*.yaml` and `integrations/lighteval/dubai_property_qa.py`.
