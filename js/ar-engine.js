// ====================================================
// POINT-BY-POINT BOUNDARY (A -> B -> C -> D) AR ENGINE
// INSTANT EMPTY-FLOOR DETECTION, ZERO-LATENCY RAYCAST,
// REAL-TIME RIBBON MEASURE TAPE, AND ABSOLUTE ANCHORING
// ====================================================
let arContainer = document.getElementById('arViewContainer');
let arVideo = document.getElementById('arVideoFeed');
let threeCanvas = document.getElementById('arThreeCanvas');
let mediaCameraStream = null;

let scene3D, camera3D, renderer3D;
let reticle3D = null;
let reticleOuterRing = null;
let reticlePulseRing = null;

// Floor tracking & smoothing state
let defaultFloorY = -1.25;
let fixedFloorY = -1.25;
let hasCalibratedFloor = false;
let floorCalibSamples = [];
let isFirstReticleFrame = true;
let lastActionTime = 0;
let xrScanStartTime = 0;
let xrTipShown = false;
const rawTargetPos = new THREE.Vector3(0, -1.25, -1.2);
const smoothedReticlePos = new THREE.Vector3(0, -1.25, -1.2);

// Copied XR view & projection matrices for tap raycasting (never keep ephemeral frame references)
let latestXRViewMatrix = null;
let latestXRProjMatrix = null;

// Boundary points & visual 3D geometries
let boundaryPoints = [];
let liveRibbonMesh = null;
let liveRibbonGeom = null;
let lockedPerimeterMesh = null;
let floorPolygonMesh = null;
let pinMeshes = [];

let isBoundaryComplete = false;
let currentSpawnedModel = null;
let activeFurnitureItem = null;

let measuredWidthCm = 0;
let measuredDepthCm = 0;

let xrSession = null;
let xrRefSpace = null;
let xrHitTestSource = null;

const gltfLoader = new THREE.GLTFLoader();
const modelCache = {};

// Toast Notification in AR HUD
let toastTimeout = null;
function showARToast(message, duration = 2400) {
  const toastEl = document.getElementById('arToast');
  if (!toastEl) return;
  toastEl.innerHTML = message;
  toastEl.style.display = 'block';
  toastEl.style.opacity = '1';
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => {
    toastEl.style.opacity = '0';
    setTimeout(() => { toastEl.style.display = 'none'; }, 300);
  }, duration);
}

// Fallback Gyroscope State (stabilized 1:1 rotation with 0.85° shake dead-zone)
let fallbackGyroEnabled = false;
let fallbackDeviceAlpha = 0, fallbackDeviceBeta = 0, fallbackDeviceGamma = 0;
let fallbackBaseAlpha = null;

function handleFallbackDeviceOrientation(e) {
  if (e.alpha === null || e.beta === null || e.gamma === null) return;
  if (fallbackBaseAlpha === null) fallbackBaseAlpha = e.alpha;
  // Normalize alpha delta into [-180, 180] to prevent 0/360 degree wrap jumps
  let deltaAlpha = (e.alpha - fallbackBaseAlpha + 540) % 360 - 180;
  fallbackDeviceAlpha = deltaAlpha;
  fallbackDeviceBeta = e.beta;
  fallbackDeviceGamma = e.gamma;
  fallbackGyroEnabled = true;
}

function updateFallbackCameraFromGyro() {
  if (!fallbackGyroEnabled || !camera3D) return;
  const alpha = THREE.MathUtils.degToRad(fallbackDeviceAlpha);
  const beta = THREE.MathUtils.degToRad(fallbackDeviceBeta);
  const gamma = THREE.MathUtils.degToRad(fallbackDeviceGamma);
  const orient = window.orientation ? THREE.MathUtils.degToRad(window.orientation) : 0;

  const zee = new THREE.Vector3(0, 0, 1);
  const euler = new THREE.Euler();
  const q0 = new THREE.Quaternion();
  const q1 = new THREE.Quaternion(-Math.sqrt(0.5), 0, 0, Math.sqrt(0.5));
  const targetQuat = new THREE.Quaternion();

  euler.set(beta, alpha, -gamma, 'YXZ');
  targetQuat.setFromEuler(euler);
  targetQuat.multiply(q1);
  targetQuat.multiply(q0.setFromAxisAngle(zee, -orient));

  // 0.015 rad (~0.85 deg) dead-zone ignores camera shake while smooth turns stay 1:1
  if (camera3D.quaternion.angleTo(targetQuat) > 0.015) {
    camera3D.quaternion.slerp(targetQuat, 0.18);
  }
}

window.openARMeasureExperience = async function() {
  // Request iOS 13+ Motion/Gyro permission inside user gesture if needed
  if (typeof DeviceOrientationEvent !== 'undefined' && typeof DeviceOrientationEvent.requestPermission === 'function') {
    try { await DeviceOrientationEvent.requestPermission(); } catch (e) {}
  }
  if (navigator.xr && await navigator.xr.isSessionSupported('immersive-ar')) {
    startWebXRPointSession();
  } else {
    startFallbackCameraPointAR();
  }
};

async function startWebXRPointSession() {
  try {
    arContainer.style.display = 'flex';
    arVideo.style.display = 'none';

    try {
      xrSession = await navigator.xr.requestSession('immersive-ar', {
        requiredFeatures: ['hit-test', 'dom-overlay'],
        optionalFeatures: ['anchors'],
        domOverlay: { root: arContainer }
      });
    } catch (reqErr) {
      xrSession = await navigator.xr.requestSession('immersive-ar', {
        requiredFeatures: ['dom-overlay'],
        optionalFeatures: ['hit-test', 'anchors'],
        domOverlay: { root: arContainer }
      });
    }

    initThreeARScene(true);

    xrSession.addEventListener('end', closeARMeasureExperience);

    // Use stable 'local' reference space (never teleports global floor origin mid-session)
    defaultFloorY = -1.25;
    renderer3D.xr.setReferenceSpaceType('local');
    await renderer3D.xr.setSession(xrSession);

    // Use the EXACT same reference space as Three.js renderer to prevent coordinate drift
    xrRefSpace = renderer3D.xr.getReferenceSpace();

    // Standard universal WebXR horizontal surface hit-test source
    xrHitTestSource = null;
    try {
      const viewerSpace = await xrSession.requestReferenceSpace('viewer');
      xrHitTestSource = await xrSession.requestHitTestSource({ space: viewerSpace });
    } catch (err) {
      xrHitTestSource = null;
    }

    renderer3D.setAnimationLoop(renderWebXRPointFrame);

    resetARMeasurement();
    showARToast(xrHitTestSource ? "Aim slowly at floor to lock surface" : "Aim at floor & tap to set Corner A", 2400);
  } catch (err) {
    console.warn("WebXR request failed, falling back to camera AR:", err);
    startFallbackCameraPointAR();
  }
}

async function startFallbackCameraPointAR() {
  try {
    mediaCameraStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1080 } },
      audio: false
    });

    arVideo.srcObject = mediaCameraStream;
    arVideo.style.display = 'block';
    arContainer.style.display = 'flex';

    defaultFloorY = 0.0;
    initThreeARScene(false);
    fallbackGyroEnabled = false;
    fallbackBaseAlpha = null;
    window.addEventListener('deviceorientation', handleFallbackDeviceOrientation);

    const modeBadge = document.getElementById('arModeBadge');
    if (modeBadge) {
      modeBadge.innerText = '2D Cam';
      modeBadge.style.background = 'rgba(251, 191, 36, 0.16)';
      modeBadge.style.color = '#fde68a';
      modeBadge.style.borderColor = 'rgba(251, 191, 36, 0.3)';
    }

    resetARMeasurement();
    requestAnimationFrame(renderFallbackCameraPointFrame);
    showARToast("Standard camera mode — keep feet steady", 3000);
  } catch (err) {
    alert("Camera access denied or unavailable: " + err.message);
    arContainer.style.display = 'none';
  }
}

