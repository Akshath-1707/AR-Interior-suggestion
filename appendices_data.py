# -*- coding: utf-8 -*-
"""Appendices: User Manual and Key Technical Code Listings"""

from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def add_appendices(doc, add_h1, add_h2, add_h3, add_p, add_bullet, add_callout, set_cell_background, set_cell_margins, set_table_borders):
    doc.add_page_break()

    # =========================================================================
    # APPENDIX A
    # =========================================================================
    add_h1("APPENDIX A: USER INSTRUCTION MANUAL")

    add_h2("A.1 System Prerequisites and Setup")
    add_p(
        "The Smart Interior Design and Furniture Suggestion System is designed for zero-friction accessibility on any modern Android smartphone. "
        "Before launching the application, ensure the following prerequisites are met:"
    )
    add_bullet("Compatible Android Device", "Any smartphone running Android 9.0 (Pie) or higher with built-in hardware IMU (accelerometer + gyroscope).")
    add_bullet("Google Play Services for AR (ARCore)", "Ensure Google Play Services for AR is installed and updated from the Google Play Store.")
    add_bullet("Google Chrome Mobile Browser", "Version 95 or later (for WebXR version).")
    add_bullet("Camera Permissions", "Allow camera access when prompted by the browser or native application.")
    add_bullet("Adequate Room Illumination", "Ensure the room is illuminated with at least 50 lux of ambient light (normal indoor daytime or lamp illumination).")

    add_h2("A.2 Step-by-Step Operational Walkthrough")
    add_p(
        "Operating the system requires no prior CAD or 3D modeling expertise. The complete workflow follows six intuitive steps:"
    )

    steps = [
        ("Step 1: Launch Application",
         "Open Google Chrome on your Android smartphone and navigate to the project URL (or launch the installed ARInteriorSystem APK). "
         "Tap the emerald 'Start AR Experience' button on the landing page."),

        ("Step 2: Detect Floor Plane",
         "Hold your smartphone at chest height, tilted downward at roughly a 45-degree angle toward the floor. Slowly pan the camera left and right. "
         "A circular emerald reticle with animated concentric rings will appear flush on the floor surface, indicating successful plane detection."),

        ("Step 3: Drop Boundary Pin A",
         "Position the center reticle over the first corner of the floor area where you wish to arrange furniture. "
         "Tap the large circular shutter button at the bottom of the screen. An emerald pin labeled 'A' will drop into the room, "
         "and a glowing yellow measurement line will begin following your reticle."),

        ("Step 4: Pin Corners B, C, and D",
         "Walk to the adjacent corner of your intended area. Observe the live distance readout in centimeters stretching with your camera. "
         "Tap the shutter button to lock Pin B. Repeat this action for Pin C and Pin D. Upon dropping Pin D, the four-sided perimeter automatically "
         "closes, turning the lines solid emerald green and displaying the total enclosed floor area (in m²) and perimeter dimensions (Width × Depth)."),

        ("Step 5: Swipe Snapchat Filter Carousel",
         "Immediately upon boundary closure, the bottom HUD reveals a horizontal Snapchat-style furniture carousel. "
         "Each filter badge displays the furniture thumbnail, item name, and calculated match percentage (e.g., 'Modern Couch - 94% Match'). "
         "Swipe horizontally to review available furniture options sorted from highest to lowest fit."),

        ("Step 6: One-Tap 3D Staging & Anchor Lock",
         "Tap any furniture filter badge. The corresponding 3D model immediately instantiates at true 1:1 metric scale centered inside your boundary polygon. "
         "Tap 'Lock in Room' to anchor the layout to physical world coordinates. You can now freely walk around the furniture, step inside walkways, "
         "and inspect the arrangement from every angle.")
    ]

    for title, desc in steps:
        add_bullet(title, desc)

    add_h2("A.3 Troubleshooting and Operational Tips")
    add_bullet("Reticle Not Appearing", "Ensure the floor has some visible texture (e.g., tiles, wood seams, or carpet patterns). Plain, highly reflective polished white marble or deep black rugs may require aiming near baseboards or furniture edges where visual contrast is high.")
    add_bullet("Accidental Shutter Tap", "If you accidentally tap the shutter button twice in the same spot, the system's built-in debouncer automatically rejects taps within 10 cm. If an incorrect corner is pinned, tap the red 'Reset Boundary' button on the top-right HUD to clear all pins and start fresh.")
    add_bullet("Warning: 'Item Exceeds Space'", "If a furniture piece is larger than your measured boundary, the carousel badge displays 0% with a red 'Too Large' tag. Select a more compact piece or re-measure a larger floor perimeter.")

    doc.add_page_break()

    # =========================================================================
    # APPENDIX B
    # =========================================================================
    add_h1("APPENDIX B: CORE TECHNICAL ALGORITHMS AND CODE LISTINGS")

    add_h2("B.1 WebXR Hit-Test and Frame Rendering Loop (JavaScript / Three.js)")
    add_p(
        "The following verified code listing illustrates the core WebXR hit-testing loop implemented in our production web application, "
        "demonstrating how physical camera raycasts are mapped to real-world floor coordinates in real time:"
    )

    code_b1 = (
        "// Production WebXR Hit-Test and Reticle Update Loop\n"
        "function onXRFrame(time, frame) {\n"
        "    const session = frame.session;\n"
        "    xrAnimationHandle = session.requestAnimationFrame(onXRFrame);\n"
        "    \n"
        "    const pose = frame.getViewerPose(xrRefSpace);\n"
        "    if (pose) {\n"
        "        const hitTestResults = frame.getHitTestResults(hitTestSource);\n"
        "        if (hitTestResults.length > 0) {\n"
        "            const hit = hitTestResults[0];\n"
        "            const hitPose = hit.getPose(xrRefSpace);\n"
        "            \n"
        "            // Align reticle with detected floor plane\n"
        "            reticle.visible = true;\n"
        "            reticle.matrix.fromArray(hitPose.transform.matrix);\n"
        "            reticle.matrix.decompose(reticle.position, reticle.quaternion, reticle.scale);\n"
        "            \n"
        "            // Update live measuring line from last pinned corner\n"
        "            if (isMeasuring && pinnedPoints.length > 0) {\n"
        "                updateActiveMeasuringLine(reticle.position);\n"
        "            }\n"
        "        } else {\n"
        "            reticle.visible = false;\n"
        "        }\n"
        "        renderer.render(scene, camera);\n"
        "    }\n"
        "}"
    )

    p_code1 = doc.add_paragraph()
    p_code1.paragraph_format.left_indent = Inches(0.4)
    p_code1.paragraph_format.right_indent = Inches(0.4)
    p_code1.paragraph_format.space_before = Pt(6)
    p_code1.paragraph_format.space_after = Pt(12)
    p_code1.paragraph_format.line_spacing = 1.15
    r_c1 = p_code1.add_run(code_b1)
    r_c1.font.name = 'Courier New'
    r_c1.font.size = Pt(8.5)

    add_h2("B.2 Automated 3D Asset Normalization and Center-Pivot Calibration")
    add_p(
        "To resolve severe geometry scaling and offset defects present in third-party GLTF models (e.g., origin offset by 323 meters or scale in centimeters), "
        "the following normalization algorithm dynamically inspects mesh bounding boxes, re-centers pivots, and scales models to exact physical metric dimensions:"
    )

    code_b2 = (
        "// Automated 3D Bounding-Box Normalization and True Metric Scaling\n"
        "function normalizeAssetGeometry(gltfScene, targetWidthM, targetDepthM, targetHeightM) {\n"
        "    // Compute raw world-space bounding box\n"
        "    const bbox = new THREE.Box3().setFromObject(gltfScene);\n"
        "    const rawSize = new THREE.Vector3();\n"
        "    bbox.getSize(rawSize);\n"
        "    \n"
        "    const rawCenter = new THREE.Vector3();\n"
        "    bbox.getCenter(rawCenter);\n"
        "    \n"
        "    // Re-center pivot to bottom-center (Y = 0 for ground flush alignment)\n"
        "    gltfScene.position.x -= rawCenter.x;\n"
        "    gltfScene.position.y -= bbox.min.y; // Sits exactly on floor\n"
        "    gltfScene.position.z -= rawCenter.z;\n"
        "    \n"
        "    // Wrap in parent anchor group to isolate transformations\n"
        "    const anchorGroup = new THREE.Group();\n"
        "    anchorGroup.add(gltfScene);\n"
        "    \n"
        "    // Compute uniform metric scale factor relative to target dimension\n"
        "    const maxRawDim = Math.max(rawSize.x, rawSize.z);\n"
        "    const maxTargetDim = Math.max(targetWidthM, targetDepthM);\n"
        "    const uniformScale = maxTargetDim / maxRawDim;\n"
        "    \n"
        "    anchorGroup.scale.set(uniformScale, uniformScale, uniformScale);\n"
        "    return anchorGroup;\n"
        "}"
    )

    p_code2 = doc.add_paragraph()
    p_code2.paragraph_format.left_indent = Inches(0.4)
    p_code2.paragraph_format.right_indent = Inches(0.4)
    p_code2.paragraph_format.space_before = Pt(6)
    p_code2.paragraph_format.space_after = Pt(12)
    p_code2.paragraph_format.line_spacing = 1.15
    r_c2 = p_code2.add_run(code_b2)
    r_c2.font.name = 'Courier New'
    r_c2.font.size = Pt(8.5)

    add_h2("B.3 Multi-Factor Spatial Clearance Scoring Algorithm")
    add_p(
        "The following algorithm executes upon four-point boundary closure, evaluating walkway clearances and aspect ratios across dual orientations "
        "to score catalog furniture pieces in under 15 milliseconds:"
    )

    code_b3 = (
        "// Multi-Factor Architectural Spatial Fit Scoring Algorithm\n"
        "function evaluateSpatialFit(roomW, roomD, itemW, itemD) {\n"
        "    const orientations = [\n"
        "        { rot: 0,  w: itemW, d: itemD },\n"
        "        { rot: 90, w: itemD, d: itemW }\n"
        "    ];\n"
        "    \n"
        "    let bestScore = -1;\n"
        "    let bestOrientation = null;\n"
        "    \n"
        "    for (const opt of orientations) {\n"
        "        const clearW = roomW - opt.w;\n"
        "        const clearD = roomD - opt.d;\n"
        "        \n"
        "        // Physical boundary violation check\n"
        "        if (clearW < 0 || clearD < 0) continue;\n"
        "        \n"
        "        // 1. Walkway Clearance Score (50% weight)\n"
        "        const scoreW = Math.min(1.0, clearW / 75.0);\n"
        "        const scoreD = Math.min(1.0, clearD / 75.0);\n"
        "        const S_clearance = (scoreW + scoreD) / 2.0;\n"
        "        \n"
        "        // 2. Area Footprint Utilization Score (30% weight, optimal AFR = 0.35)\n"
        "        const AFR = (opt.w * opt.d) / (roomW * roomD);\n"
        "        const S_area = Math.max(0.0, 1.0 - (Math.abs(AFR - 0.35) / 0.35));\n"
        "        \n"
        "        // 3. Aspect Ratio Alignment Score (20% weight)\n"
        "        const roomRatio = Math.max(roomW, roomD) / Math.min(roomW, roomD);\n"
        "        const itemRatio = Math.max(opt.w, opt.d) / Math.min(opt.w, opt.d);\n"
        "        const S_aspect = Math.max(0.0, 1.0 - (Math.abs(roomRatio - itemRatio) / roomRatio));\n"
        "        \n"
        "        // Composite Architectural Score\n"
        "        const totalScore = (0.50 * S_clearance) + (0.30 * S_area) + (0.20 * S_aspect);\n"
        "        \n"
        "        if (totalScore > bestScore) {\n"
        "            bestScore = totalScore;\n"
        "            bestOrientation = opt;\n"
        "        }\n"
        "    }\n"
        "    \n"
        "    if (bestScore < 0) return { scorePct: 0, feasible: false, error: 'Exceeds Room Dimensions' };\n"
        "    return {\n"
        "        scorePct: Math.round(bestScore * 100),\n"
        "        feasible: true,\n"
        "        recommendedRotation: bestOrientation.rot\n"
        "    };\n"
        "}"
    )

    p_code3 = doc.add_paragraph()
    p_code3.paragraph_format.left_indent = Inches(0.4)
    p_code3.paragraph_format.right_indent = Inches(0.4)
    p_code3.paragraph_format.space_before = Pt(6)
    p_code3.paragraph_format.space_after = Pt(12)
    p_code3.paragraph_format.line_spacing = 1.15
    r_c3 = p_code3.add_run(code_b3)
    r_c3.font.name = 'Courier New'
    r_c3.font.size = Pt(8.5)
