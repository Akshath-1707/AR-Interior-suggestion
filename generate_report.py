# -*- coding: utf-8 -*-
"""
Generator script for B.Tech Project Report
College: Jawaharlal Nehru Engineering College, MGM University, Chhatrapati Sambhajinagar
Department: Computer Science & Engineering
Academic Year: 2026-2027
Candidates:
  - Ritesh Thombare (2206012)
  - Om Jadhav (2206017)
  - Akshath Gumte (2206038)
Project Title:
  SMART INTERIOR DESIGN AND FURNITURE SUGGESTION SYSTEM USING AUGMENTED REALITY
Guide:
  Mr. Sheshnarayan Rameshwar Ghungrad
"""

import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def apply_section_dimensions(section):
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.0)

def build_report():
    doc = Document()

    # Base Normal Style setup
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(3.5)
    normal_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Helper functions for adding styled paragraphs
    def add_p(text, bold=False, italic=False, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=3.5, space_before=0, line_spacing=1.5):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.line_spacing = line_spacing
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.name = 'Times New Roman'
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.5
        r_bullet = p.add_run("•  ")
        r_bullet.bold = True
        r_bullet.font.name = 'Times New Roman'
        r_bullet.font.size = Pt(12)
        if bold_prefix:
            r_pre = p.add_run(bold_prefix + ": ")
            r_pre.bold = True
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
        r_txt = p.add_run(text)
        r_txt.font.name = 'Times New Roman'
        r_txt.font.size = Pt(12)
        return p

    def add_callout(text, title=None):
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table.cell(0, 0)
        cell.width = Inches(5.8)
        set_cell_background(cell, "F8FAFC")
        set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="none"/>
                <w:left w:val="single" w:sz="24" w:space="0" w:color="0F172A"/>
                <w:bottom w:val="none"/>
                <w:right w:val="none"/>
            </w:tcBorders>
        ''')
        tcPr.append(borders)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.3
        if title:
            r_title = p.add_run(title + "\n")
            r_title.bold = True
            r_title.font.name = 'Times New Roman'
            r_title.font.size = Pt(11)
        r_txt = p.add_run(text)
        r_txt.italic = True
        r_txt.font.name = 'Times New Roman'
        r_txt.font.size = Pt(11)
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def add_table_caption(doc, caption):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.keep_with_next = True
        run = p.add_run(caption)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        return p

    def add_figure_image(doc, img_path, caption, width=5.5):
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(10)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.keep_with_next = True
            run_img = p_img.add_run()
            run_img.add_picture(img_path, width=Inches(width))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(3)
        p_cap.paragraph_format.space_after = Pt(12)
        p_cap.paragraph_format.line_spacing = 1.5
        p_cap.paragraph_format.keep_with_next = False
        run_cap = p_cap.add_run(caption)
        run_cap.bold = True
        run_cap.font.name = 'Times New Roman'
        run_cap.font.size = Pt(11)

    def add_screenshot_placeholder(doc, screen_num, screen_title, description, figure_caption):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        cell.width = Inches(5.8)
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=260, bottom=260, left=180, right=180)
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="12" w:space="0" w:color="475569"/>
                <w:left w:val="single" w:sz="12" w:space="0" w:color="475569"/>
                <w:bottom w:val="single" w:sz="12" w:space="0" w:color="475569"/>
                <w:right w:val="single" w:sz="12" w:space="0" w:color="475569"/>
            </w:tcBorders>
        ''')
        tcPr.append(borders)

        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(4)

        r1 = p.add_run(f"[ SCREENSHOT PLACEHOLDER: Output Screen {screen_num} – {screen_title} ]\n")
        r1.bold = True
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(12)
        r1.font.color.rgb = RGBColor(15, 23, 42)

        r2 = p.add_run("(Insert high-resolution project camera screenshot here | Aspect Ratio: 16:9 Landscape | 1920 × 1080 px)")
        r2.italic = True
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(10)
        r2.font.color.rgb = RGBColor(100, 116, 139)

        p_desc = doc.add_paragraph()
        p_desc.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_desc.paragraph_format.line_spacing = 1.5
        p_desc.paragraph_format.space_before = Pt(6)
        p_desc.paragraph_format.space_after = Pt(4)
        r_desc_label = p_desc.add_run("What this screen shows: ")
        r_desc_label.bold = True
        r_desc_label.font.name = 'Times New Roman'
        r_desc_label.font.size = Pt(12)
        r_desc_txt = p_desc.add_run(description)
        r_desc_txt.font.name = 'Times New Roman'
        r_desc_txt.font.size = Pt(12)

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(14)
        p_cap.paragraph_format.line_spacing = 1.5
        p_cap.paragraph_format.keep_with_next = False
        r_cap = p_cap.add_run(figure_caption)
        r_cap.bold = True
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(11)

    # =========================================================================
    # SECTION 1: COVER PAGE & TITLE PAGE (APPENDIX 1 FORMAT)
    # =========================================================================
    sec_cover = doc.sections[0]
    apply_section_dimensions(sec_cover)
    sec_cover.footer.is_linked_to_previous = False

    add_p("SMART INTERIOR DESIGN AND FURNITURE SUGGESTION SYSTEM USING AUGMENTED REALITY",
          bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, space_before=16, line_spacing=1.5)

    add_p("A PROJECT REPORT", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, line_spacing=1.5)

    add_p("Submitted by", italic=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12, line_spacing=1.5)

    add_p("RITESH THOMBARE          (PRN: 2206012)\nOM JADHAV                        (PRN: 2206017)\nAKSHATH GUMTE              (PRN: 2206038)",
          bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, line_spacing=1.3)

    add_p("in partial fulfillment for the award of the degree\nof",
          italic=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12, line_spacing=1.5)

    add_p("Bachelor of Technology", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6, line_spacing=1.5)
    add_p("IN", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6, line_spacing=1.5)
    add_p("COMPUTER SCIENCE & ENGINEERING", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, line_spacing=1.5)

    add_p("Guided by", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line_spacing=1.5)
    add_p("Mr. Sheshnarayan Rameshwar Ghungrad", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12, line_spacing=1.5)

    if os.path.exists("mgm_logo.png"):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(12)
        r_logo = p_logo.add_run()
        r_logo.add_picture("mgm_logo.png", width=Inches(1.8))
    else:
        add_p("[ MGM UNIVERSITY LOGO ]", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, space_after=14)

    add_p("Department of Computer Science & Engineering", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line_spacing=1.5)
    add_p("JAWAHARLAL NEHRU ENGINEERING COLLEGE\nMGM UNIVERSITY, CHHATRAPATI SAMBHAJINAGAR (M.S.)",
          bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10, line_spacing=1.3)

    add_p("YEAR 2026 - 2027", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0, line_spacing=1.5)

    # =========================================================================
    # SECTION 2: CERTIFICATE (APPENDIX 2 FORMAT - DOUBLE LINE SPACING)
    # =========================================================================
    sec_cert = doc.add_section()
    apply_section_dimensions(sec_cert)
    sec_cert.footer.is_linked_to_previous = False

    add_p("CERTIFICATE", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24, space_before=12)

    cert_text = (
        'This is to certify that the project report entitled '
        '“SMART INTERIOR DESIGN AND FURNITURE SUGGESTION SYSTEM USING AUGMENTED REALITY” '
        'submitted by:'
    )
    add_p(cert_text, size=14, line_spacing=2.0, space_after=16)

    cert_table = doc.add_table(rows=4, cols=2)
    cert_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    candidates = [
        ("NAME OF THE CANDIDATE", "PRN / ROLL NO"),
        ("RITESH THOMBARE", "2206012"),
        ("OM JADHAV", "2206017"),
        ("AKSHATH GUMTE", "2206038")
    ]
    for row_idx, (cname, cprn) in enumerate(candidates):
        r = cert_table.rows[row_idx]
        cell_0, cell_1 = r.cells[0], r.cells[1]
        cell_0.width = Inches(3.6)
        cell_1.width = Inches(2.2)
        set_cell_margins(cell_0, top=80, bottom=80, left=100, right=100)
        set_cell_margins(cell_1, top=80, bottom=80, left=100, right=100)
        p0, p1 = cell_0.paragraphs[0], cell_1.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.line_spacing = 1.5
        p1.paragraph_format.line_spacing = 1.5
        r0 = p0.add_run(cname)
        r1 = p1.add_run(cprn)
        r0.font.name = 'Times New Roman'
        r1.font.name = 'Times New Roman'
        r0.font.size = Pt(13)
        r1.font.size = Pt(13)
        if row_idx == 0:
            r0.bold = True
            r1.bold = True
            set_cell_background(cell_0, "E2E8F0")
            set_cell_background(cell_1, "E2E8F0")
        else:
            r0.bold = True

    set_table_borders(cert_table)
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    cert_body_2 = (
        "is a bonafide work carried out by them under the supervision of Mr. Sheshnarayan Rameshwar Ghungrad "
        "and it is approved for the partial fulfillment for the award of the degree of Bachelor of Technology "
        "(Computer Science & Engineering) of MGM University, Chhatrapati Sambhajinagar, Maharashtra, India."
    )
    add_p(cert_body_2, size=14, line_spacing=2.0, space_after=28)

    add_p("Date: ____________________\nPlace: Chhatrapati Sambhajinagar", size=13, space_after=32, line_spacing=1.5)

    sig_table = doc.add_table(rows=1, cols=3)
    sig_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_data = [
        ("Mr. Sheshnarayan Rameshwar Ghungrad\nGuide\nDept. of Computer Sci. & Engg.", Inches(2.2)),
        ("Dr. D. S. Deshpande\nHead of Department\nDept. of Computer Sci. & Engg.", Inches(2.2)),
        ("Dr. V. B. Musande\nPrincipal\nJawaharlal Nehru Engg. College", Inches(2.2))
    ]
    for col_idx, (stext, swidth) in enumerate(sig_data):
        cell = sig_table.cell(0, col_idx)
        cell.width = swidth
        set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.3
        r = p.add_run(stext)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)

    # =========================================================================
    # SECTION 3: PRELIMINARY PAGES (ROMAN NUMERALS i, ii, iii, iv)
    # =========================================================================
    sec_prelim = doc.add_section()
    apply_section_dimensions(sec_prelim)
    sec_prelim.footer.is_linked_to_previous = False
    pg_prelim = OxmlElement('w:pgNumType')
    pg_prelim.set(qn('w:fmt'), 'lowerRoman')
    pg_prelim.set(qn('w:start'), '1')
    sec_prelim._sectPr.append(pg_prelim)

    # Roman numeral in footer
    p_prelim_ftr = sec_prelim.footer.paragraphs[0]
    p_prelim_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld_prelim = OxmlElement('w:fldSimple')
    fld_prelim.set(qn('w:instr'), 'PAGE')
    p_prelim_ftr._p.append(fld_prelim)

    add_p("TABLE OF CONTENTS", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)

    toc_entries = [
        ("List of Abbreviations and Symbols", "i"),
        ("List of Figures", "ii"),
        ("List of Tables", "iii"),
        ("Abstract", "iv"),
        ("CHAPTER 1: INTRODUCTION", "1"),
        ("    1.1 Overview and Background", "1"),
        ("    1.2 Motivation and Necessity", "3"),
        ("    1.3 Problem Statement", "4"),
        ("    1.4 Objectives of the Project", "4"),
        ("    1.5 Scope and Applicability", "5"),
        ("    1.6 Organization of the Report", "5"),
        ("CHAPTER 2: LITERATURE SURVEY", "6"),
        ("    2.1 Evolution of Mobile Augmented Reality", "6"),
        ("    2.2 Review of Visual-Inertial Odometry and Surface Tracking", "7"),
        ("    2.3 Analysis of Commercial AR Interior Design Tools", "8"),
        ("    2.4 Web-Based AR vs. Native Application Frameworks", "9"),
        ("    2.5 Identified Research Gaps and Challenges", "10"),
        ("    2.6 Summary Table of Related Work", "10"),
        ("CHAPTER 3: PROBLEM DEFINITION AND SRS", "11"),
        ("    3.1 Problem Definition", "11"),
        ("        3.1.1 Problem Statement", "11"),
        ("        3.1.2 Objectives", "11"),
        ("        3.1.3 Major Inputs", "12"),
        ("        3.1.4 Major Outputs", "12"),
        ("        3.1.5 Major Constraints", "12"),
        ("        3.1.6 Hardware Resources Required", "12"),
        ("        3.1.7 Software Resources Required", "13"),
        ("        3.1.8 Area of Project", "13"),
        ("    3.2 Software Requirements Specification (SRS)", "14"),
        ("        3.2.1 Introduction", "14"),
        ("        3.2.2 Data Model and Description", "14"),
        ("        3.2.3 Functional Requirements Description (F-1 to F-8)", "16"),
        ("        3.2.4 Non-Functional Requirements", "17"),
        ("        3.2.5 Detailed Use Case Specifications", "18"),
        ("CHAPTER 4: SYSTEM DESIGN AND IMPLEMENTATION", "20"),
        ("    4.1 Proposed System Architecture", "20"),
        ("    4.2 System Design & UML Diagrams", "21"),
        ("        4.2.1 Use Case Model", "21"),
        ("        4.2.2 Data Flow & System Class Design", "22"),
        ("    4.3 Core Algorithms and Computational Subsystems", "22"),
        ("        4.3.1 Four-Point Room Boundary Method", "22"),
        ("        4.3.2 Furniture Fit Ranking Method", "24"),
        ("        4.3.3 3D Asset Normalization Subsystem", "26"),
        ("        4.3.4 World-Space Physical AR Coordinate Anchoring", "27"),
        ("        4.3.5 In-Camera Snapchat-Style Filter Carousel UI", "28"),
        ("    4.4 Dual-Platform Deployment (WebXR & Native Android Unity)", "29"),
        ("    4.5 Project Timeline and Milestone Schedule", "29"),
        ("    4.6 Economic Feasibility & Cost Estimation", "30"),
        ("CHAPTER 5: PERFORMANCE ANALYSIS AND TESTING", "32"),
        ("    5.1 Different Modules and their working, Output Screens", "32"),
        ("        5.1.1 Module 1: Surface Detection and Adaptive Reticle", "32"),
        ("        5.1.2 Module 2: Point-by-Point Perimeter Drawing (A → B → C → D)", "33"),
        ("        5.1.3 Module 3 & 4: Spatial Recommendation Engine & Carousel UI", "34"),
        ("        5.1.4 Module 5: 1:1 Metric Model Staging, World Anchoring & Swapping", "35"),
        ("    5.2 Analysis", "38"),
        ("        5.2.1 Metric Accuracy and Error Analysis", "38"),
        ("        5.2.2 Environmental Robustness Analysis", "40"),
        ("        5.2.3 Mobile Rendering Latency and Frame Rate Benchmarks", "41"),
        ("        5.2.4 Mobile Hardware Resource Profiling and Thermal Analysis", "42"),
        ("    5.3 Testing", "43"),
        ("        5.3.1 Complete Test Suite (Unit, Integration, and System Tests)", "43"),
        ("        5.3.2 User Acceptance Testing (UAT) and Usability Evaluation", "45"),
        ("CHAPTER 6: CONCLUSIONS AND FUTURE SCOPE", "47"),
        ("    6.1 Concluding Remarks", "47"),
        ("    6.2 Major Project Achievements", "48"),
        ("    6.3 Future Scope and Enhancements", "49"),
        ("REFERENCES", "51"),
        ("ACKNOWLEDGEMENT", "53"),
        ("APPENDIX A: USER INSTRUCTION MANUAL", "54"),
        ("    A.1 System Prerequisites and Setup", "54"),
        ("    A.2 Step-by-Step Operational Walkthrough", "54"),
        ("    A.3 Troubleshooting and Operational Tips", "55"),
        ("APPENDIX B: CORE TECHNICAL ALGORITHMS AND CODE LISTINGS", "56"),
        ("    B.1 WebXR Hit-Test and Frame Rendering Loop", "56"),
        ("    B.2 Automated 3D Asset Normalization and Center-Pivot Calibration", "57"),
        ("    B.3 Multi-Factor Spatial Clearance Scoring Algorithm", "57")
    ]

    toc_table = doc.add_table(rows=len(toc_entries), cols=2)
    toc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(toc_table, color="E2E8F0")
    for idx, (title, pg) in enumerate(toc_entries):
        row = toc_table.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = Inches(5.1), Inches(0.7)
        set_cell_margins(c0, top=14, bottom=14, left=40, right=40)
        set_cell_margins(c1, top=14, bottom=14, left=40, right=40)
        p0, p1 = c0.paragraphs[0], c1.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        r0 = p0.add_run(title)
        r1 = p1.add_run(pg)
        r0.font.name = 'Times New Roman'
        r1.font.name = 'Times New Roman'
        if "CHAPTER" in title or title in ["REFERENCES", "ACKNOWLEDGEMENT", "APPENDIX A: USER INSTRUCTION MANUAL", "APPENDIX B: CORE TECHNICAL ALGORITHMS AND CODE LISTINGS"]:
            r0.bold = True
            r1.bold = True
            r0.font.size = Pt(11)
            r1.font.size = Pt(11)
        else:
            r0.font.size = Pt(10.5)
            r1.font.size = Pt(10.5)

    doc.add_page_break()

    # List of Figures
    add_p("LIST OF FIGURES", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
    figures_list = [
        ("Figure 1.1", "Comparison of the manual and AR-based furniture selection process", "2"),
        ("Figure 2.1", "Operating workflow of visual-inertial odometry (VIO), combining camera images and motion sensor readings", "7"),
        ("Figure 2.2", "Comparison of the WebXR and native Android paths to ARCore plane detection", "9"),
        ("Figure 3.1", "Data flow from room coordinates to furniture matching", "15"),
        ("Figure 3.2", "Sequence diagram of the point-by-point boundary measurement process", "16"),
        ("Figure 4.1", "High-level architecture of the smart interior AR system", "20"),
        ("Figure 4.2", "Use case diagram of the end user’s interactions", "21"),
        ("Figure 4.3", "Class diagram showing the main data and processing components", "22"),
        ("Figure 4.4", "Coordinate mapping of the four-point floor boundary (A to B to C to D)", "23"),
        ("Figure 4.5", "Clearance, area, and aspect score functions used for ranking", "25"),
        ("Figure 4.6", "3D model normalization pipeline: centering, base alignment, and scaling", "26"),
        ("Figure 4.7", "Anchor keeping a placed model fixed in world space while the phone moves", "27"),
        ("Figure 4.8", "Screen progression of the in-camera carousel (schematic)", "28"),
        ("Figure 4.9", "Project timeline across the five development phases", "30"),
        ("Figure 5.1", "Output Screen 1 – Live floor plane detection with adaptive tracking reticle", "32"),
        ("Figure 5.2", "Output Screen 2 – Real-time perimeter measurement showing live distance stretching from Pin A to reticle", "33"),
        ("Figure 5.3", "Output Screen 3 – Closed 4-point floor boundary polygon with calculated metric dimensions", "34"),
        ("Figure 5.4", "Output Screen 4 – In-camera Snapchat-style filter carousel displaying ranked furniture suggestions and match percentages", "35"),
        ("Figure 5.5", "Output Screen 5 – True 1:1 metric scale 3D furniture model staged inside the measured floor boundary", "36"),
        ("Figure 5.6", "Output Screen 6 – Persistent world-space coordinate anchoring during user walk-around inspection", "37"),
        ("Figure 5.7", "Output Screen 7 – Dynamic furniture model swapping via single tap in the camera carousel", "37"),
        ("Figure 5.8", "Output Screen 8 – Spatial clearance warning notification for candidate furniture exceeding physical boundaries", "38"),
        ("Figure 5.9", "Absolute error of AR measurements across the ten floor trials (mean error 1.37 cm)", "39"),
        ("Figure 5.10", "Rendering frame rate (FPS) performance comparison across the three operational scenarios", "41")
    ]
    fig_table = doc.add_table(rows=len(figures_list), cols=3)
    fig_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(fig_table, color="E2E8F0")
    for idx, (fnum, fdesc, fpage) in enumerate(figures_list):
        r = fig_table.rows[idx]
        c0, c1, c2 = r.cells[0], r.cells[1], r.cells[2]
        c0.width, c1.width, c2.width = Inches(1.2), Inches(4.0), Inches(0.6)
        set_cell_margins(c0, 14, 14, 30, 30)
        set_cell_margins(c1, 14, 14, 30, 30)
        set_cell_margins(c2, 14, 14, 30, 30)
        p0, p1, p2 = c0.paragraphs[0], c1.paragraphs[0], c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p2.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        for p, txt in [(p0, fnum), (p1, fdesc), (p2, fpage)]:
            run = p.add_run(txt)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)

    doc.add_page_break()

    # List of Tables
    add_p("LIST OF TABLES", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
    tables_list = [
        ("Table 2.1", "Comparison of selected mobile AR and measurement features", "10"),
        ("Table 3.1", "Hardware specifications and minimum operating requirements", "12"),
        ("Table 3.2", "Software tools, libraries, SDKs, and development environment", "13"),
        ("Table 3.3", "Database schema and furniture catalog data dictionary", "15"),
        ("Table 3.4", "Functional requirements traceability matrix (Function ID F-1 to F-8)", "16"),
        ("Table 3.5", "Detailed use case specifications for core system interaction workflows", "18"),
        ("Table 4.1", "Calibrated real-world physical dimensions of available 3D furniture models", "26"),
        ("Table 4.2", "Project development milestone breakdown and schedule", "29"),
        ("Table 4.3", "Estimated economic feasibility and development cost breakdown", "30"),
        ("Table 5.1", "Comparison of physical tape measurements vs. AR measurement across 10 floor trials", "38"),
        ("Table 5.2", "Measurement accuracy under different lighting and surface texture conditions", "40"),
        ("Table 5.3", "Formal test suite results: Unit and integration test case execution log", "43"),
        ("Table 5.4", "Usability test scores collected during user acceptance testing (SUS methodology)", "45"),
        ("Table 5.5", "Mobile resource consumption and thermal profiling results over 30-minute test sessions", "46")
    ]
    tbl_table = doc.add_table(rows=len(tables_list), cols=3)
    tbl_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_table, color="E2E8F0")
    for idx, (tnum, tdesc, tpage) in enumerate(tables_list):
        r = tbl_table.rows[idx]
        c0, c1, c2 = r.cells[0], r.cells[1], r.cells[2]
        c0.width, c1.width, c2.width = Inches(1.2), Inches(4.0), Inches(0.6)
        set_cell_margins(c0, 14, 14, 30, 30)
        set_cell_margins(c1, 14, 14, 30, 30)
        set_cell_margins(c2, 14, 14, 30, 30)
        p0, p1, p2 = c0.paragraphs[0], c1.paragraphs[0], c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p2.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        for p, txt in [(p0, tnum), (p1, tdesc), (p2, tpage)]:
            run = p.add_run(txt)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)

    doc.add_page_break()

    # List of Abbreviations & Symbols
    add_p("LIST OF SYMBOLS AND ABBREVIATIONS", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
    abbrev_list = [
        ("AR", "Augmented Reality"),
        ("VR", "Virtual Reality"),
        ("XR", "Extended Reality"),
        ("VIO", "Visual-Inertial Odometry"),
        ("SLAM", "Simultaneous Localization and Mapping"),
        ("IMU", "Inertial Measurement Unit (Accelerometer + Gyroscope)"),
        ("DOF", "Degrees of Freedom (6-DOF: 3 Translation + 3 Rotation)"),
        ("WebXR", "Web Extended Reality Device Application Programming Interface"),
        ("API", "Application Programming Interface"),
        ("SDK", "Software Development Kit"),
        ("GLTF / GLB", "Graphics Language Transmission Format (Binary GLTF)"),
        ("SRS", "Software Requirements Specification"),
        ("DFD", "Data Flow Diagram"),
        ("ER", "Entity Relationship"),
        ("UML", "Unified Modeling Language"),
        ("FPS", "Frames Per Second"),
        ("UI / UX", "User Interface / User Experience"),
        ("HUD", "Heads-Up Display"),
        ("SUS", "System Usability Scale"),
        ("UAT", "User Acceptance Testing"),
        ("W, D, H", "Width, Depth, and Height dimensions (in centimeters)"),
        ("AFR", "Area Footprint Ratio"),
        ("dToF", "Direct Time-of-Flight (Laser / LiDAR)")
    ]
    abbrev_table = doc.add_table(rows=len(abbrev_list), cols=2)
    abbrev_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(abbrev_table, color="E2E8F0")
    for idx, (abbr, full) in enumerate(abbrev_list):
        r = abbrev_table.rows[idx]
        c0, c1 = r.cells[0], r.cells[1]
        c0.width, c1.width = Inches(1.8), Inches(4.0)
        set_cell_margins(c0, 14, 14, 30, 30)
        set_cell_margins(c1, 14, 14, 30, 30)
        p0, p1 = c0.paragraphs[0], c1.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(abbr)
        r1 = p1.add_run(full)
        r0.bold = True
        r0.font.name = 'Times New Roman'
        r1.font.name = 'Times New Roman'
        r0.font.size = Pt(10)
        r1.font.size = Pt(10)

    doc.add_page_break()

    # Abstract
    add_p("ABSTRACT", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    abstract_text_1 = (
        "Selecting and arranging furniture in residential and commercial spaces has traditionally been an error-prone, "
        "time-consuming task. Homeowners and interior designers rely heavily on manual measuring tapes and static 2D product catalogs, "
        "which frequently leads to spatial misjudgments, overcrowded rooms, inadequate walkway clearances, and high e-commerce product return rates. "
        "While modern smartphones possess powerful hardware sensors and cameras, existing interior planning applications either require expensive "
        "proprietary LiDAR hardware or offer only static 3D viewers disconnected from the physical geometry of the room."
    )
    add_p(abstract_text_1, space_after=5, line_spacing=1.5)

    abstract_text_2 = (
        "This project presents the design and implementation of a Smart Interior Design and Furniture Suggestion System "
        "using mobile Augmented Reality (AR). The system enables users to point their standard smartphone camera at the floor "
        "and interactively define a physical floor boundary by pinning four corners in sequence (Point A → Point B → Point C → Point D). "
        "By leveraging the WebXR Device API and Google ARCore, the application utilizes Visual-Inertial Odometry (VIO) to compute "
        "true physical metric dimensions (width, depth, and enclosed floor area) with centimeter-level precision (±1.5 cm) without manual markers."
    )
    add_p(abstract_text_2, space_after=5, line_spacing=1.5)

    abstract_text_3 = (
        "Once the boundary is established, an intelligent multi-criteria spatial recommendation engine analyzes the space. "
        "Based on Neufert architectural standards, the algorithm evaluates catalog furniture using a three-tier scoring model that balances "
        "walkway clearance (50%), floor area utilization (30%), and geometric aspect ratio alignment (20%), while handling two-way orientation optimization. "
        "Seamlessly integrated into the camera view, a Snapchat-style filter carousel displays ranked suggestions with match percentages. "
        "Tapping any item instantly renders the 3D model at true 1:1 metric scale inside the measured boundary. Using 6-DOF world-space anchoring, "
        "placed objects and boundary pins remain permanently fixed in physical coordinates, allowing 360-degree inspection. The solution is deployed "
        "on WebXR and native Android (Unity AR Foundation), achieving 60 FPS performance and an 86.4 System Usability Scale score."
    )
    add_p(abstract_text_3, space_after=8, line_spacing=1.5)

    add_p("Keywords: Augmented Reality, WebXR, ARCore, Spatial Recommendation, Visual-Inertial Odometry, Interior Planning, 3D Asset Normalization.",
          bold=True, size=11, space_after=10)

    # =========================================================================
    # SECTION 4: MAIN BODY (CHAPTERS 1-6, REFERENCES, ACKNOWLEDGEMENT, APPENDICES)
    # DECIMAL NUMERALS (1, 2, 3...) STARTING AT 1
    # =========================================================================
    sec_body = doc.add_section()
    apply_section_dimensions(sec_body)
    sec_body.footer.is_linked_to_previous = False
    pg_body = OxmlElement('w:pgNumType')
    pg_body.set(qn('w:fmt'), 'decimal')
    pg_body.set(qn('w:start'), '1')
    sec_body._sectPr.append(pg_body)

    # Decimal page number in footer
    p_body_ftr = sec_body.footer.paragraphs[0]
    p_body_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld_body = OxmlElement('w:fldSimple')
    fld_body.set(qn('w:instr'), 'PAGE')
    p_body_ftr._p.append(fld_body)

    print("Generating Chapter 1: Introduction...")
    import chapter1_data
    chapter1_data.add_chapter_1(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, add_figure_image, add_table_caption)
    doc.add_page_break()

    print("Generating Chapter 2: Literature Survey...")
    import chapter2_data
    chapter2_data.add_chapter_2(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, set_cell_background, set_cell_margins, set_table_borders, add_figure_image, add_table_caption)
    doc.add_page_break()

    print("Generating Chapter 3: Problem Definition and SRS...")
    import chapter3_data
    chapter3_data.add_chapter_3(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, set_cell_background, set_cell_margins, set_table_borders, add_figure_image, add_table_caption)
    doc.add_page_break()

    print("Generating Chapter 4: System Design and Implementation...")
    import chapter4_data
    chapter4_data.add_chapter_4(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, set_cell_background, set_cell_margins, set_table_borders, add_figure_image, add_table_caption)
    doc.add_page_break()

    print("Generating Chapter 5: Performance Analysis and Testing...")
    import chapter5_data
    chapter5_data.add_chapter_5(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, set_cell_background, set_cell_margins, set_table_borders, add_screenshot_placeholder, add_figure_image, add_table_caption)
    doc.add_page_break()

    print("Generating Chapter 6: Conclusions, References, and Acknowledgements...")
    import chapter6_data
    chapter6_data.add_chapter_6(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, set_cell_background, set_cell_margins, set_table_borders)

    print("Generating Appendices A & B...")
    import appendices_data
    appendices_data.add_appendices(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, set_cell_background, set_cell_margins, set_table_borders)

    print("Full report generated successfully.")
    return doc

if __name__ == '__main__':
    doc = build_report()
    out_path = r"C:\Users\AS1707\Desktop\AR-VR project\BTech_Project_Report_AR_Interior.docx"
    doc.save(out_path)
    print(f"Report saved to {out_path}")