function initThreeARScene(isWebXR) {
  scene3D = new THREE.Scene();

  camera3D = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.01, 50);

  if (!isWebXR) {
    camera3D.position.set(0, 1.4, 1.8);
    camera3D.lookAt(0, 0, 0);
  }

  // High quality illumination
  const hemiLight = new THREE.HemisphereLight(0xffffff, 0x334155, 1.4);
  hemiLight.position.set(0, 20, 0);
  scene3D.add(hemiLight);

  const dirLight = new THREE.DirectionalLight(0xffffff, 1.2);
  dirLight.position.set(2, 8, 4);
  scene3D.add(dirLight);

  if (!renderer3D) {
    renderer3D = new THREE.WebGLRenderer({ canvas: threeCanvas, antialias: true, alpha: true, powerPreference: "high-performance" });
    renderer3D.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer3D.setSize(window.innerWidth, window.innerHeight);
  }

  renderer3D.xr.enabled = isWebXR;

  // Crisp AR Reticle (Amber while scanning floor, Emerald Green once horizontal floor locked)
  reticle3D = new THREE.Group();

  reticleOuterRing = new THREE.Mesh(
    new THREE.RingGeometry(0.042, 0.052, 36).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide })
  );
  const innerDot = new THREE.Mesh(
    new THREE.CircleGeometry(0.007, 24).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0x34d399, side: THREE.DoubleSide })
  );
  const crossH = new THREE.Mesh(
    new THREE.PlaneGeometry(0.026, 0.002).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide })
  );
  const crossV = new THREE.Mesh(
    new THREE.PlaneGeometry(0.002, 0.026).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide })
  );

  const pulseGeom = new THREE.RingGeometry(0.056, 0.063, 36).rotateX(-Math.PI / 2);
  const pulseMat = new THREE.MeshBasicMaterial({
    color: 0x34d399,
    transparent: true,
    opacity: 0.78,
    side: THREE.DoubleSide
  });
  reticlePulseRing = new THREE.Mesh(pulseGeom, pulseMat);

  reticle3D.add(reticleOuterRing);
  reticle3D.add(innerDot);
  reticle3D.add(crossH);
  reticle3D.add(crossV);
  reticle3D.add(reticlePulseRing);
  reticle3D.visible = true;
  scene3D.add(reticle3D);

  // Pre-allocate persistent Ribbon Measuring Tape Geometry directly in world scene
  liveRibbonGeom = new THREE.BufferGeometry();
  const posBuffer = new Float32Array(12); // 4 vertices * 3 coords
  const indexArray = new Uint16Array([0, 1, 2, 1, 3, 2]);
  liveRibbonGeom.setAttribute('position', new THREE.BufferAttribute(posBuffer, 3));
  liveRibbonGeom.setIndex(new THREE.BufferAttribute(indexArray, 1));

  const ribbonMat = new THREE.MeshBasicMaterial({
    color: 0xfbbf24,
    side: THREE.DoubleSide,
    depthTest: false,
    depthWrite: false
  });
  liveRibbonMesh = new THREE.Mesh(liveRibbonGeom, ribbonMat);
  liveRibbonMesh.frustumCulled = false;
  liveRibbonMesh.renderOrder = 10;
  liveRibbonMesh.visible = false;
  scene3D.add(liveRibbonMesh);
}

function setReticleFloorLockedVisual(isLocked) {
  const col = isLocked ? 0x34d399 : 0xfbbf24;
  if (reticleOuterRing && reticleOuterRing.material) {
    reticleOuterRing.material.color.setHex(isLocked ? 0xffffff : 0xfbbf24);
  }
  if (reticlePulseRing && reticlePulseRing.material) {
    reticlePulseRing.material.color.setHex(col);
  }
}

