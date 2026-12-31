"""Lab 6: discharge note PDF to Markdown, then to structured JSON."""

from carecompanion.config import OUTPUT_DIR
from carecompanion.documents import NOTES_DIR, extract_summary, pdf_to_markdown

pdf = NOTES_DIR / "discharge_maria_rivera.pdf"
markdown_path = pdf_to_markdown(pdf)
print(f"Markdown saved to {markdown_path}")

summary = extract_summary(markdown_path.read_text(encoding="utf-8"))
json_path = OUTPUT_DIR / f"{pdf.stem}.json"
json_path.write_text(summary.model_dump_json(indent=2), encoding="utf-8")
print(summary.model_dump_json(indent=2))
print(f"JSON saved to {json_path}")
