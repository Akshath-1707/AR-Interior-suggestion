# -*- coding: utf-8 -*-
"""Chapter 1: Introduction - Content and Sections"""

def add_chapter_1(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, add_figure_image, add_table_caption):
    add_h1("CHAPTER 1: INTRODUCTION")

    add_h2("1.1 Overview and Background")
    add_p(
        "In modern living and working spaces, interior design plays a vital role in comfort, personal productivity, and "
        "spatial aesthetics. Whether moving into a new apartment, renovating an existing home, or arranging an office floor, "
        "individuals and businesses continually face the practical challenge of deciding which furniture pieces to buy and how "
        "to arrange them in a given room. The global furniture and home furnishings market is a multi-hundred billion dollar industry, "
        "with an increasing percentage of purchases occurring online through e-commerce websites and digital retail platforms. "
        "However, unlike smaller consumer goods such as electronics or apparel, furniture items are large, heavy, expensive to ship, "
        "and fundamentally dependent on the physical geometry of the physical space they occupy."
    )
    add_p(
        "Despite rapid technological advancements in e-commerce, the typical consumer workflow for purchasing furniture has remained "
        "largely unchanged for decades. A consumer browses online catalogs, views static two-dimensional photographs taken in idealized, "
        "professionally styled studio environments, and reads listed product dimensions such as length, width, and height in centimeters or inches. "
        "The customer then attempts to measure their own room using a physical metal tape measure, manually visualize whether the item will fit, "
        "and mentally estimate whether there will be sufficient open floor space left over for doors to swing, chairs to pull back, and "
        "people to walk through comfortably. This manual process is mentally demanding, prone to calculation errors, and fails to give "
        "a realistic impression of scale, proportion, and visual harmony."
    )
    add_p(
        "Consequently, one of the most persistent issues in furniture retail is the exceptionally high rate of product returns, "
        "often exceeding thirty to forty percent for bulky items. In the vast majority of cases, the return is not caused by a manufacturing "
        "defect or poor material quality, but by an everyday spatial misjudgment: the couch turns out to be too wide for the living room corner, "
        "the dining table blocks an essential walkway, or the desk overwhelms a compact bedroom. In addition to creating frustration for consumers, "
        "these returns incur massive financial costs for retailers in two-way shipping, repackaging, and inventory depreciation, while also "
        "generating unnecessary carbon emissions from freight transportation."
    )
    add_p(
        "At the same time, mobile consumer technology has undergone an unprecedented revolution. Everyday smartphones now possess high-resolution "
        "cameras, specialized graphics processing units (GPUs), and highly sensitive Inertial Measurement Units (IMUs) composed of hardware "
        "accelerometers and gyroscopes. With the advent of mobile Augmented Reality (AR) platforms—such as Google ARCore on Android and Apple ARKit "
        "on iOS, alongside open web standards like the WebXR Device API—smartphones have transformed into powerful spatial computing devices. "
        "Rather than treating a camera stream as a flat grid of pixels, these spatial computing frameworks can analyze the physical world, "
        "detect flat surfaces such as floors and walls, understand device motion in three-dimensional space, and superimpose digital 3D models into "
        "the real environment at true one-to-one metric scale."
    )

    add_callout(
        "Core Philosophy: Transforming furniture shopping from static guessing into an interactive, real-time spatial experience "
        "where the smartphone camera measures the room, intelligent rules evaluate walkway clearances, and true-scale 3D models appear directly "
        "on the floor before a single rupee is spent.",
        "PROJECT VISION"
    )

    add_h2("1.2 Motivation and Necessity")
    add_p(
        "The primary motivation behind this project arises from the clear gap between available spatial technology and everyday consumer needs. "
        "While Augmented Reality has been popularized through mobile games and entertaining facial filters on platforms like Snapchat and Instagram, "
        "its immense practical potential for solving real-world spatial planning problems remains largely underutilized by ordinary consumers. "
        "Several critical problems highlight the necessity of an automated, AR-based interior suggestion system:"
    )

    add_bullet(
        "Human Inability to Visualize 3D Scale from 2D Pictures",
        "Cognitive psychology research shows that humans struggle to accurately translate abstract numerical measurements (e.g., 180 cm × 85 cm) "
        "into an accurate spatial perception within an empty room. A sofa that appears modest in a large showroom or on a smartphone screen often "
        "dominates a compact apartment room in an unintended way."
    )
    add_bullet(
        "Inconvenience and Inaccuracy of Physical Tape Measures",
        "Traditional metal tape measures require two people for measuring long distances, easily bend or snap over distance, and are awkward to "
        "manipulate around existing furniture or tight wall corners. Furthermore, a single linear distance measurement does not communicate "
        "the area footprint or perimeter boundary of a space."
    )
    add_bullet(
        "Lack of Automated Walkway Clearance Assessment",
        "Even when consumers measure room dimensions, they often fail to account for circulation space required for human comfort. Architectural "
        "standards (such as Neufert planning metrics) recommend minimum clearances of 45 cm to 75 cm around primary furniture. Existing shopping apps "
        "do not warn users when a piece of furniture violates these circulation thresholds."
    )
    add_bullet(
        "High Friction and Abandonment of Native AR App Downloads",
        "Most existing AR shopping experiences require downloading massive native applications (often 100 MB to 300 MB) from app stores. "
        "Casual shoppers frequently abandon the experience rather than installing a heavy app for a one-time room planning session. "
        "A lightweight, web-accessible AR solution that runs directly in mobile browsers eliminates this entry barrier."
    )

    add_p(
        "Figure 1.1 illustrates the contrast between the traditional manual furniture selection process and the interactive Augmented Reality "
        "workflow proposed in this project."
    )

    add_figure_image(
        doc,
        "extracted_images/image2.png",
        "Figure 1.1: Comparison of the manual and AR-based furniture selection process"
    )

    add_h2("1.3 Problem Statement")
    add_p(
        "Traditional interior design and furniture selection processes rely on manual, error-prone measurement tools and static two-dimensional "
        "visualizations, resulting in frequent spatial miscalculations, cramped living spaces, and elevated e-commerce product return rates. "
        "Existing mobile Augmented Reality solutions either function merely as isolated 3D model viewers without spatial context, require "
        "expensive proprietary LiDAR hardware, or fail to provide intelligent, automated recommendations based on measured room boundaries."
    )
    add_p(
        "Therefore, the problem addressed by this project is to develop an accessible, intuitive, and markerless mobile Augmented Reality "
        "interior planning system that empowers users to directly measure a physical four-point floor boundary using their smartphone camera, "
        "automatically computes exact metric dimensions and walkway clearances, generates ranked furniture suggestions based on architectural "
        "ergonomic standards, and renders accurately scaled 3D models anchored permanently in real physical space."
    )

    add_h2("1.4 Objectives of the Project")
    add_p(
        "To systematically address the stated problem, the project is structured around five clear, measurable technical objectives:"
    )
    add_bullet(
        "Objective 1: Accurate Markerless Floor Plane Tracking",
        "Implement robust horizontal surface detection using mobile Visual-Inertial Odometry (VIO) via Google ARCore and the WebXR Device API, "
        "enabling the smartphone camera to identify floor planes in diverse domestic environments without needing printed visual markers."
    )
    add_bullet(
        "Objective 2: Interactive Point-by-Point Boundary Measurement (A→B→C→D)",
        "Develop an intuitive on-screen measuring interface allowing the user to drop four consecutive floor pins (Corner A, B, C, and D) "
        "to form a closed polygon boundary, computing live edge distances, enclosed floor area, and orientation in real physical centimeters."
    )
    add_bullet(
        "Objective 3: Multi-Criteria Architectural Recommendation Engine",
        "Design and implement an automated spatial scoring algorithm based on Neufert interior architectural standards that evaluates catalog "
        "furniture items against measured boundaries, balancing walkway clearance (50%), floor area utilization (30%), and geometric aspect ratio (20%), "
        "including two-way orientation optimization."
    )
    add_bullet(
        "Objective 4: In-Camera Snapchat-Style AR Staging & Filter Carousel",
        "Create an engaging, zero-friction in-camera user interface featuring a horizontal filter carousel at the bottom of the viewfinder, "
        "allowing users to swipe through ranked suggestions and instantly spawn 3D furniture models at true 1:1 scale inside the measured room space."
    )
    add_bullet(
        "Objective 5: Absolute World-Space Physical Anchoring",
        "Ensure that all placed measurement pins, boundary perimeter lines, and staged 3D furniture models remain permanently fixed at their "
        "physical real-world coordinates using 6-DOF spatial anchors, allowing users to move freely around the room in 360 degrees without visual drift."
    )

    add_h2("1.5 Scope and Applicability")
    add_p(
        "The scope of this project encompasses both technological research in mobile Augmented Reality and practical application in consumer interior planning. "
        "The system is designed with dual-platform compatibility: a browser-based WebXR web application running on modern Android smartphones through Google Chrome, "
        "and a companion native Android APK built using Unity and AR Foundation for dedicated offline demonstrations and presentations."
    )
    add_p(
        "The primary areas of applicability include:"
    )
    add_bullet(
        "Residential Home Furnishing",
        "Empowering tenants and homeowners to evaluate whether living room couches, dining sets, or bedroom study desks will fit into their specific room layouts "
        "before making a purchase."
    )
    add_bullet(
        "E-Commerce Retail Integration",
        "Providing furniture manufacturers and online retail portals with an interactive AR feature plugin that reduces customer return rates and "
        "increases purchase confidence."
    )
    add_bullet(
        "Interior Architecture and Space Planning",
        "Serving as a rapid, on-site conceptualization tool for interior designers and architects during preliminary client consultations to visually demonstrate "
        "furniture placement and circulation paths."
    )

    add_h2("1.6 Organization of the Report")
    add_p(
        "The remainder of this report is organized into six chapters in accordance with university guidelines:"
    )
    add_bullet(
        "Chapter 2: Literature Survey",
        "Reviews foundational research in spatial computing, Visual-Inertial Odometry, mobile AR frameworks (ARCore, WebXR), and analyzes commercial interior tools."
    )
    add_bullet(
        "Chapter 3: Problem Definition & SRS",
        "Specifies problem boundaries, hardware and software environments, data dictionary, and functional requirements (F-1 to F-8)."
    )
    add_bullet(
        "Chapter 4: System Design & Implementation",
        "Presents the architecture, 4-point boundary solver math, spatial clearance scoring algorithm, 3D asset normalizer, and development timeline."
    )
    add_bullet(
        "Chapter 5: Performance Analysis & Testing",
        "Presents output screens, metric accuracy trials vs. laser meters, frame rate benchmarks, test case logs, and usability evaluation."
    )
    add_bullet(
        "Chapter 6: Conclusions & Future Scope",
        "Synthesizes major achievements and outlines future expansions including LiDAR surface meshing and cloud catalog syncing."
    )
    add_p("The report concludes with academic References formatted in alphabetical order, Acknowledgements, and technical Appendices.")