// ====================================================
// SIMPLE STATIC 'local' FLOOR LOCK AR LOOP
// 1. Waits for genuine horizontal plane hit (normal.y > 0.80) so objects never parallax-float
// 2. Hard-freezes floor Y + world pins at drop time (zero post-drop movement or vertex drift!)
// 3. Smooths reticle XZ with 1.2cm dead-zone (zero hand-tremor shake)
// ====================================================
function renderWebXRPointFrame(timestamp, frame) {
  if (frame && xrRefSpace) {
    const viewerPose = frame.getViewerPose(xrRefSpace);

    if (viewerPose) {
      if (viewerPose.views && viewerPose.views.length > 0) {
        if (!latestXRViewMatrix) latestXRViewMatrix = new Float32Array(16);
        if (!latestXRProjMatrix) latestXRProjMatrix = new Float32Array(16);
        latestXRViewMatrix.set(viewerPose.views[0].transform.matrix);
        latestXRProjMatrix.set(viewerPose.views[0].projectionMatrix);
      }

      const vPos = viewerPose.transform.position;
      const viewerPos = new THREE.Vector3(vPos.x, vPos.y, vPos.z);

      const q = viewerPose.transform.orientation;
      const viewerQuat = new THREE.Quaternion(q.x, q.y, q.z, q.w);
      const camDir = new THREE.Vector3(0, 0, -1).applyQuaternion(viewerQuat);

      const hits = xrHitTestSource ? frame.getHitTestResults(xrHitTestSource) : [];

      // Accept ONLY genuine upward-facing horizontal floor planes (rejects walls, chairs, tabletops)
      let validHitPos = null;
      for (let i = 0; i < hits.length; i++) {
        const pose = hits[i].getPose(xrRefSpace);
        if (!pose) continue;
        const hp = pose.transform.position;
        const ho = pose.transform.orientation;
        const hitNormal = new THREE.Vector3(0, 1, 0).applyQuaternion(new THREE.Quaternion(ho.x, ho.y, ho.z, ho.w));
        if (hitNormal.y < 0.80) continue;

        const pVec = new THREE.Vector3(hp.x, hp.y, hp.z);
        const dist = pVec.distanceTo(viewerPos);
        if (dist >= 0.40 && dist <= 4.8 && hp.y < viewerPos.y - 0.30 && hp.y > viewerPos.y - 2.4) {
          validHitPos = pVec;
          break;
        }
      }

      let hasDirectFloorHit = false;
      if (boundaryPoints.length === 0) {
        if (validHitPos) {
          if (!hasCalibratedFloor) {
            if (floorCalibSamples.length === 0 || Math.abs(validHitPos.y - floorCalibSamples[0]) < 0.08) {
              floorCalibSamples.push(validHitPos.y);
            } else {
              floorCalibSamples = [validHitPos.y];
            }
            if (floorCalibSamples.length >= 3) {
              const sorted = floorCalibSamples.slice().sort((a, b) => a - b);
              fixedFloorY = sorted[1];
              hasCalibratedFloor = true;
              setReticleFloorLockedVisual(true);
              const modeBadge = document.getElementById('arModeBadge');
              if (modeBadge) {
                modeBadge.innerText = '6DoF · Locked';
                modeBadge.style.background = 'rgba(52, 211, 153, 0.14)';
                modeBadge.style.color = '#a7f3d0';
                modeBadge.style.borderColor = 'rgba(52, 211, 153, 0.3)';
              }
              const inst = document.getElementById('arInstructionText');
              if (inst) inst.innerText = 'Locate Corner A';
            } else {
              fixedFloorY = validHitPos.y;
            }
          } else {
            const dy = Math.abs(validHitPos.y - fixedFloorY);
            if (dy > 0.008 && dy < 0.25) {
              fixedFloorY = THREE.MathUtils.lerp(fixedFloorY, validHitPos.y, 0.12);
            }
          }
          rawTargetPos.set(validHitPos.x, fixedFloorY, validHitPos.z);
          hasDirectFloorHit = true;
        } else if (!hasCalibratedFloor && xrHitTestSource && !xrTipShown && (performance.now() - xrScanStartTime > 4000)) {
          xrTipShown = true;
          showARToast("Tip: Aim briefly at a tile seam, baseboard, or shoe to lock floor", 3200);
        }
      } else {
        // Once Corner A is dropped, floor height is PERMANENTLY frozen; keep XZ hit-accurate on same floor plane
        fixedFloorY = boundaryPoints[0].y;
        if (validHitPos && Math.abs(validHitPos.y - fixedFloorY) < 0.14) {
          rawTargetPos.set(validHitPos.x, fixedFloorY, validHitPos.z);
          hasDirectFloorHit = true;
        }
      }

      if (!hasDirectFloorHit) {
        // Smooth 6DoF ray-plane intersection onto current floor plane (retains locked height over plain white tiles)
        if (camDir.y < -0.08) {
          const t = THREE.MathUtils.clamp((fixedFloorY - viewerPos.y) / camDir.y, 0.45, 4.5);
          rawTargetPos.copy(viewerPos).addScaledVector(camDir, t);
        } else {
          const flatDir = new THREE.Vector3(camDir.x, 0, camDir.z);
          if (flatDir.lengthSq() > 0.0001) flatDir.normalize();
          else flatDir.set(0, 0, -1);
          rawTargetPos.set(
            viewerPos.x + flatDir.x * 1.6,
            fixedFloorY,
            viewerPos.z + flatDir.z * 1.6
          );
        }
        rawTargetPos.y = fixedFloorY;
      }

      if (!isBoundaryComplete) {
        if (isFirstReticleFrame) {
          smoothedReticlePos.copy(rawTargetPos);
          isFirstReticleFrame = false;
        } else {
          const horizDist = Math.hypot(rawTargetPos.x - smoothedReticlePos.x, rawTargetPos.z - smoothedReticlePos.z);
          if (horizDist > 0.012) {
            const alpha = horizDist > 0.15 ? 0.30 : 0.18;
            smoothedReticlePos.x = THREE.MathUtils.lerp(smoothedReticlePos.x, rawTargetPos.x, alpha);
            smoothedReticlePos.z = THREE.MathUtils.lerp(smoothedReticlePos.z, rawTargetPos.z, alpha);
          }
        }

        smoothedReticlePos.y = fixedFloorY;
        reticle3D.position.copy(smoothedReticlePos);
        reticle3D.visible = true;
      } else {
        reticle3D.visible = false;
      }

      if (boundaryPoints.length > 0 && boundaryPoints.length < 4 && !isBoundaryComplete) {
        const lastLockedPt = boundaryPoints[boundaryPoints.length - 1];
        updateLiveStretchingRibbon(lastLockedPt, smoothedReticlePos);
      } else {
        if (liveRibbonMesh) liveRibbonMesh.visible = false;
      }
    }
  }

  renderer3D.render(scene3D, camera3D);
}

// Fallback render loop when WebXR is unavailable: uses stabilized gyro so plane stays in room
function renderFallbackCameraPointFrame() {
  if (arContainer.style.display !== 'flex') return;

  updateFallbackCameraFromGyro();
  fixedFloorY = 0.0; // Fallback camera is at (0, 1.4, 1.8), floor is y = 0

  if (!isBoundaryComplete) {
    const camPos = new THREE.Vector3();
    const camDir = new THREE.Vector3();
    camera3D.getWorldPosition(camPos);
    camera3D.getWorldDirection(camDir);

    if (camDir.y < -0.06) {
      const t = THREE.MathUtils.clamp((fixedFloorY - camPos.y) / camDir.y, 0.35, 4.5);
      rawTargetPos.copy(camPos).addScaledVector(camDir, t);
    } else {
      const flatDir = new THREE.Vector3(camDir.x, 0, camDir.z);
      if (flatDir.lengthSq() > 0.0001) flatDir.normalize();
      else flatDir.set(0, 0, -1);
      rawTargetPos.set(camPos.x + flatDir.x * 2.0, fixedFloorY, camPos.z + flatDir.z * 2.0);
    }

    const distToTarget = smoothedReticlePos.distanceTo(rawTargetPos);
    if (isFirstReticleFrame) {
      smoothedReticlePos.copy(rawTargetPos);
      isFirstReticleFrame = false;
    } else if (distToTarget > 0.04) {
      smoothedReticlePos.lerp(rawTargetPos, 0.16);
    }
    smoothedReticlePos.y = fixedFloorY;
    reticle3D.position.copy(smoothedReticlePos);
    reticle3D.visible = true;
  } else {
    reticle3D.visible = false;
  }

  if (boundaryPoints.length > 0 && boundaryPoints.length < 4 && !isBoundaryComplete) {
    updateLiveStretchingRibbon(boundaryPoints[boundaryPoints.length - 1], smoothedReticlePos);
  } else {
    if (liveRibbonMesh) liveRibbonMesh.visible = false;
  }

  renderer3D.render(scene3D, camera3D);
  requestAnimationFrame(renderFallbackCameraPointFrame);
}

// ====================================================
// APPLE MEASURE-STYLE RIBBON TAPE (ANTI-FLUTTER)
// Updates Float32Array directly with 2.6cm width tape
// ====================================================
function updateLiveStretchingRibbon(fromPos, toPos) {
  if (!liveRibbonMesh || !liveRibbonGeom) return;

  const elevatedY = fromPos.y + 0.005;
  const dx = toPos.x - fromPos.x;
  const dz = toPos.z - fromPos.z;
  const dist = Math.hypot(dx, dz);

  if (dist < 0.01) {
    liveRibbonMesh.visible = false;
    return;
  }

  // Calculate perpendicular normal on floor plane for 2.6cm ribbon tape
  const halfWidth = 0.013; // 1.3 cm on each side = 2.6 cm total tape
  const nx = (-dz / dist) * halfWidth;
  const nz = (dx / dist) * halfWidth;

  const pos = liveRibbonGeom.attributes.position.array;
  // V0: fromPos - normal
  pos[0] = fromPos.x - nx; pos[1] = elevatedY; pos[2] = fromPos.z - nz;
  // V1: fromPos + normal
  pos[3] = fromPos.x + nx; pos[4] = elevatedY; pos[5] = fromPos.z + nz;
  // V2: toPos - normal
  pos[6] = toPos.x - nx;   pos[7] = elevatedY; pos[8] = toPos.z - nz;
  // V3: toPos + normal
  pos[9] = toPos.x + nx;   pos[10] = elevatedY; pos[11] = toPos.z + nz;

  liveRibbonGeom.attributes.position.needsUpdate = true;
  liveRibbonGeom.computeBoundingSphere();
  liveRibbonMesh.visible = true;

  // Real-time floating dimension badge in cm
  const distCm = Math.round(dist * 100);
  const dimBadge = document.getElementById('arLiveDim');
  dimBadge.style.display = 'block';
  dimBadge.innerText = `${distCm} cm`;
  dimBadge.style.borderColor = 'rgba(255, 255, 255, 0.24)';
}

