import docx, re

doc = docx.Document(r'C:/Users/AS1707/.gemini/antigravity/brain/6c073d3f-86c7-497b-96a5-675f1a297b98/.user_uploaded/media_1793088684065_3f52d799.docx')
for i, p in enumerate(doc.paragraphs):
    if 'graphicData' in p._p.xml:
        m = re.search(r'r:embed="(rId\d+)"', p._p.xml)
        rid = m.group(1) if m else 'None'
        target = doc.part.rels[rid].target_ref if rid in doc.part.rels else 'Unknown'
        next_text = doc.paragraphs[i+1].text if i+1 < len(doc.paragraphs) else ''
        print(f"P{i}: rid={rid} -> {target} | next: {next_text[:70]}")
