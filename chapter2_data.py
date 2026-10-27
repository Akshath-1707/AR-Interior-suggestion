# -*- coding: utf-8 -*-
"""Chapter 2: Literature Survey - Content, Sections, Figures, and Comparative Table"""

from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def add_chapter_2(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, 
                  set_cell_background, set_cell_margins, set_table_borders,
                  add_figure_image, add_table_caption):
    add_h1("CHAPTER 2: LITERATURE SURVEY")

    add_h2("2.1 Evolution of Mobile Augmented Reality")
    add_p(
        "Augmented Reality (AR) is a technology that superimposes computer-generated digital information—such as three-dimensional objects, "
        "textual annotations, and graphical interfaces—directly onto a user's real-time view of the physical world. Unlike Virtual Reality (VR), "
        "which completely immerses the user in an artificial, synthetic digital environment and blocks out physical surroundings, Augmented Reality "
        "preserves the user's perception of physical reality and enhances it with interactive contextual data [1], [2]."
    )
    add_p(
        "Early consumer-facing AR systems in the late 1990s and 2000s relied on 'marker-based tracking', where cameras identified high-contrast "
        "printed 2D patterns (such as black-and-white fiducial markers or QR codes) placed on tables or floors. The software calculated camera position "
        "and orientation solely relative to the known geometry of the printed marker [1]. While computationally lightweight, marker-based systems were "
        "impractical for widespread consumer use because users were required to print physical targets on paper and place them throughout their rooms."
    )
    add_p(
        "The true breakthrough in mobile AR occurred over the past decade with the advent of 'markerless tracking' powered by advanced computer vision algorithms "
        "and mobile hardware acceleration. Modern consumer smartphones now routinely perform Simultaneous Localization and Mapping (SLAM)—a computational problem "
        "where an autonomous device constructs a map of an unknown environment while simultaneously keeping track of its own location within that map [7]. "
        "By analyzing optical flow across consecutive camera video frames and fusing it with high-frequency inertial sensor readings, modern mobile devices "
        "can detect physical floors, walls, and tabletops organically, enabling digital objects to appear resting naturally on real-world surfaces."
    )

    add_h2("2.2 Review of Visual-Inertial Odometry and Surface Tracking")
    add_p(
        "At the core of markerless Augmented Reality lies Visual-Inertial Odometry (VIO) [8]. Understanding how VIO works is essential for appreciating "
        "how a smartphone camera can accurately measure a physical floor without using a traditional ruler or laser rangefinder. VIO combines two complementary "
        "sources of physical data:"
    )
    add_bullet(
        "Visual Feature Tracking (Optical Flow)",
        "As the user moves their smartphone around a room, the camera captures video frames at thirty to sixty frames per second. Computer vision algorithms "
        "identify hundreds of distinct visual feature points in each frame—such as high-contrast tile corners, carpet textures, wood grain knots, or baseboard edges. "
        "By tracking how these feature points shift in screen position across consecutive frames, the system calculates the relative motion of the camera."
    )
    add_bullet(
        "Inertial Sensor Fusion (IMU Tracking)",
        "While camera-based optical flow provides rich spatial information, it operates at relatively low frequencies (30–60 Hz) and can suffer from visual blur "
        "during rapid phone movements or in low-light environments. To compensate, the smartphone's internal Inertial Measurement Unit (IMU)—specifically its "
        "three-axis accelerometer and three-axis gyroscope—samples physical acceleration and angular velocity at very high frequencies (typically 500 to 1000 Hz). "
        "An Extended Kalman Filter (EKF) mathematically fuses the high-speed inertial readings with the optical visual tracking [4], [8]."
    )
    add_p(
        "Figure 2.1 illustrates the operational workflow of Visual-Inertial Odometry, showing how high-frequency inertial sensor readings and "
        "camera optical feature tracking are fused to maintain an accurate 6-DOF device pose."
    )

    add_figure_image(
        doc,
        "extracted_images/image3.png",
        "Figure 2.1: Operating workflow of visual-inertial odometry (VIO), combining camera images and motion sensor readings"
    )

    add_h2("2.3 Analysis of Commercial AR Interior Design Tools")
    add_p(
        "In recent years, several major home retail and technology corporations have released commercial Augmented Reality applications designed "
        "to assist consumers with furniture visualization and room measurement. Analyzing the architectural strengths and functional limitations of these "
        "existing tools highlights the necessity and design novelty of our proposed system:"
    )
    add_bullet(
        "IKEA Place",
        "Pioneered mobile AR shopping using Apple ARKit and Google ARCore [5]. Users select a single 3D catalog item and drop it onto the floor. "
        "However, IKEA Place functions strictly as an isolated asset viewer: it cannot measure custom room boundaries, does not calculate walkway clearances, "
        "and requires downloading a large native mobile application (>150 MB)."
    )
    add_bullet(
        "Apple Measure",
        "A utility application pre-installed on iOS devices that utilizes VIO and LiDAR sensors to measure linear distances between two user-tapped points. "
        "While highly accurate for single linear measurements, Apple Measure is purely a measurement tool; it does not connect measurements to furniture catalogs "
        "or evaluate whether physical furniture pieces will fit within measured dimensions."
    )
    add_bullet(
        "Houzz AR & Wayfair AR",
        "Both platforms allow users to preview catalog items in Augmented Reality. However, items are placed without awareness of room boundaries, "
        "leaving the user to guess whether adequate circulation space remains. Furthermore, both platforms require heavy app installations and account setups."
    )

    add_h2("2.4 Web-Based AR vs. Native Application Frameworks")
    add_p(
        "A central design decision when building mobile AR software is choosing between web-based standards (WebXR) and native mobile application frameworks "
        "(such as Unity AR Foundation). WebXR enables instant browser-based execution without app-store installation [12], while native Unity applications "
        "deliver maximum rendering throughput and offline capability [10]."
    )
    add_p(
        "Figure 2.2 shows how both the WebXR browser path and the native Android Unity path interface with the underlying Google ARCore tracking subsystem."
    )

    add_figure_image(
        doc,
        "extracted_images/image4.png",
        "Figure 2.2: Comparison of the WebXR and native Android paths to ARCore plane detection"
    )

    add_callout(
        "Choice: Our project adopts a dual-platform strategy. We developed both a zero-install WebXR web application for instant, friction-free "
        "consumer access, and a reliable native Unity ARCore APK for high-performance offline presentations and academic defense demonstrations.",
        "DUAL-PLATFORM ARCHITECTURE"
    )

    add_h2("2.5 Identified Research Gaps and Challenges")
    add_p(
        "A rigorous synthesis of existing commercial systems and academic literature reveals three critical research and engineering gaps:"
    )
    add_bullet(
        "Gap 1: Disconnect Between Measurement and Catalog Staging",
        "Existing systems force users to either use a dedicated measurement tool (like Apple Measure) and then manually compare numbers against catalog listings, "
        "or use a catalog viewer (like IKEA Place) that places models blindly without spatial boundary awareness. No unified workflow exists connecting a 4-point "
        "perimeter measurement to an automated furniture suggestion engine."
    )
    add_bullet(
        "Gap 2: Lack of Architectural Walkway Clearance Scoring",
        "Current AR viewers evaluate only binary collisions (can a box fit) rather than ergonomic human circulation. They fail to implement established "
        "architectural planning metrics (such as Neufert standards [9]), leading to overcrowded room previews with unusable walking paths."
    )
    add_bullet(
        "Gap 3: High Installation and Setup Friction",
        "Traditional AR retail solutions demand downloading 150 MB to 200 MB native applications. A zero-install, browser-based WebXR architecture solves "
        "this adoption barrier by delivering spatial computing directly within mobile Chrome."
    )

    add_h2("2.6 Summary Table of Related Work")
    add_p(
        "Table 2.1 provides a systematic feature-by-feature comparison between commercial state-of-the-art applications and our proposed system:"
    )

    # Table 2.1
    add_table_caption(doc, "Table 2.1: Comparison of selected mobile AR and measurement features")
    headers = [
        "Feature / System", "IKEA Place", "Apple Measure", "Houzz AR", "Wayfair AR", "Our Proposed System"
    ]
    rows = [
        ("Markerless Floor Tracking", "Yes (ARCore/ARKit)", "Yes (ARKit/LiDAR)", "Yes (ARKit/ARCore)", "Yes (ARKit/ARCore)", "Yes (WebXR & ARCore)"),
        ("Custom Boundary Measurement", "No (Single Point)", "Yes (Linear Line)", "No", "No", "Yes (4-Point A→B→C→D Polygon)"),
        ("Furniture Fit Ranking", "No", "No", "No", "No", "Yes (Project-defined fit score)"),
        ("Walkway Clearance Check", "No", "No", "No", "No", "Yes (project fit warning)"),
        ("In-Camera Filter Carousel", "No (External Menu)", "No", "No (External Menu)", "No (External Menu)", "Yes (Snapchat-Style In-Camera Tray)"),
        ("Configured Model Scale", "Yes", "Yes", "Partial (as listed)", "Partial (as listed)", "Yes (Auto-Normalized GLB Bounds)"),
        ("Installation Requirement", "Heavy Native App (~150 MB)", "Pre-installed iOS App", "Heavy Native App (~200 MB)", "Heavy Native App (~180 MB)", "Browser-based WebXR + Android APK")
    ]

    t_rel = doc.add_table(rows=len(rows) + 1, cols=6)
    t_rel.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_rel, color="CBD5E1")

    for c_idx, h_text in enumerate(headers):
        cell = t_rel.cell(0, c_idx)
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, 50, 50, 30, 30)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, r_data in enumerate(rows):
        row = t_rel.rows[r_idx + 1]
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, 35, 35, 30, 30)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(8)
            if c_idx == 5:
                r.bold = True