// ====================================================
// SHUTTER TRIGGER: A -> B -> C -> D
// Validates 12cm minimum distance, fixes tile teleport bugs
// ====================================================
const pointLabels = ["A", "B", "C", "D"];

window.triggerARPointAction = function(customPos) {
  if (isBoundaryComplete) return;

  const now = performance.now();
  if (now - lastActionTime < 280) return; // Debounce rapid multi-triggers
  lastActionTime = now;

  // Require verified real floor surface lock before placing Corner A in WebXR hit-test mode
  if (xrSession && xrHitTestSource && boundaryPoints.length === 0 && !hasCalibratedFloor) {
    showARToast("Scan the floor slowly until the ring turns green", 2000);
    if (navigator.vibrate) navigator.vibrate([30, 30, 30]);
    return;
  }

  const currentPos = customPos ? customPos.clone() : smoothedReticlePos.clone();

  // Freeze floor elevation permanently at Corner A's calibrated floor height
  if (boundaryPoints.length > 0) {
    currentPos.y = boundaryPoints[0].y;
  } else {
    currentPos.y = fixedFloorY;
    hasCalibratedFloor = true;
  }

  // Check minimum physical distance from last point (prevents jitter / accidental taps)
  if (boundaryPoints.length > 0) {
    const lastPt = boundaryPoints[boundaryPoints.length - 1];
    const distToLast = lastPt.distanceTo(currentPos);
    if (distToLast < 0.12) {
      showARToast("Select a point at least 12 cm away", 1800);
      if (navigator.vibrate) navigator.vibrate([40, 40, 40]);
      return;
    }
  }

  boundaryPoints.push(currentPos);
  const idx = boundaryPoints.length - 1;

  createPermanentWorldPin(currentPos, pointLabels[idx]);

  if (navigator.vibrate) navigator.vibrate(45);
  document.getElementById('btnArReset').style.display = 'inline-flex';

  updateStepUI(idx);
  renderLockedBoundaryLines();

  if (boundaryPoints.length === 4) {
    completeBoundaryAndLock();
  }
};

function updateStepUI(stepIndex) {
  const dots = [document.getElementById('dotA'), document.getElementById('dotB'), document.getElementById('dotC'), document.getElementById('dotD')];

  dots.forEach((dot, i) => {
    dot.classList.remove('active');
    if (i < stepIndex + 1) dot.classList.add('completed');
  });

  if (stepIndex === 0) {
    dots[1].classList.add('active');
    document.getElementById('arInstructionText').innerText = "Locate Corner B";
    showARToast("Corner A set", 1600);
  } else if (stepIndex === 1) {
    dots[2].classList.add('active');
    let distAB = Math.round(boundaryPoints[0].distanceTo(boundaryPoints[1]) * 100);
    document.getElementById('arInstructionText').innerText = `A–B ${distAB} cm · Locate Corner C`;
    showARToast(`Edge A–B measured: ${distAB} cm`, 1800);
  } else if (stepIndex === 2) {
    dots[3].classList.add('active');
    let distBC = Math.round(boundaryPoints[1].distanceTo(boundaryPoints[2]) * 100);
    document.getElementById('arInstructionText').innerText = `B–C ${distBC} cm · Locate Corner D`;
    showARToast(`Edge B–C measured: ${distBC} cm`, 1800);
  }
}

// Permanent 3D World Pin Marker (sleek obsidian disc + ivory rim)
function createPermanentWorldPin(pos, label) {
  const pinGroup = new THREE.Group();
  pinGroup.position.copy(pos);

  // Floor ring
  const ringGeom = new THREE.RingGeometry(0.022, 0.030, 32).rotateX(-Math.PI / 2);
  const ringMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc, side: THREE.DoubleSide });
  const ring = new THREE.Mesh(ringGeom, ringMat);
  ring.position.y = 0.002;
  pinGroup.add(ring);

  // Metallic satin sphere core
  const sphereGeom = new THREE.SphereGeometry(0.015, 24, 24);
  const sphereMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.25, metalness: 0.7 });
  const sphere = new THREE.Mesh(sphereGeom, sphereMat);
  sphere.position.y = 0.018;
  pinGroup.add(sphere);

  // Architectural corner disc badge (A, B, C, D)
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = 'rgba(12, 14, 18, 0.92)';
  ctx.beginPath();
  ctx.arc(64, 64, 54, 0, Math.PI * 2);
  ctx.fill();
  ctx.lineWidth = 5;
  ctx.strokeStyle = '#f8fafc';
  ctx.stroke();
  ctx.fillStyle = '#f8fafc';
  ctx.font = '600 58px -apple-system, BlinkMacSystemFont, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(label, 64, 66);

  const texture = new THREE.CanvasTexture(canvas);
  const spriteMat = new THREE.SpriteMaterial({ map: texture, depthTest: false });
  const sprite = new THREE.Sprite(spriteMat);
  sprite.position.set(0, 0.075, 0);
  sprite.scale.set(0.064, 0.064, 0.064);
  pinGroup.add(sprite);

  pinGroup.updateMatrix();
  pinGroup.matrixAutoUpdate = false;

  pinMeshes.push(pinGroup);
  scene3D.add(pinGroup);
  return pinGroup;
}

// Architectural grid surface texture (Emerald Green = Fits, Crimson Red = Too Big / Exceeds Region)
const cachedSurfaceGridTextures = { green: null, red: null };
function getSurfaceGridTexture(isError = false) {
  const key = isError ? 'red' : 'green';
  if (cachedSurfaceGridTextures[key]) return cachedSurfaceGridTextures[key];
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');

  ctx.fillStyle = isError ? 'rgba(239, 68, 68, 0.30)' : 'rgba(16, 185, 129, 0.26)';
  ctx.fillRect(0, 0, 512, 512);

  ctx.strokeStyle = isError ? 'rgba(254, 202, 202, 0.45)' : 'rgba(167, 243, 208, 0.42)';
  ctx.lineWidth = 2;
  const step = 64;
  for (let p = step; p < 512; p += step) {
    ctx.beginPath(); ctx.moveTo(p, 0); ctx.lineTo(p, 512); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, p); ctx.lineTo(512, p); ctx.stroke();
  }

  ctx.strokeStyle = isError ? 'rgba(248, 113, 113, 0.95)' : 'rgba(52, 211, 153, 0.88)';
  ctx.lineWidth = 10;
  ctx.strokeRect(5, 5, 502, 502);

  const tex = new THREE.CanvasTexture(canvas);
  tex.anisotropy = 4;
  cachedSurfaceGridTextures[key] = tex;
  return tex;
}

function setSurfaceFitVisualState(isFits) {
  if (floorPolygonMesh && floorPolygonMesh.material) {
    floorPolygonMesh.material.map = getSurfaceGridTexture(!isFits);
    floorPolygonMesh.material.needsUpdate = true;
  }
  if (lockedPerimeterMesh) {
    const col = isFits ? 0x34d399 : 0xef4444;
    lockedPerimeterMesh.traverse((child) => {
      if (child.isMesh && child.material) {
        child.material.color.setHex(col);
      }
    });
  }
}

