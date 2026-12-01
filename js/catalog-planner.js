// ====================================================
// FOCUS ON USER'S 3 AVAILABLE MODELS WITH ACCURATE SIZES
// ====================================================
const catalog = [
  {
    id: 1,
    name: "Modern Living Room Couch",
    short_name: "Modern Couch",
    icon: "🛋️",
    category: "sofa",
    width_cm: 180,
    depth_cm: 85,
    height_cm: 75,
    model_url: "models/couch.glb",
    description: "Full-size modern living room sofa with deep comfort seating."
  },
  {
    id: 2,
    name: "Ergonomic Office Chair",
    short_name: "Office Chair",
    icon: "🪑",
    category: "chair",
    width_cm: 65,
    depth_cm: 65,
    height_cm: 95,
    model_url: "models/chair.glb",
    description: "Ergonomic swivel desk chair with lumbar contour."
  },
  {
    id: 3,
    name: "Adjustable Workstation Desk",
    short_name: "Workstation Desk",
    icon: "🖥️",
    category: "desk",
    width_cm: 135,
    depth_cm: 65,
    height_cm: 75,
    model_url: "models/desk.glb",
    description: "Spacious computer workstation table with heavy-duty frame."
  }
];

let lockedItems = [];

// ====================================================
// HIGH-ACCURACY MULTI-FACTOR SPATIAL CLEARANCE ALGORITHM
// 50% Walkway Clearance + 30% Area Utilization + 20% Aspect Match
// ====================================================
function getRecommendations(availW, availD, cat) {
  return catalog.map(item => {
    // 1. Filter Category if specified
    if (cat && item.category !== cat) {
      return { ...item, fits: false, match_score: 0, reason: "Category filtered out" };
    }

    // 2. Check 2-Way Orientation Fit (Direct vs 90° Rotated)
    const directFit = (item.width_cm <= availW && item.depth_cm <= availD);
    const rotatedFit = (item.depth_cm <= availW && item.width_cm <= availD);
    const fits = directFit || rotatedFit;

    if (!fits) {
      const excessW = Math.max(0, Math.min(item.width_cm - availW, item.depth_cm - availW));
      const excessD = Math.max(0, Math.min(item.depth_cm - availD, item.width_cm - availD));
      const excess = Math.max(excessW, excessD);
      return {
        ...item,
        fits: false,
        match_score: 0,
        rotated: false,
        clearance: 0,
        reason: `Exceeds space by ${excess} cm (Requires min ${item.width_cm} × ${item.depth_cm} cm)`
      };
    }

    // Choose best orientation
    const isRotated = (!directFit && rotatedFit);
    const effW = isRotated ? item.depth_cm : item.width_cm;
    const effD = isRotated ? item.width_cm : item.depth_cm;

    const clearanceW = (availW - effW) / 2;
    const clearanceD = (availD - effD) / 2;
    const meanClearance = (clearanceW + clearanceD) / 2;

    // A. Walkway Clearance Score (50%) - Neufert Interior Standard (25-45 cm is 100% optimal)
    let clearanceScore = 1.0;
    if (meanClearance < 10) {
      clearanceScore = Math.max(0.15, (meanClearance / 10) * 0.4); // Cramped penalty
    } else if (meanClearance < 20) {
      clearanceScore = 0.4 + ((meanClearance - 10) / 10) * 0.45;
    } else if (meanClearance <= 45) {
      clearanceScore = 1.0; // 100% ideal walkway clearance
    } else {
      // Under-utilization penalty if clearance is excessively large (>45cm)
      clearanceScore = Math.max(0.40, 1.0 - ((meanClearance - 45) / 100) * 0.55);
    }

    // B. Area Utilization Ratio (30%) - Ideal footprint coverage is 55% - 75%
    const spaceArea = availW * availD;
    const itemArea = effW * effD;
    const areaRatio = itemArea / spaceArea;
    const areaScore = Math.max(0.2, 1.0 - Math.abs(areaRatio - 0.65) * 1.8);

    // C. Aspect Ratio Alignment (20%)
    const spaceAspect = Math.max(availW, availD) / Math.max(1, Math.min(availW, availD));
    const itemAspect = Math.max(effW, effD) / Math.max(1, Math.min(effW, effD));
    const aspectScore = Math.max(0.3, 1.0 - Math.min(1.0, Math.abs(spaceAspect - itemAspect) / 2.0));

    // Final Composite Score (Normalized 20% - 98%)
    let totalScore = Math.round((0.50 * clearanceScore + 0.30 * areaScore + 0.20 * aspectScore) * 100);
    totalScore = Math.min(98, Math.max(25, totalScore));

    return {
      ...item,
      fits: true,
      rotated: isRotated,
      match_score: totalScore,
      clearance: Math.round(meanClearance),
      clearance_w: Math.round(clearanceW),
      clearance_d: Math.round(clearanceD),
      area_coverage: Math.round(areaRatio * 100),
      reason: `Fits with ${Math.round(meanClearance)} cm walkway clearance (${Math.round(areaRatio * 100)}% space coverage)`
    };
  }).sort((a, b) => b.match_score - a.match_score);
}

