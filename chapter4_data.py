# -*- coding: utf-8 -*-
"""Chapter 4: System Design and Implementation - Architecture, Mathematical Formulations, Figures, and Tables"""

from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def add_chapter_4(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, 
                  set_cell_background, set_cell_margins, set_table_borders,
                  add_figure_image, add_table_caption):
    add_h1("CHAPTER 4: SYSTEM DESIGN AND IMPLEMENTATION")

    add_h2("4.1 Proposed System Architecture")
    add_p(
        "The proposed system architecture is designed with a clean, decoupled modular hierarchy that isolates real-time camera tracking, "
        "geometric spatial calculation, recommendation heuristics, and interactive 3D rendering. This separation of concerns ensures "
        "high performance, testability, and seamless operation across both the WebXR browser environment and the native Unity engine."
    )
    add_p(
        "Figure 4.1 illustrates the five principal functional layers of the architecture:"
    )
    add_bullet(
        "Layer 1: Sensor & Camera Tracking Layer",
        "Directly interfaces with device hardware. Acquires the 1080p camera video stream and captures 1000 Hz accelerometer and gyroscope readings. "
        "The underlying AR engine (Google ARCore) executes Visual-Inertial Odometry to identify horizontal floor planes and provides high-speed hit-test queries."
    )
    add_bullet(
        "Layer 2: Geometry & Measurement Subsystem",
        "Captures user-selected corner points (Corners A, B, C, D) on the detected floor plane. Solves Euclidean 3D edge distances, maintains live perimeter "
        "stretching geometries, computes the enclosed polygon floor area using the 2D Shoelace algorithm, and determines space orientation angles."
    )
    add_bullet(
        "Layer 3: Multi-Criteria Spatial Recommendation Engine",
        "Evaluates catalog furniture items against the measured room boundary. Conducts two-way orientation checks (direct vs. 90-degree rotated) "
        "and computes composite match scores based on walkway clearance, area footprint utilization, and aspect ratio alignment."
    )
    add_bullet(
        "Layer 4: 3D Asset Normalization Subsystem",
        "Inspects raw glTF binary models, computes dynamic axis-aligned bounding boxes (AABB), resets geometric pivot origins to the floor center, "
        "and applies uniform aspect-preserving metric scaling to enforce exact real-world dimensions."
    )
    add_bullet(
        "Layer 5: In-Camera Presentation & AR Anchor Layer",
        "Renders the interactive Snapchat-style filter carousel directly within the camera viewfinder, manages real-time 3D model swapping, "
        "and attaches 6-DOF physical world-space anchors to keep models and pins fixed in the real room."
    )

    add_figure_image(
        doc,
        "extracted_images/image7.png",
        "Figure 4.1: High-level architecture of the smart interior AR system"
    )

    add_callout(
        "Architectural Principle: All 3D pins, boundary lines, and furniture models are placed in the root World Space coordinate frame. "
        "They are NEVER parented to the moving camera. This ensures that as the user walks freely around the room, digital objects stay permanently "
        "glued to physical floor tiles without jitter or drift.",
        "WORLD-SPACE COORDINATE ANCHORING"
    )

    add_h2("4.2 System Design & UML Diagrams")

    add_h3("4.2.1 Use Case Model")
    add_p(
        "The primary actor is the End User (homeowner, tenant, or interior designer). The primary use cases include:"
    )
    add_bullet("Detect Surface", "User points smartphone camera at the floor; system visually indicates surface lock with an animated reticle.")
    add_bullet("Draw Boundary", "User taps the shutter button to sequentially place Point A, Point B, Point C, and Point D, forming a closed boundary.")
    add_bullet("View Spatial Suggestions", "System automatically evaluates catalog furniture against the boundary and reveals ranked suggestions in the filter carousel.")
    add_bullet("Preview 3D Furniture", "User taps any filter circle; system renders the 1:1 scale model centered inside the boundary.")
    add_bullet("Lock Position in Room", "User taps 'Lock in Room'; system attaches a persistent spatial anchor, allowing 360-degree walk-around inspection.")

    add_figure_image(
        doc,
        "extracted_images/image8.png",
        "Figure 4.2: Use case diagram of the end user’s interactions"
    )

    add_h3("4.2.2 Data Flow & System Class Design")
    add_p(
        "Figure 4.3 presents the formal object-oriented class diagram illustrating the key classes, attributes, methods, and relationships "
        "governing data flow across the application:"
    )

    add_figure_image(
        doc,
        "extracted_images/image9.png",
        "Figure 4.3: Class diagram showing the main data and processing components"
    )

    add_h2("4.3 Core Algorithms and Computational Subsystems")

    add_h3("4.3.1 Four-Point Room Boundary Method")
    add_p(
        "When the user pins four corners on the floor, their physical 3D world coordinates are recorded: "
        "PA = (xA, yA, zA), PB = (xB, yB, zB), PC = (xC, yC, zC), and PD = (xD, yD, zD). "
        "All Y-coordinates are locked to the detected floor level (yfloor = yA) to enforce a planar polygon."
    )
    add_p(
        "Available width (Wavail) and available depth (Davail) in centimeters are calculated by averaging opposing sides:"
    )
    add_p(
        "Wavail = [√((xB - xA)² + (zB - zA)²) + √((xD - xC)² + (zD - zC)²)] / 2 × 100 cm\n"
        "Davail = [√((xC - xB)² + (zC - zB)²) + √((xA - xD)² + (zA - zD)²)] / 2 × 100 cm",
        italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
    )
    add_p(
        "The enclosed polygonal floor area (in square meters) is calculated using the 2D Shoelace algorithm across the X-Z plane:"
    )
    add_p(
        "Area = 0.5 × |(xA·zB - xB·zA) + (xB·zC - xC·zB) + (xC·zD - xD·zC) + (xD·zA - xA·zD)| m²",
        italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
    )
    add_p(
        "The centroid (Pcenter) provides the anchor spawn point for 3D furniture models:\n"
        "Pcenter = ((xA + xB + xC + xD) / 4, yfloor, (zA + zB + zC + zD) / 4)",
        italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
    )
    add_p(
        "The reference orientation angle (θ) is derived from the primary Edge A→B:\n"
        "θ = atan2(xB - xA, zB - zA)",
        italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
    )

    add_figure_image(
        doc,
        "extracted_images/image10.png",
        "Figure 4.4: Coordinate mapping of the four-point floor boundary (A to B to C to D)"
    )

    add_h3("4.3.2 Furniture Fit Ranking Method")
    add_p(
        "For each candidate catalog furniture item with dimensions (witem, ditem), the system evaluates fit in both direct (0°) "
        "and rotated (90°) orientations. If an item exceeds both orientations (weff > Wavail or deff > Davail), it is flagged as 'Too Large' "
        "and assigned a 0% match score."
    )
    add_p(
        "For fitting items, three normalized sub-scores (0.0 to 1.0) are computed based on Neufert architectural standards [9]:"
    )
    add_bullet(
        "Walkway Clearance Score (Sclearance, Weight 50%)",
        "Calculates mean perimeter clearance C = [(Wavail - weff)/2 + (Davail - deff)/2] / 2. Scores reach 1.0 in the optimal range of 20 cm to 45 cm, "
        "penalizing cramped (< 10 cm) and excessively under-utilized (> 45 cm) spaces."
    )
    add_bullet(
        "Area Utilization Score (Sarea, Weight 30%)",
        "Measures the Area Footprint Ratio (AFR = (weff × deff) / (Wavail × Davail)). Optimal score of 1.0 occurs at 60% floor utilization."
    )
    add_bullet(
        "Aspect Ratio Alignment Score (Saspect, Weight 20%)",
        "Compares the aspect ratio of the room boundary against the furniture item to reward proportional visual harmony."
    )
    add_p(
        "The composite Match Score is computed as:\n"
        "Match Score = round([0.50 × Sclearance + 0.30 × Sarea + 0.20 × Saspect] × 100)",
        italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
    )

    add_figure_image(
        doc,
        "extracted_images/image11.png",
        "Figure 4.5: Clearance, area, and aspect score functions used for ranking"
    )

    add_h3("4.3.3 3D Asset Normalization Subsystem")
    add_p(
        "To ensure that imported 3D models (.glb) appear at exact 1:1 real-world physical scale, an automated bounding-box normalization pipeline "
        "measures the raw geometry, resets the pivot origin to bottom-center (Y=0), and computes uniform scaling factors [6]."
    )

    add_figure_image(
        doc,
        "extracted_images/image12.png",
        "Figure 4.6: 3D model normalization pipeline: centering, base alignment, and scaling"
    )

    # Table 4.1
    add_table_caption(doc, "Table 4.1: Calibrated real-world physical dimensions of available 3D furniture models")
    m_headers = ["Furniture Item", "Asset File", "Target Metric Size (W × D × H)", "Raw Imported Scale", "Normalization Multiplier"]
    m_rows = [
        ("Modern Living Room Couch", "models/couch.glb", "180 cm × 85 cm × 75 cm", "0.020 m × 0.023 m × 0.050 m", "kx=90.0, ky=15.0, kz=36.9"),
        ("Ergonomic Office Chair", "models/chair.glb", "65 cm × 65 cm × 95 cm", "24.17 m × 24.04 m (Offset: +323m)", "Center: -323m, k=0.027"),
        ("Adjustable Workstation Desk", "models/desk.glb", "135 cm × 65 cm × 75 cm", "2.00 m × 2.00 m × 2.00 m", "kx=0.675, ky=0.375, kz=0.325")
    ]
    t_model = doc.add_table(rows=len(m_rows) + 1, cols=5)
    t_model.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_model, color="CBD5E1")
    for c_idx, h_text in enumerate(m_headers):
        cell = t_model.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 30, 30)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(m_rows):
        row = t_model.rows[r_idx + 1]
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 35, 35, 30, 30)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(8.5)
            if c_idx == 0:
                r.bold = True

    add_h3("4.3.4 World-Space Physical AR Coordinate Anchoring")
    add_p(
        "By parenting digital furniture models to 6-DOF physical world coordinates rather than the mobile camera frame, placed models remain "
        "fixed in place as the user walks freely around the room [4], [10]."
    )

    add_figure_image(
        doc,
        "extracted_images/image13.png",
        "Figure 4.7: Anchor keeping a placed model fixed in world space while the phone moves"
    )

    add_h3("4.3.5 In-Camera Snapchat-Style Filter Carousel UI")
    add_p(
        "The user experience is designed around a zero-friction in-camera interaction loop. Figure 4.8 illustrates the four sequential "
        "screen states: surface detection, corner marking, carousel selection, and 3D preview with world lock."
    )

    add_figure_image(
        doc,
        "extracted_images/image14.png",
        "Figure 4.8: Screen progression of the in-camera carousel (schematic)"
    )

    add_h2("4.4 Dual-Platform Deployment (WebXR & Native Android Unity)")
    add_p(
        "The project was realized across two deployment targets: a lightweight browser-based WebXR application accessible directly via "
        "mobile Google Chrome on GitHub Pages [12], and a native high-performance Android APK built using Unity 6 and AR Foundation 6.0 [10]. "
        "Both targets utilize the identical coordinate solver and ranking algorithms, providing maximum accessibility for users and rock-solid "
        "offline stability for academic presentations."
    )

    add_h2("4.5 Project Timeline and Milestone Schedule")
    add_p(
        "The project was completed over a structured sixteen-week development lifecycle divided into five sequential phases:"
    )

    # Table 4.2
    add_table_caption(doc, "Table 4.2: Project development milestone breakdown and schedule")
    time_headers = ["Phase / Sprint", "Milestone Description", "Duration", "Key Deliverables"]
    time_rows = [
        ("Phase 1: Research", "Literature review, mobile AR tracking review, and study of room-planning references [9]", "Weeks 1–3", "SRS document, mathematical model specification"),
        ("Phase 2: Core AR Engine", "Floor plane detection, point-to-point raycasting, WebXR integration", "Weeks 4–7", "Working markerless floor reticle and dual-pin tape measure"),
        ("Phase 3: Boundary & Math", "Four-point boundary calculations and dimension checks", "Weeks 8–10", "Closed green boundary with live Width and Depth dimensions"),
        ("Phase 4: Scoring & Staging", "Spatial recommendation engine, asset normalizer, Snapchat filter UI", "Weeks 11–13", "In-camera filter carousel, 1:1 scale GLB rendering"),
        ("Phase 5: Testing & Thesis", "Accuracy benchmarking vs. laser tape, test suite execution, report writing", "Weeks 14–16", "Final 50+ page thesis, APK build, GitHub Pages deployment")
    ]
    t_time = doc.add_table(rows=len(time_rows) + 1, cols=4)
    t_time.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_time, color="CBD5E1")
    for c_idx, h_text in enumerate(time_headers):
        cell = t_time.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 30, 30)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(time_rows):
        row = t_time.rows[r_idx + 1]
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 35, 35, 30, 30)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(8.5)
            if c_idx == 0:
                r.bold = True

    add_figure_image(
        doc,
        "extracted_images/image15.png",
        "Figure 4.9: Project timeline across the five development phases"
    )

    add_h2("4.6 Economic Feasibility & Cost Estimation")
    add_p(
        "Economic feasibility evaluates the software licensing, development tools, cloud infrastructure, and 3D asset costs. "
        "Table 4.3 details the comparative breakdown between commercial retail equivalents and our open-standard academic prototype:"
    )

    # Table 4.3
    add_table_caption(doc, "Table 4.3: Estimated economic feasibility and development cost breakdown")
    cost_headers = ["Resource Item", "Commercial Cost / Year", "Academic Project Cost", "Savings & Justification"]
    cost_rows = [
        ("WebXR & Three.js Libraries", "Free (MIT License)", "Rs. 0", "Open-source industry standard; zero license fees"),
        ("Google ARCore SDK", "Free (Google Dev Terms)", "Rs. 0", "Bundled natively with Android Google Play Services"),
        ("Cloud Hosting & CDN", "Rs. 8,000 / year", "Rs. 0 (GitHub Pages)", "Static zero-maintenance hosting with SSL certificate"),
        ("3D Furniture Assets", "Rs. 15,000 (Commercial pack)", "Rs. 0 (Open CC0)", "Normalized Blender GLB models under creative commons"),
        ("IDE & Build Tooling", "Rs. 25,000 (Commercial IDE)", "Rs. 0 (Unity Personal / VS Code)", "Community-edition tools supporting native APK generation"),
        ("Total Development Expenditure", "Rs. 48,000", "Rs. 0", "Zero capital expenditure; completely democratic deployment")
    ]
    t_cost = doc.add_table(rows=len(cost_rows) + 1, cols=4)
    t_cost.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_cost, color="CBD5E1")
    for c_idx, h_text in enumerate(cost_headers):
        cell = t_cost.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 30, 30)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(cost_rows):
        row = t_cost.rows[r_idx + 1]
        bg = "E2E8F0" if r_idx == len(cost_rows) - 1 else ("F8FAFC" if r_idx % 2 == 0 else "FFFFFF")
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 35, 35, 30, 30)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(8.5)
            if r_idx == len(cost_rows) - 1 or c_idx == 0:
                r.bold = True