// Ensure 4 tapped points always form a non-crossing surface quad (handles accidental Z-order taps)
function orderQuadCornersXZ(pts) {
  if (pts.length !== 4) return pts;
  const cx = (pts[0].x + pts[1].x + pts[2].x + pts[3].x) / 4;
  const cz = (pts[0].z + pts[1].z + pts[2].z + pts[3].z) / 4;
  const sorted = pts.map((p, i) => ({
    pt: p,
    idx: i,
    ang: Math.atan2(p.z - cz, p.x - cx)
  })).sort((a, b) => a.ang - b.ang);

  // Rotate sorted ring so original Corner A stays at index 0
  const startPos = sorted.findIndex(e => e.idx === 0);
  const ring = [];
  for (let k = 0; k < 4; k++) {
    ring.push(sorted[(startPos + k) % 4].pt);
  }
  // Keep original A->B edge direction if Point B was adjacent in opposite winding
  if (pts[1] && ring[3] === pts[1] && ring[1] !== pts[1]) {
    return [ring[0], ring[3], ring[2], ring[1]];
  }
  return ring;
}

// Real 3D flat perimeter ribbon strips on floor (WebGL ignores THREE.Line linewidth > 1px)
function renderLockedBoundaryLines() {
  if (lockedPerimeterMesh) {
    scene3D.remove(lockedPerimeterMesh);
    lockedPerimeterMesh.traverse((c) => { if (c.geometry) c.geometry.dispose(); });
    lockedPerimeterMesh = null;
  }

  if (boundaryPoints.length < 2) return;

  const group = new THREE.Group();
  const y = boundaryPoints[0].y + 0.004;
  const isClosed = (boundaryPoints.length === 4);
  const ribbonColor = isClosed ? 0x34d399 : 0xf8fafc;
  const halfW = isClosed ? 0.013 : 0.011;
  const mat = new THREE.MeshBasicMaterial({
    color: ribbonColor,
    side: THREE.DoubleSide,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2
  });

  const segCount = isClosed ? 4 : boundaryPoints.length - 1;
  for (let i = 0; i < segCount; i++) {
    const a = boundaryPoints[i];
    const b = boundaryPoints[(i + 1) % boundaryPoints.length];
    const dx = b.x - a.x;
    const dz = b.z - a.z;
    const len = Math.hypot(dx, dz);
    if (len < 0.005) continue;

    const nx = (-dz / len) * halfW;
    const nz = (dx / len) * halfW;
    const positions = new Float32Array([
      a.x - nx, y, a.z - nz,
      a.x + nx, y, a.z + nz,
      b.x - nx, y, b.z - nz,
      b.x + nx, y, b.z + nz
    ]);
    const geom = new THREE.BufferGeometry();
    geom.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geom.setIndex([0, 1, 2, 1, 3, 2]);
    const segMesh = new THREE.Mesh(geom, mat);
    segMesh.frustumCulled = false;
    group.add(segMesh);
  }

  group.frustumCulled = false;
  group.updateMatrix();
  group.matrixAutoUpdate = false;
  lockedPerimeterMesh = group;
  scene3D.add(lockedPerimeterMesh);
}

// Complete A->B->C->D Polygon & Open Studio Furniture Dock
function completeBoundaryAndLock() {
  isBoundaryComplete = true;

  if (liveRibbonMesh) liveRibbonMesh.visible = false;
  if (reticle3D) reticle3D.visible = false;

  // Auto-uncross corners if user tapped in Z-order so surface never twists into a bowtie
  boundaryPoints = orderQuadCornersXZ(boundaryPoints);
  renderLockedBoundaryLines();

  const p0 = boundaryPoints[0];
  const p1 = boundaryPoints[1];
  const p2 = boundaryPoints[2];
  const p3 = boundaryPoints[3];

  const wMeters = (p0.distanceTo(p1) + p2.distanceTo(p3)) / 2;
  const dMeters = (p1.distanceTo(p2) + p3.distanceTo(p0)) / 2;

  measuredWidthCm = Math.max(40, Math.round(wMeters * 100));
  measuredDepthCm = Math.max(40, Math.round(dMeters * 100));

  // Solid Architectural Surface Pad directly on the locked floor plane
  const floorGeom = new THREE.BufferGeometry();
  const elevatedY = p0.y + 0.0025;
  const vertices = new Float32Array([
    p0.x, elevatedY, p0.z,
    p1.x, elevatedY, p1.z,
    p2.x, elevatedY, p2.z,
    p3.x, elevatedY, p3.z
  ]);
  const uvs = new Float32Array([
    0, 0,
    1, 0,
    1, 1,
    0, 1
  ]);
  const indices = new Uint16Array([
    0, 1, 2,
    0, 2, 3
  ]);
  floorGeom.setAttribute('position', new THREE.BufferAttribute(vertices, 3));
  floorGeom.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  floorGeom.setIndex(new THREE.BufferAttribute(indices, 1));
  floorGeom.computeVertexNormals();
  floorGeom.computeBoundingSphere();

  const floorMat = new THREE.MeshBasicMaterial({
    map: getSurfaceGridTexture(),
    transparent: true,
    opacity: 0.92,
    side: THREE.DoubleSide,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -1,
    polygonOffsetUnits: -1
  });
  floorPolygonMesh = new THREE.Mesh(floorGeom, floorMat);
  floorPolygonMesh.frustumCulled = false;
  floorPolygonMesh.renderOrder = 1;
  floorPolygonMesh.updateMatrix();
  floorPolygonMesh.matrixAutoUpdate = false;
  scene3D.add(floorPolygonMesh);

  document.getElementById('arInstructionText').innerHTML = `Surface Locked · <b style="color:#a7f3d0">${measuredWidthCm} × ${measuredDepthCm} cm</b>`;
  document.getElementById('arShutterContainer').style.display = 'none';

  const dimBadge = document.getElementById('arLiveDim');
  dimBadge.style.display = 'block';
  dimBadge.innerText = `${measuredWidthCm} × ${measuredDepthCm} cm`;
  dimBadge.style.borderColor = 'rgba(110, 231, 183, 0.45)';

  if (navigator.vibrate) navigator.vibrate([70, 50, 70]);
  showARToast(`Surface locked: ${measuredWidthCm} × ${measuredDepthCm} cm`, 2200);

  // Launch Architectural Furniture Dock
  revealSnapchatFilters(measuredWidthCm, measuredDepthCm);
}