// Toggle Lock Item in Place
window.toggleLock = function(id, name) {
  const idx = lockedItems.findIndex(i => i.id === id);
  if (idx >= 0) {
    lockedItems.splice(idx, 1);
  } else {
    lockedItems.push({ id, name });
  }
  updateLockedUI();
};

function updateLockedUI() {
  document.getElementById('lockedCount').innerText = `${lockedItems.length} items`;
  const tray = document.getElementById('stagedChips');
  if (lockedItems.length === 0) {
    tray.innerHTML = '<span style="font-size: 0.75rem; color: var(--text-muted);">No items locked yet</span>';
  } else {
    tray.innerHTML = lockedItems.map(item => `
      <div class="staged-chip">🔒 ${item.name}</div>
    `).join('');
  }

  document.querySelectorAll('.btn-lock').forEach(btn => {
    const itemId = parseInt(btn.getAttribute('data-id'));
    const isLocked = lockedItems.some(i => i.id === itemId);
    if (isLocked) {
      btn.classList.add('locked');
      btn.innerHTML = '🔒 Locked In Place';
    } else {
      btn.classList.remove('locked');
      btn.innerHTML = '📍 Lock Position';
    }
  });
}

// Form Submit Handler
document.getElementById('recommendForm').addEventListener('submit', (e) => {
  e.preventDefault();
  const w = parseFloat(document.getElementById('width').value);
  const d = parseFloat(document.getElementById('depth').value);
  const cat = document.getElementById('category').value;

  const results = getRecommendations(w, d, cat);
  const container = document.getElementById('resultsList');

  container.innerHTML = results.map((item) => {
    const isLocked = lockedItems.some(i => i.id === item.id);
    const badgeClass = !item.fits ? 'oversized' : (item.match_score < 60 ? 'cramped' : '');
    const badgeText = !item.fits ? '❌ Too Large' : `✓ ${item.match_score}% Match`;

    return `
      <div class="item-card">
        <div>
          <span class="score-badge ${badgeClass}">${badgeText}</span>
          <h3 class="item-name">${item.name}</h3>
          <div class="item-dimensions">
            Size: ${item.width_cm} × ${item.depth_cm} × ${item.height_cm} cm
          </div>
          <div class="item-explanation">
            ${item.reason}
          </div>
          <div class="item-actions">
            ${item.fits ? `
              <button type="button" class="btn-lock ${isLocked ? 'locked' : ''}" data-id="${item.id}" onclick="toggleLock(${item.id}, '${item.name}')">
                ${isLocked ? '🔒 Locked In Place' : '📍 Lock Position'}
              </button>
            ` : `<span style="font-size:0.75rem; color:#ef4444; font-weight:600;">Increase measured boundary to fit</span>`}
          </div>
        </div>

        <div class="model-viewport">
          <model-viewer 
            src="${item.model_url}" 
            alt="${item.name}" 
            ar 
            ar-modes="webxr scene-viewer quick-look" 
            camera-controls 
            bounds="tight" 
            shadow-intensity="1" 
            auto-rotate>
            <button slot="ar-button" class="ar-launch-btn">📱 VIEW IN AR</button>
          </model-viewer>
        </div>
      </div>
    `;
  }).join('');
});

