import docx

doc = docx.Document('BTech_Project_Report_AR_Interior.docx')

pbs = 0
for p in doc.paragraphs:
    for r in p.runs:
        if 'w:type="page"' in r._r.xml or '<w:br w:type="page"/>' in r._r.xml:
            pbs += 1

print(f"Total Paragraphs: {len(doc.paragraphs)}")
print(f"Total Tables: {len(doc.tables)}")
print(f"Explicit Page Breaks: {pbs}")

# Let's count words per chapter
current_section = "Front Matter"
words_per_sec = {}
words_per_sec[current_section] = 0

for p in doc.paragraphs:
    text = p.text.strip()
    if text.startswith("CHAPTER") or text == "REFERENCES" or text == "ACKNOWLEDGEMENT":
        current_section = text
        words_per_sec[current_section] = 0
    words_per_sec[current_section] += len(text.split())

for t in doc.tables:
    t_words = sum(len(c.text.split()) for r in t.rows for c in r.cells)
    words_per_sec[current_section] = words_per_sec.get(current_section, 0) + t_words

for sec, w in words_per_sec.items():
    print(f"  {sec}: {w} words")

total_w = sum(words_per_sec.values())
print(f"\nTotal Words across entire report: {total_w}")