// Tap anywhere on the AR canvas to place a point right where you tapped
threeCanvas.addEventListener('click', (e) => {
  if (isBoundaryComplete) return;

  if (xrSession && xrHitTestSource && boundaryPoints.length === 0 && !hasCalibratedFloor) {
    triggerARPointAction();
    return;
  }

  const rect = threeCanvas.getBoundingClientRect();
  const ndcX = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  const ndcY = -((e.clientY - rect.top) / rect.height) * 2 + 1;

  const raycaster = new THREE.Raycaster();
  if (xrSession && latestXRViewMatrix && latestXRProjMatrix) {
    const tempCam = new THREE.PerspectiveCamera();
    tempCam.matrixAutoUpdate = false;
    tempCam.matrixWorld.fromArray(latestXRViewMatrix);
    tempCam.matrixWorldInverse.copy(tempCam.matrixWorld).invert();
    tempCam.projectionMatrix.fromArray(latestXRProjMatrix);
    tempCam.projectionMatrixInverse.copy(tempCam.projectionMatrix).invert();
    raycaster.setFromCamera(new THREE.Vector2(ndcX, ndcY), tempCam);
  } else if (camera3D) {
    raycaster.setFromCamera(new THREE.Vector2(ndcX, ndcY), camera3D);
  } else {
    triggerARPointAction();
    return;
  }

  const activeFloorY = (boundaryPoints.length > 0) ? boundaryPoints[0].y : fixedFloorY;
  const floorPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -activeFloorY);
  const tapHit = new THREE.Vector3();
  const hitFound = raycaster.ray.intersectPlane(floorPlane, tapHit);
  const tapDist = hitFound ? tapHit.distanceTo(raycaster.ray.origin) : 0;
  if (hitFound && tapDist >= 0.40 && tapDist <= 4.0) {
    tapHit.y = activeFloorY;
    smoothedReticlePos.copy(tapHit);
    triggerARPointAction(tapHit);
  } else {
    triggerARPointAction();
  }
});

// Hand rotation: 1-finger drag OR 2-finger twist on screen after boundary is complete
let isDraggingRotate = false;
let lastRotateTouchX = 0;
let lastTwoFingerAngle = null;

function getTouchAngle(t1, t2) {
  return Math.atan2(t2.clientY - t1.clientY, t2.clientX - t1.clientX);
}

threeCanvas.addEventListener('touchstart', (e) => {
  if (!isBoundaryComplete || !currentSpawnedModel) return;
  if (e.touches.length === 2) {
    isDraggingRotate = false;
    lastTwoFingerAngle = getTouchAngle(e.touches[0], e.touches[1]);
  } else if (e.touches.length === 1) {
    isDraggingRotate = true;
    lastTwoFingerAngle = null;
    lastRotateTouchX = e.touches[0].clientX;
  }
}, { passive: false });

threeCanvas.addEventListener('touchmove', (e) => {
  if (!isBoundaryComplete || !currentSpawnedModel) return;
  e.preventDefault();
  if (e.touches.length === 2 && lastTwoFingerAngle !== null) {
    const newAngle = getTouchAngle(e.touches[0], e.touches[1]);
    let delta = newAngle - lastTwoFingerAngle;
    if (delta > Math.PI) delta -= Math.PI * 2;
    if (delta < -Math.PI) delta += Math.PI * 2;
    currentSpawnedModel.rotation.y -= delta;
    lastTwoFingerAngle = newAngle;
  } else if (e.touches.length === 1 && isDraggingRotate) {
    const dx = e.touches[0].clientX - lastRotateTouchX;
    lastRotateTouchX = e.touches[0].clientX;
    currentSpawnedModel.rotation.y += dx * 0.014;
  }
}, { passive: false });

threeCanvas.addEventListener('touchend', () => {
  isDraggingRotate = false;
  lastTwoFingerAngle = null;
});

// Mouse / stylus fallback for desktop testing
threeCanvas.addEventListener('pointerdown', (e) => {
  if (e.pointerType === 'touch') return;
  if (isBoundaryComplete && currentSpawnedModel) {
    isDraggingRotate = true;
    lastRotateTouchX = e.clientX;
  }
});

threeCanvas.addEventListener('pointermove', (e) => {
  if (e.pointerType === 'touch') return;
  if (!isDraggingRotate || !isBoundaryComplete || !currentSpawnedModel) return;
  const dx = e.clientX - lastRotateTouchX;
  lastRotateTouchX = e.clientX;
  currentSpawnedModel.rotation.y += dx * 0.014;
});

window.addEventListener('pointerup', () => {
  isDraggingRotate = false;
});

