from pdf_reader import extract_text_from_pdf

pdf_path = "sample_resume.pdf"

text = extract_text_from_pdf(pdf_path)

print("\n--- EXTRACTED RESUME TEXT ---\n")
print(text)