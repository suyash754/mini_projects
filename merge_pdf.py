from PyPDF2 import PdfReader, PdfWriter
import os

# -------- CONFIG --------
input_folder = "input_pdfs"   # folder containing PDFs
output_pdf = "merged_output.pdf"
# ------------------------

writer = PdfWriter()

for file in sorted(os.listdir(input_folder)):
    if file.endswith(".pdf"):
        file_path = os.path.join(input_folder, file)
        reader = PdfReader(file_path)

        print(f"Processing: {file} | Pages: {len(reader.pages)}")

        # Add all pages
        for page in reader.pages:
            writer.add_page(page)

        # If odd page count → add blank page
        if len(reader.pages) % 2 != 0:
            print("  → Odd pages detected, adding blank page")
            writer.add_blank_page(
                width=reader.pages[0].mediabox.width,
                height=reader.pages[0].mediabox.height
            )

# Write final merged PDF
with open(output_pdf, "wb") as f:
    writer.write(f)

print("\n✅ PDFs merged successfully with blank pages added where needed.")