// Minimal Architectural Vector Silhouettes for Furniture Selector
function getFurnitureSvg(category) {
  if (category === 'sofa') {
    return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11V7a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v4"/><path d="M2 11a2 2 0 0 1 2-2h1v4h14V9h1a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-5z"/><line x1="6" y1="18" x2="6" y2="20"/><line x1="18" y1="18" x2="18" y2="20"/></svg>`;
  }
  if (category === 'chair') {
    return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M7 11V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v6"/><path d="M5 11h14v3a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-3z"/><line x1="12" y1="16" x2="12" y2="20"/><line x1="8" y1="20" x2="16" y2="20"/></svg>`;
  }
  return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="18" height="3" rx="1"/><line x1="6" y1="9" x2="6" y2="19"/><line x1="18" y1="9" x2="18" y2="19"/><line x1="6" y1="13" x2="18" y2="13"/></svg>`;
}

// ====================================================
// ARCHITECTURAL FURNITURE SELECTOR DOCK
// ====================================================
function revealSnapchatFilters(wCm, dCm) {
  const carousel = document.getElementById('snapFilterCarousel');
  carousel.style.display = 'flex';

  const suggestions = getRecommendations(wCm, dCm, "");

  carousel.innerHTML = suggestions.map((item, idx) => {
    const isFits = item.fits;
    return `
      <div class="snap-filter-item" onclick="selectSnapchatFurniture(${item.id})">
        <div class="snap-filter-circle ${idx === 0 && isFits ? 'active' : ''} ${!isFits ? 'disabled' : ''}" id="filterCircle_${item.id}">
          <span class="snap-filter-icon">${getFurnitureSvg(item.category)}</span>
          <span class="snap-filter-label">${item.short_name}</span>
          <span class="snap-filter-score ${!isFits ? 'too-big' : ''}">
            ${isFits ? item.match_score + '% Fit' : 'Oversized'}
          </span>
        </div>
      </div>
    `;
  }).join('');

  const topFitting = suggestions.find(s => s.fits) || suggestions[0];
  if (topFitting) {
    selectSnapchatFurniture(topFitting.id);
  }
}

window.selectSnapchatFurniture = function(itemId) {
  const item = catalog.find(i => i.id === itemId);
  if (!item) return;

  activeFurnitureItem = item;

  document.querySelectorAll('.snap-filter-circle').forEach(c => c.classList.remove('active'));
  const activeEl = document.getElementById(`filterCircle_${itemId}`);
  if (activeEl) activeEl.classList.add('active');

  const toolbar = document.getElementById('arFurnitureToolbar');
  toolbar.style.display = 'flex';
  document.getElementById('tbFurnitureTitle').innerHTML = `${item.name}`;

  const directFit = (item.width_cm <= measuredWidthCm && item.depth_cm <= measuredDepthCm);
  const rotatedFit = (item.depth_cm <= measuredWidthCm && item.width_cm <= measuredDepthCm);
  const isFits = directFit || rotatedFit;
  const effW = (!directFit && rotatedFit) ? item.depth_cm : item.width_cm;
  const effD = (!directFit && rotatedFit) ? item.width_cm : item.depth_cm;
  const clearance = Math.round(((measuredWidthCm - effW) + (measuredDepthCm - effD)) / 2);

  setSurfaceFitVisualState(isFits);

  const instEl = document.getElementById('arInstructionText');
  const dimBadge = document.getElementById('arLiveDim');
  if (isFits) {
    if (instEl) instEl.innerHTML = `Surface Locked · <b style="color:#a7f3d0">${measuredWidthCm} × ${measuredDepthCm} cm</b>`;
    if (dimBadge) {
      dimBadge.style.borderColor = 'rgba(110, 231, 183, 0.45)';
      dimBadge.style.color = '#f8fafc';
    }
    document.getElementById('tbFurnitureSub').innerText = `${item.width_cm} × ${item.depth_cm} cm  ·  ${clearance} cm clearance  ·  Swipe to rotate`;
  } else {
    if (instEl) instEl.innerHTML = `<span style="color:#fca5a5">Too Big for Space</span> · <b style="color:#f8fafc">${measuredWidthCm} × ${measuredDepthCm} cm</b>`;
    if (dimBadge) {
      dimBadge.style.borderColor = 'rgba(239, 68, 68, 0.78)';
      dimBadge.style.color = '#fecaca';
    }
    document.getElementById('tbFurnitureSub').innerText = `${item.width_cm} × ${item.depth_cm} cm  ·  Too big for region  ·  Swipe to rotate`;
    showARToast(`Too big! Needs ${item.width_cm} × ${item.depth_cm} cm`, 2200);
  }

  spawn3DFurnitureInBoundary({ ...item, rotated: (!directFit && rotatedFit) });

  // Automatically mark active item as locked by default and sync main calculator inputs
  if (!lockedItems.some(i => i.id === item.id)) {
    lockedItems.push({ id: item.id, name: item.name });
    updateLockedUI();
  }
  document.getElementById('width').value = measuredWidthCm;
  document.getElementById('depth').value = measuredDepthCm;

  if (navigator.vibrate) navigator.vibrate(30);
};

// Soft Contact Shadow Pad under furniture so it looks visibly grounded ON the surface plane
let cachedShadowTexture = null;
function createContactShadowPad(wMeters, dMeters) {
  if (!cachedShadowTexture) {
    const c = document.createElement('canvas');
    c.width = 128;
    c.height = 128;
    const ctx = c.getContext('2d');
    const grad = ctx.createRadialGradient(64, 64, 12, 64, 64, 62);
    grad.addColorStop(0, 'rgba(2, 6, 23, 0.45)');
    grad.addColorStop(0.65, 'rgba(2, 6, 23, 0.20)');
    grad.addColorStop(1, 'rgba(2, 6, 23, 0.0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 128, 128);
    cachedShadowTexture = new THREE.CanvasTexture(c);
  }
  const geom = new THREE.PlaneGeometry(wMeters * 1.15, dMeters * 1.15).rotateX(-Math.PI / 2);
  const mat = new THREE.MeshBasicMaterial({
    map: cachedShadowTexture,
    transparent: true,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -3,
    polygonOffsetUnits: -3
  });
  const pad = new THREE.Mesh(geom, mat);
  pad.position.y = 0.004;
  pad.renderOrder = 2;
  return pad;
}

// ====================================================
// ACCURATE 3D MODEL LOADER & AUTO-NORMALIZATION
// Keeps object centered inside highlighted surface, never too big, flush on floor!
// ====================================================
function spawn3DFurnitureInBoundary(item) {
  if (currentSpawnedModel && scene3D) {
    scene3D.remove(currentSpawnedModel);
    currentSpawnedModel = null;
  }

  if (boundaryPoints.length < 4) return;

  const centerX = (boundaryPoints[0].x + boundaryPoints[1].x + boundaryPoints[2].x + boundaryPoints[3].x) / 4;
  const centerZ = (boundaryPoints[0].z + boundaryPoints[1].z + boundaryPoints[2].z + boundaryPoints[3].z) / 4;
  const floorY = boundaryPoints[0].y;

  const dx = boundaryPoints[1].x - boundaryPoints[0].x;
  const dz = boundaryPoints[1].z - boundaryPoints[0].z;
  // Align local +X (furniture width) parallel to edge A -> B
  let rotationAngle = Math.atan2(-dz, dx);
  if (item.rotated) rotationAngle += Math.PI / 2;

  // Spawn at true original 1:1 catalog scale (never shrink oversized items; red plane flags mismatch)
  const container = new THREE.Group();
  container.position.set(centerX, floorY, centerZ);
  container.rotation.y = rotationAngle;
  container.userData = { id: item.id, name: item.name };
  container.add(createContactShadowPad(item.width_cm / 100, item.depth_cm / 100));

  currentSpawnedModel = container;
  scene3D.add(currentSpawnedModel);

  // Check if GLB is cached
  if (modelCache[item.model_url]) {
    attachNormalizedModel(container, modelCache[item.model_url].clone(), item);
  } else {
    const placeholder = createProcedural3DFurniture(item);
    container.add(placeholder);

    gltfLoader.load(item.model_url, (gltf) => {
      modelCache[item.model_url] = gltf.scene;
      if (currentSpawnedModel !== container) return;
      container.remove(placeholder);
      attachNormalizedModel(container, gltf.scene.clone(), item);
    }, undefined, (err) => {
      console.warn("Retaining calibrated proxy for:", item.name);
    });
  }
}

// Compute bounding box strictly across real geometry meshes (ignores stray lights/cameras/empties)
function computeGeometryBox(root) {
  root.updateMatrixWorld(true);
  const box = new THREE.Box3();
  const meshBox = new THREE.Box3();
  let foundMesh = false;
  root.traverse((child) => {
    if (child.isMesh && child.geometry) {
      child.geometry.computeBoundingBox();
      if (child.geometry.boundingBox) {
        meshBox.copy(child.geometry.boundingBox).applyMatrix4(child.matrixWorld);
        box.union(meshBox);
        foundMesh = true;
      }
    }
  });
  if (!foundMesh) box.setFromObject(root);
  return box;
}

// Auto-Centering, Strict 1:1 Original Metric Rescaling, and Exact Local Y=0 Floor Grounding
function attachNormalizedModel(parentGroup, rawMesh, item) {
  rawMesh.position.set(0, 0, 0);
  rawMesh.rotation.set(0, 0, 0);
  rawMesh.scale.set(1, 1, 1);

  const targetW = item.width_cm / 100;
  const targetH = item.height_cm / 100;
  const targetD = item.depth_cm / 100;

  let box = computeGeometryBox(rawMesh);
  let rawSize = box.getSize(new THREE.Vector3());

  // Auto-orient GLB if its width/depth axes are exported rotated 90 deg from catalog spec
  const glbWiderOnZ = rawSize.z > rawSize.x * 1.15;
  const specWiderOnX = targetW > targetD * 1.15;
  const glbWiderOnX = rawSize.x > rawSize.z * 1.15;
  const specWiderOnZ = targetD > targetW * 1.15;
  if ((glbWiderOnZ && specWiderOnX) || (glbWiderOnX && specWiderOnZ)) {
    rawMesh.rotation.y = Math.PI / 2;
    box = computeGeometryBox(rawMesh);
    rawSize = box.getSize(new THREE.Vector3());
  }

  const rawCenter = box.getCenter(new THREE.Vector3());
  rawMesh.position.set(-rawCenter.x, -box.min.y, -rawCenter.z);

  // Strict uniform 1:1 scale capped to exact catalog W/D/H so chair & other items are never oversized
  const scaleW = targetW / Math.max(0.0001, rawSize.x);
  const scaleD = targetD / Math.max(0.0001, rawSize.z);
  const scaleH = (targetH * 0.90) / Math.max(0.0001, rawSize.y);
  const uniformScale = Math.min(scaleW, scaleD, scaleH);

  const wrapper = new THREE.Group();
  wrapper.add(rawMesh);
  wrapper.scale.setScalar(uniformScale);

  // Center X/Z and ground Y=0 in wrapper local space BEFORE attaching to parentGroup
  const localBox = computeGeometryBox(wrapper);
  if (Number.isFinite(localBox.min.y)) {
    const localCenter = localBox.getCenter(new THREE.Vector3());
    wrapper.position.set(-localCenter.x, -localBox.min.y, -localCenter.z);
  }

  parentGroup.add(wrapper);
}

// Procedural Fallback Builder (Calibrated 1:1 scale, grounded flush on Y=0 with legs)
function createProcedural3DFurniture(item) {
  const group = new THREE.Group();
  const wM = item.width_cm / 100;
  const dM = item.depth_cm / 100;
  const hM = item.height_cm / 100;

  const mat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.55 });
  const legMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.4, metalness: 0.35 });

  const addCornerLegs = (lx, lz, legHeight, legRadius) => {
    const legGeom = new THREE.CylinderGeometry(legRadius, legRadius * 0.85, legHeight, 12);
    [[-lx, -lz], [lx, -lz], [-lx, lz], [lx, lz]].forEach(([px, pz]) => {
      const leg = new THREE.Mesh(legGeom, legMat);
      leg.position.set(px, legHeight / 2, pz);
      group.add(leg);
    });
  };

  if (item.category === "sofa") {
    const legH = Math.min(0.14, hM * 0.18);
    addCornerLegs(wM * 0.44, dM * 0.40, legH, 0.025);
    const seatH = hM * 0.38;
    const base = new THREE.Mesh(new THREE.BoxGeometry(wM, seatH, dM), mat);
    base.position.y = legH + seatH / 2;
    group.add(base);

    const backH = hM - (legH + seatH * 0.4);
    const back = new THREE.Mesh(new THREE.BoxGeometry(wM, backH, dM * 0.24), mat);
    back.position.set(0, legH + seatH * 0.4 + backH / 2, -dM * 0.38);
    group.add(back);
  } 
  else if (item.category === "chair") {
    const seatY = hM * 0.46;
    addCornerLegs(wM * 0.38, dM * 0.38, seatY, 0.018);
    const seat = new THREE.Mesh(new THREE.BoxGeometry(wM, 0.06, dM), mat);
    seat.position.y = seatY;
    group.add(seat);

    const backH = hM - seatY;
    const back = new THREE.Mesh(new THREE.BoxGeometry(wM * 0.9, backH, dM * 0.14), mat);
    back.position.set(0, seatY + backH / 2, -dM * 0.42);
    group.add(back);
  } 
  else if (item.category === "desk") {
    const topThick = 0.04;
    const legH = hM - topThick;
    addCornerLegs(wM * 0.45, dM * 0.42, legH, 0.024);
    const top = new THREE.Mesh(new THREE.BoxGeometry(wM, topThick, dM), mat);
    top.position.y = hM - topThick / 2;
    group.add(top);
  }

  return group;
}

// ====================================================
// ROTATE ACTIVE FURNITURE (45° BUTTON + DRAG GESTURE)
// Position remains locked; model rotates freely around Y axis
// ====================================================
window.rotateActiveARFurniture = function() {
  if (!currentSpawnedModel) return;
  currentSpawnedModel.rotation.y += Math.PI / 4; // 45 degrees per tap
  if (navigator.vibrate) navigator.vibrate(25);
};

window.resetARMeasurement = function() {
  boundaryPoints = [];
  isBoundaryComplete = false;
  isFirstReticleFrame = true;
  hasCalibratedFloor = false;
  floorCalibSamples = [];
  fixedFloorY = xrSession ? defaultFloorY : 0.0;
  xrScanStartTime = performance.now();
  xrTipShown = false;

  if (xrSession) {
    const waitingFloorLock = !!xrHitTestSource;
    setReticleFloorLockedVisual(!waitingFloorLock);
    const modeBadge = document.getElementById('arModeBadge');
    if (modeBadge) {
      modeBadge.innerText = waitingFloorLock ? '6DoF · Scan' : '6DoF';
      modeBadge.style.background = waitingFloorLock ? 'rgba(251, 191, 36, 0.16)' : 'rgba(52, 211, 153, 0.14)';
      modeBadge.style.color = waitingFloorLock ? '#fde68a' : '#a7f3d0';
      modeBadge.style.borderColor = waitingFloorLock ? 'rgba(251, 191, 36, 0.35)' : 'rgba(52, 211, 153, 0.3)';
    }
  } else {
    setReticleFloorLockedVisual(true);
  }

  if (liveRibbonMesh) liveRibbonMesh.visible = false;
  if (lockedPerimeterMesh && scene3D) { scene3D.remove(lockedPerimeterMesh); lockedPerimeterMesh = null; }
  if (floorPolygonMesh && scene3D) { scene3D.remove(floorPolygonMesh); floorPolygonMesh = null; }

  if (scene3D) {
    pinMeshes.forEach(p => scene3D.remove(p));
  }
  pinMeshes = [];

  if (currentSpawnedModel && scene3D) {
    scene3D.remove(currentSpawnedModel);
    currentSpawnedModel = null;
  }

  const dots = [document.getElementById('dotA'), document.getElementById('dotB'), document.getElementById('dotC'), document.getElementById('dotD')];
  dots.forEach((dot, i) => {
    dot.classList.remove('active', 'completed');
    if (i === 0) dot.classList.add('active');
  });

  document.getElementById('arShutterContainer').style.display = 'flex';
  document.getElementById('arFurnitureToolbar').style.display = 'none';
  document.getElementById('snapFilterCarousel').style.display = 'none';
  const dimResetEl = document.getElementById('arLiveDim');
  dimResetEl.style.display = 'none';
  dimResetEl.style.color = '#f8fafc';
  document.getElementById('btnArReset').style.display = 'none';
  document.getElementById('arInstructionText').innerText = (xrSession && xrHitTestSource)
    ? "Scanning floor… aim down & move slowly"
    : "Locate Corner A";
};

window.addEventListener('resize', () => {
  if (!xrSession && renderer3D && camera3D && arContainer.style.display === 'flex') {
    camera3D.aspect = window.innerWidth / window.innerHeight;
    camera3D.updateProjectionMatrix();
    renderer3D.setSize(window.innerWidth, window.innerHeight);
  }
});

window.closeARMeasureExperience = function() {
  window.removeEventListener('deviceorientation', handleFallbackDeviceOrientation);
  xrHitTestSource = null;
  xrRefSpace = null;
  latestXRViewMatrix = null;
  latestXRProjMatrix = null;
  if (renderer3D) {
    renderer3D.setAnimationLoop(null);
  }
  if (xrSession) {
    try { xrSession.end(); } catch (e) {}
    xrSession = null;
  }
  if (mediaCameraStream) {
    mediaCameraStream.getTracks().forEach(t => t.stop());
    mediaCameraStream = null;
  }
  arContainer.style.display = 'none';
  document.getElementById('recommendForm').dispatchEvent(new Event('submit'));
};

// Prevent UI touches and clicks from triggering canvas raycasts
const stopUiBubbling = (el) => {
  if (!el) return;
  ['click', 'touchstart', 'touchend', 'pointerdown', 'pointerup'].forEach(evt => {
    el.addEventListener(evt, (e) => e.stopPropagation(), { passive: true });
  });
};
stopUiBubbling(document.querySelector('.ar-camera-bottom'));
stopUiBubbling(document.querySelector('.ar-hud-top'));

// Initial setup
drawRuler();
document.getElementById('recommendForm').dispatchEvent(new Event('submit'));