// 2D Ruler Canvas (4-point polygon A -> B -> C -> D)
const canvas = document.getElementById('rulerCanvas');
const ctx = canvas.getContext('2d');
let pA = { x: 35, y: 30, label: "A" };
let pB = { x: 235, y: 30, label: "B" };
let pC = { x: 235, y: 115, label: "C" };
let pD = { x: 35, y: 115, label: "D" };
let draggingPoint = null;

function drawRuler() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  ctx.strokeStyle = "#e2e8f0";
  for (let x = 0; x < canvas.width; x += 20) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
  }
  for (let y = 0; y < canvas.height; y += 20) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
  }

  ctx.beginPath();
  ctx.moveTo(pA.x, pA.y);
  ctx.lineTo(pB.x, pB.y);
  ctx.lineTo(pC.x, pC.y);
  ctx.lineTo(pD.x, pD.y);
  ctx.closePath();

  ctx.fillStyle = "rgba(16, 185, 129, 0.08)";
  ctx.fill();

  ctx.strokeStyle = "#0f172a";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  [pA, pB, pC, pD].forEach((p) => {
    ctx.fillStyle = "#0f172a";
    ctx.beginPath();
    ctx.arc(p.x, p.y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 9px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(p.label, p.x, p.y);
  });

  let wPx = Math.hypot(pB.x - pA.x, pB.y - pA.y);
  let dPx = Math.hypot(pC.x - pB.x, pC.y - pB.y);
  let wCm = Math.round(wPx * 0.95);
  let dCm = Math.round(dPx * 0.95);

  document.getElementById('width').value = Math.max(50, wCm);
  document.getElementById('depth').value = Math.max(40, dCm);

  ctx.fillStyle = "#0f172a";
  ctx.font = "bold 10px sans-serif";
  ctx.fillText(`${wCm} cm (A→B)`, (pA.x + pB.x) / 2, (pA.y + pB.y) / 2 - 8);
  ctx.fillText(`${dCm} cm (B→C)`, (pB.x + pC.x) / 2 + 15, (pB.y + pC.y) / 2);
}

canvas.addEventListener('mousedown', (e) => {
  const rect = canvas.getBoundingClientRect();
  const x = (e.clientX - rect.left) * (canvas.width / rect.width);
  const y = (e.clientY - rect.top) * (canvas.height / rect.height);
  [pA, pB, pC, pD].forEach(p => {
    if (Math.hypot(x - p.x, y - p.y) < 18) draggingPoint = p;
  });
});

window.addEventListener('mouseup', () => { 
  if (draggingPoint) {
    draggingPoint = null;
    document.getElementById('recommendForm').dispatchEvent(new Event('submit'));
  }
});

canvas.addEventListener('mousemove', (e) => {
  if (!draggingPoint) return;
  const rect = canvas.getBoundingClientRect();
  draggingPoint.x = Math.max(15, Math.min(canvas.width - 25, (e.clientX - rect.left) * (canvas.width / rect.width)));
  draggingPoint.y = Math.max(15, Math.min(canvas.height - 20, (e.clientY - rect.top) * (canvas.height / rect.height)));
  drawRuler();
});

canvas.addEventListener('touchmove', (e) => {
  e.preventDefault();
  const touch = e.touches[0];
  const rect = canvas.getBoundingClientRect();
  const x = (touch.clientX - rect.left) * (canvas.width / rect.width);
  const y = (touch.clientY - rect.top) * (canvas.height / rect.height);
  if (!draggingPoint) {
    [pA, pB, pC, pD].forEach(p => {
      if (Math.hypot(x - p.x, y - p.y) < 25) draggingPoint = p;
    });
  }
  if (draggingPoint) {
    draggingPoint.x = Math.max(15, Math.min(canvas.width - 25, x));
    draggingPoint.y = Math.max(15, Math.min(canvas.height - 20, y));
    drawRuler();
  }
});

canvas.addEventListener('touchend', () => {
  draggingPoint = null;
  document.getElementById('recommendForm').dispatchEvent(new Event('submit'));
});

