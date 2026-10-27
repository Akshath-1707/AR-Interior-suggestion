# -*- coding: utf-8 -*-
"""Chapter 3: Problem Definition and SRS - Content, Tables, Figures, and Formal Specifications"""

from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def add_chapter_3(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, 
                  set_cell_background, set_cell_margins, set_table_borders,
                  add_figure_image, add_table_caption):
    add_h1("CHAPTER 3: PROBLEM DEFINITION AND SRS")

    add_h2("3.1 Problem Definition")
    add_p(
        "A rigorous problem definition establishes the exact engineering boundaries, user constraints, input data representations, "
        "and expected outputs of the proposed system. In residential and commercial space planning, individuals struggle to ascertain "
        "whether candidate furniture units will physically fit within designated floor spaces without obstructing circulation paths or "
        "overwhelming the room aesthetically. Conventional two-dimensional catalog listings provide detached numerical figures that fail "
        "to impart an intuitive spatial sense of three-dimensional scale and clearance."
    )

    add_h3("3.1.1 Problem Statement")
    add_p(
        "To develop an automated, markerless Augmented Reality interior suggestion system that utilizes smartphone camera tracking "
        "to define physical floor boundaries through a sequential four-corner pinning interaction (A→B→C→D), calculates real-world metric dimensions "
        "and spatial clearances, automatically evaluates candidate furniture pieces using an architectural multi-criteria scoring algorithm, "
        "and renders one-to-one scaled 3D models anchored permanently in physical coordinates via an in-camera interactive filter carousel."
    )

    add_h3("3.1.2 Objectives")
    add_bullet("Markerless Floor Tracking", "Detect physical horizontal floor planes in real time using 6-DOF Visual-Inertial Odometry.")
    add_bullet("Accurate Boundary Calculation", "Enable sequential pinning of corners A, B, C, and D with live Euclidean distance stretching and enclosed area calculation.")
    add_bullet("Architectural Spatial Scoring", "Execute multi-criteria evaluation (walkway clearance, area coverage, aspect ratio) based on Neufert ergonomic standards.")
    add_bullet("In-Camera Staging & Carousel", "Provide a zero-friction Snapchat-style filter carousel directly within the camera feed to swap and inspect models.")
    add_bullet("World-Space Anchor Stability", "Anchor measurement lines and 3D furniture to physical room coordinates, preventing drift during user movement.")

    add_h3("3.1.3 Major Inputs")
    add_p("The system processes the following real-time and static inputs:")
    add_bullet("RGB Video Stream", "Standard mobile camera video feed sampled at 30 to 60 frames per second at 1080p resolution.")
    add_bullet("Hardware IMU Readings", "Three-axis accelerometer and three-axis gyroscope readings sampled at 500–1000 Hz for VIO motion tracking.")
    add_bullet("Touch / Reticle Screen Coordinates", "Screen tap positions or center-reticle trigger points indicating physical corner placements (Corners A, B, C, D).")
    add_bullet("Furniture Catalog Database", "Structured metadata including item identifier, name, category, true 3D dimensions (W × D × H in cm), style, and model URL.")

    add_h3("3.1.4 Major Outputs")
    add_bullet("Real-Time Metric Dimensions", "Enclosed perimeter distances (Width and Depth in centimeters) and total floor area (in square meters).")
    add_bullet("Ranked Spatial Suggestions", "Sorted list of fitting furniture items with percentage match scores and walkway clearance explanations.")
    add_bullet("1:1 Scaled 3D AR Renderings", "Interactive 3D models rendered directly on the physical floor inside the measured boundary.")
    add_bullet("Anchored Room Layout", "Persistent spatial anchors holding placed furniture in fixed physical world coordinates.")

    add_h3("3.1.5 Major Constraints")
    add_bullet("Lighting Dependency", "Requires reasonable ambient illumination (minimum 50 lux) for camera optical flow feature tracking.")
    add_bullet("Floor Surface Texture", "Requires some visual texture (tiles, wood grain, carpet pattern) to detect feature points; completely featureless mirrors or glass degrade tracking.")
    add_bullet("Mobile Hardware Compatibility", "Requires a smartphone supporting Google Play Services for AR (ARCore) or the WebXR Device API.")

    add_h3("3.1.6 Hardware Resources Required")
    add_table_caption(doc, "Table 3.1: Hardware specifications and minimum operating requirements")
    h_headers = ["Component", "Minimum Requirement", "Recommended Specification"]
    h_rows = [
        ("Mobile Device", "Android Smartphone with ARCore support", "Android 10+ with Google ARCore 1.30+"),
        ("Processor", "Octa-core 2.0 GHz (Snapdragon 660 / Helio G80)", "Octa-core 2.4 GHz+ (Snapdragon 778G / 8 Gen 1)"),
        ("RAM", "3 GB", "6 GB or higher"),
        ("Camera", "12 MP Rear Camera with autofocus", "16 MP+ with wide-angle field of view (FOV)"),
        ("Sensors", "3-axis Accelerometer, 3-axis Gyroscope", "Calibrated 6-DOF IMU with low drift rate"),
        ("Development PC", "Intel Core i5 / AMD Ryzen 5, 8 GB RAM", "Intel Core i7, 16 GB RAM, dedicated NVIDIA GPU")
    ]
    t_hw = doc.add_table(rows=len(h_rows) + 1, cols=3)
    t_hw.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_hw, color="CBD5E1")
    for c_idx, h_text in enumerate(h_headers):
        cell = t_hw.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 40, 40)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(h_rows):
        row = t_hw.rows[r_idx + 1]
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 35, 35, 40, 40)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9)
            if c_idx == 0:
                r.bold = True

    add_h3("3.1.7 Software Resources Required")
    add_table_caption(doc, "Table 3.2: Software tools, libraries, SDKs, and development environment")
    s_headers = ["Software / Layer", "Tool / Framework", "Version / Purpose"]
    s_rows = [
        ("Operating System", "Android / Windows 10/11", "Android 10+ (Target API 29+), Windows 11 Dev"),
        ("Web Framework", "WebXR Device API + HTML5/JS", "W3C Immersive AR session with Hit-Test"),
        ("3D Rendering Engine", "Three.js (r128) + WebGL", "Real-time 3D canvas rendering and GLTFLoader"),
        ("Native Engine", "Unity 6 (6000.6.4f1)", "AR Foundation 6.0, ARCore XR Plugin"),
        ("3D Model Format", "glTF 2.0 Binary (.GLB)", "Khronos standard 3D asset transmission"),
        ("Version Control", "Git & GitHub Pages", "Branch main, automated HTTPS static hosting"),
        ("Backend / Analytics", "Python 3.10+ (Standard Library)", "Data science recommendation prototyping")
    ]
    t_sw = doc.add_table(rows=len(s_rows) + 1, cols=3)
    t_sw.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_sw, color="CBD5E1")
    for c_idx, h_text in enumerate(s_headers):
        cell = t_sw.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 40, 40)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(s_rows):
        row = t_sw.rows[r_idx + 1]
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 35, 35, 40, 40)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9)
            if c_idx == 0:
                r.bold = True

    add_h3("3.1.8 Area of Project")
    add_p(
        "This project lies at the intersection of Augmented Reality (Spatial Computing), Computer Vision (Visual-Inertial Odometry), "
        "Interactive 3D Computer Graphics (WebGL/Three.js & Unity), and Ergonomic Architectural Design (Rule-Based Recommendation Systems). "
        "It applies core computer science principles—geometric vector math, bounding box algorithms, and multi-criteria optimization—to solve "
        "a tangible real-world e-commerce and interior design challenge."
    )

    # =========================================================================
    # 3.2 Software Requirements Specification (SRS)
    # =========================================================================
    add_h2("3.2 Software Requirements Specification (SRS)")

    add_h3("3.2.1 Introduction")
    add_p(
        "This Software Requirements Specification (SRS) provides a comprehensive description of the operational capabilities, external interfaces, "
        "data models, and non-functional requirements for the Smart Interior Design and Furniture Suggestion System. It serves as the formal "
        "contractual baseline for developers, quality assurance testers, and academic evaluators."
    )
    add_bullet("Purpose", "To specify technical, algorithmic, and interface requirements for markerless AR room measurement and家具suggestion.")
    add_bullet("Scope of the Project", "Covers floor surface detection, 4-corner boundary measurement, spatial clearance evaluation, Snapchat-style carousel UI, and 1:1 true-scale 3D asset staging.")
    add_bullet("Intended Audience & Reading Suggestions", "Designed for AR/VR software engineers, computer vision researchers, and academic evaluation committees.")

    add_h3("3.2.2 Data Model and Description")
    add_p(
        "Figure 3.1 illustrates the architectural data flow model, showing how raw camera hit-test coordinates are transformed through "
        "geometric solving into room dimensions, matched against catalog entities, and delivered to the 3D rendering pipeline."
    )

    add_figure_image(
        doc,
        "extracted_images/image5.png",
        "Figure 3.1: Data flow from room coordinates to furniture matching"
    )

    add_p(
        "The core data entities within the system comprise the furniture catalog schema, runtime boundary vectors, and spatial fit results. "
        "Table 3.3 provides the formal data dictionary defining each attribute, data type, unit, and integrity constraint:"
    )

    # Table 3.3
    add_table_caption(doc, "Table 3.3: Database schema and furniture catalog data dictionary")
    d_headers = ["Field Name", "Data Type", "Unit / Format", "Description & Constraints"]
    d_rows = [
        ("item_id", "Integer", "Unique Key", "Primary key identifying the catalog furniture item."),
        ("name", "String", "Alphanumeric", "Full commercial product name (e.g., 'Modern Living Room Couch')."),
        ("category", "Enum / String", "sofa | chair | desk", "Product classification for semantic filtering."),
        ("width_cm", "Float", "Centimeters", "Physical lateral width along the primary orientation axis."),
        ("depth_cm", "Float", "Centimeters", "Physical front-to-back depth dimension."),
        ("height_cm", "Float", "Centimeters", "Physical vertical height from floor to top edge."),
        ("min_clearance_cm", "Float", "Centimeters", "Clearance setting used by the project's furniture fit check."),
        ("model_url", "String", "Relative URI / URL", "File path to the glTF binary asset (.glb)."),
        ("point_A .. point_D", "Vector3", "Meters (X, Y, Z)", "Physical world-space coordinates of the 4 user-placed floor pins."),
        ("measured_width_cm", "Float", "Centimeters", "Euclidean distance between Point A and Point B."),
        ("measured_depth_cm", "Float", "Centimeters", "Euclidean distance between Point B and Point C."),
        ("match_score", "Integer", "Percentage (0–100%)", "Relative score used to rank items according to configured measures.")
    ]
    t_dd = doc.add_table(rows=len(d_rows) + 1, cols=4)
    t_dd.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_dd, color="CBD5E1")
    for c_idx, h_text in enumerate(d_headers):
        cell = t_dd.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 30, 30)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(d_rows):
        row = t_dd.rows[r_idx + 1]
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

    add_h3("3.2.3 Functional Requirements Description (F-1 to F-8)")
    add_p(
        "The system's functional architecture is divided into eight discrete requirements (F-1 through F-8). "
        "Table 3.4 outlines the functional requirements traceability matrix:"
    )

    # Table 3.4
    add_table_caption(doc, "Table 3.4: Functional requirements traceability matrix (Function ID F-1 to F-8)")
    f_headers = ["Req ID", "Functional Module", "Operational Description", "Priority"]
    f_rows = [
        ("F-1", "Floor Surface Tracking", "Use the supported AR platform to detect horizontal floor surfaces and display a reticle for point placement.", "Mandatory"),
        ("F-2", "Point A Placement", "Upon user shutter trigger, the system shall instantiate Pin A at the current floor reticle position in physical world coordinates.", "Mandatory"),
        ("F-3", "Live Perimeter Stretching", "The system shall render a real-time yellow glowing measurement line stretching from the last placed point to the reticle with live cm text.", "Mandatory"),
        ("F-4", "Sequential Boundary (B, C, D)", "The system shall allow sequential pinning of Points B, C, and D, closing the 4-line perimeter loop at Point D with green line coloring.", "Mandatory"),
        ("F-5", "Spatial Recommendation Engine", "After the boundary is marked, compare its estimated dimensions with catalog dimensions, calculate the configured fit measures, and rank the items.", "Mandatory"),
        ("F-6", "In-Camera Filter Carousel", "The system shall reveal a horizontal Snapchat-style filter bar at the bottom of the camera view showing product icons and match % badges.", "Mandatory"),
        ("F-7", "1:1 Scale Model Spawning", "When the user selects an item, display its 3D model at the scale configured for that asset, centered within the marked boundary.", "Mandatory"),
        ("F-8", "Physical AR Anchor Lock", "When the user selects “Lock in Room,” use the platform’s anchor feature to maintain the model’s estimated position while tracking is available.", "Mandatory")
    ]
    t_fr = doc.add_table(rows=len(f_rows) + 1, cols=4)
    t_fr.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_fr, color="CBD5E1")
    for c_idx, h_text in enumerate(f_headers):
        cell = t_fr.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 30, 30)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(f_rows):
        row = t_fr.rows[r_idx + 1]
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 35, 35, 30, 30)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 3] else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(8.5)
            if c_idx == 0:
                r.bold = True

    add_p(
        "Figure 3.2 illustrates the complete end-to-end operational sequence diagram of the boundary measurement and recommendation pipeline:"
    )

    add_figure_image(
        doc,
        "extracted_images/image6.png",
        "Figure 3.2: Sequence diagram of the point-by-point boundary measurement process"
    )

    add_h3("3.2.4 Non-Functional Requirements")
    add_bullet("Rendering Performance", "The AR camera viewport shall maintain a sustained frame rate of 55 to 60 FPS on mid-range Android mobile devices.")
    add_bullet("Measurement Precision", "Average metric distance error shall remain under 1.5 cm across standard residential dimensions (0.5 m to 3.0 m).")
    add_bullet("Recommendation Latency", "The recommendation engine shall compute clearances and rank catalog items within 15 milliseconds of Point D closure.")
    add_bullet("Usability & Learnability", "The application shall be fully operable by first-time users without training, achieving an SUS score above 80.")
    add_bullet("Memory & Thermal Envelope", "Peak heap allocation shall not exceed 250 MB, and device surface temperature shall remain under 40°C during 30-minute sessions.")

    add_h3("3.2.5 Detailed Use Case Specifications")
    add_p(
        "Table 3.5 provides the formal use case specifications detailing actors, preconditions, operational flows, and exceptions "
        "for each core interaction module:"
    )

    # Table 3.5
    add_table_caption(doc, "Table 3.5: Detailed use case specifications for core system interaction workflows")
    uc_headers = ["Use Case ID & Name", "Actor & Preconditions", "Main Interaction Flow", "Postconditions & Exceptions"]
    uc_rows = [
        ("UC-01: Surface Detection and Floor Lock",
         "Actor: End User\nPrecondition: Camera permission granted; WebXR/ARCore session active.",
         "1. User points the phone at a floor.\n2. The AR platform detects a horizontal surface.\n3. A reticle appears for placing points.\n4. If tracking is weak, the app can prompt the user to move the phone or improve lighting.",
         "Postcondition: Reticle ready for coordinate pinning.\nException: Poor texture/low light triggers 'Move camera slowly' prompt."),
        ("UC-02: 4-Point Boundary Pinning",
         "Actor: End User\nPrecondition: Reticle locked to floor; Corner A unpinned.",
         "1. User marks Corner A.\n2. User moves the phone toward the next corner while the app shows the changing distance.\n3. User marks B, C, and D in order.\n4. The app closes the boundary and displays its estimated dimensions.",
         "Postcondition: Boundary locked in emerald green; metric dimensions displayed.\nException: Accidental tap within 10 cm is rejected."),
        ("UC-03: Architectural Recommendation",
         "Actor: Spatial Recommendation Engine (System)\nPrecondition: Boundary polygon successfully closed.",
         "1. The system reads the estimated boundary dimensions.\n2. It checks each catalog item in its listed orientation and with width/depth swapped.\n3. It calculates the project-configured fit measures.\n4. It ranks the items and labels items that do not fit.",
         "Postcondition: A ranked list is displayed.\nException: An item that does not fit in either orientation is labeled “Too Large.”"),
        ("UC-04: In-Camera Carousel & 3D Staging",
         "Actor: End User\nPrecondition: Recommendation list computed; camera HUD active.",
         "1. Snapchat-style carousel slides in at bottom of camera view.\n2. User swipes horizontally to inspect recommended furniture pieces.\n3. User taps preferred item badge.\n4. Normalized 3D GLB model instantiates at configured model scale centered inside boundary.",
         "Postcondition: 3D model visible inside physical boundary.\nException: Model loading error falls back to wireframe bounding cube."),
        ("UC-05: 6-DOF Physical World Anchor Lock",
         "Actor: End User\nPrecondition: 3D furniture model placed on floor.",
         "1. User reviews the model position.\n2. User selects “Lock in Room.”\n3. The app creates an AR anchor using the selected platform.\n4. User can move around the model while tracking remains available.",
         "Postcondition: The app uses the anchor to maintain the model’s estimated position.\nException: Tracking loss may require the user to scan the area again.")
    ]
    t_uc = doc.add_table(rows=len(uc_rows) + 1, cols=4)
    t_uc.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_uc, color="CBD5E1")
    for c_idx, h_text in enumerate(uc_headers):
        cell = t_uc.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 30, 30)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, r_data in enumerate(uc_rows):
        row = t_uc.rows[r_idx + 1]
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
