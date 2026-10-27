# -*- coding: utf-8 -*-
"""
Main Compilation Script for B.Tech Project Report
College: Jawaharlal Nehru Engineering College (JNEC), MGM University, Chhatrapati Sambhajinagar
Project: SMART INTERIOR DESIGN AND FURNITURE SUGGESTION SYSTEM USING AUGMENTED REALITY
"""

import generate_report

if __name__ == '__main__':
    print("=" * 70)
    print("COMPILING FULL B.TECH PROJECT REPORT (.DOCX)")
    print("JNEC, MGM UNIVERSITY FORMAT COMPLIANCE ENGINE")
    print("=" * 70)
    doc = generate_report.build_report()
    out_path = r"C:\Users\AS1707\Desktop\AR-VR project\BTech_Project_Report_AR_Interior.docx"
    doc.save(out_path)
    print("=" * 70)
    print(f"REPORT COMPILED SUCCESSFULLY!")
    print(f"Target File: {out_path}")
    print("=" * 70)
