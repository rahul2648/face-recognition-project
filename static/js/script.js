// ============================================================
//  FACE RECOGNITION SYSTEM — Main JavaScript
//  script.js
// ============================================================

/* ─── Custom Cursor ────────────────────────────────────── */
const dot  = document.querySelector('.cursor-dot');
const ring = document.querySelector('.cursor-ring');
if (dot && ring) {
  let mx = 0, my = 0, rx = 0, ry = 0;
  document.addEventListener('mousemove', e => { mx = e.clientX; my = e.clientY; });
  (function animateCursor() {
    rx += (mx - rx) * 0.15; ry += (my - ry) * 0.15;
    dot.style.left  = mx + 'px'; dot.style.top  = my + 'px';
    ring.style.left = rx + 'px'; ring.style.top = ry + 'px';
    requestAnimationFrame(animateCursor);
  })();
  document.querySelectorAll('a,button,.btn,.card,.feature-card').forEach(el => {
    el.addEventListener('mouseenter', () => ring.classList.add('hovered'));
    el.addEventListener('mouseleave', () => ring.classList.remove('hovered'));
  });
}

/* ─── Particle System ──────────────────────────────────── */
const canvas = document.getElementById('particle-canvas');
if (canvas) {
  const ctx = canvas.getContext('2d');
  let W = canvas.width  = window.innerWidth;
  let H = canvas.height = window.innerHeight;
  window.addEventListener('resize', () => { W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; });

  const PARTICLES = [];
  const COUNT = 80;
  for (let i = 0; i < COUNT; i++) {
    PARTICLES.push({
      x: Math.random() * W, y: Math.random() * H,
      vx: (Math.random() - 0.5) * 0.4, vy: (Math.random() - 0.5) * 0.4,
      r: Math.random() * 2 + 0.5, opacity: Math.random() * 0.6 + 0.2
    });
  }

  function drawParticles() {
    ctx.clearRect(0, 0, W, H);
    PARTICLES.forEach(p => {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0) p.x = W; if (p.x > W) p.x = 0;
      if (p.y < 0) p.y = H; if (p.y > H) p.y = 0;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(0, 245, 255, ${p.opacity})`;
      ctx.fill();
    });
    // Draw connections
    for (let i = 0; i < PARTICLES.length; i++) {
      for (let j = i + 1; j < PARTICLES.length; j++) {
        const dx = PARTICLES[i].x - PARTICLES[j].x;
        const dy = PARTICLES[i].y - PARTICLES[j].y;
        const dist = Math.sqrt(dx*dx + dy*dy);
        if (dist < 100) {
          ctx.beginPath();
          ctx.moveTo(PARTICLES[i].x, PARTICLES[i].y);
          ctx.lineTo(PARTICLES[j].x, PARTICLES[j].y);
          ctx.strokeStyle = `rgba(0, 245, 255, ${0.15 * (1 - dist/100)})`;
          ctx.lineWidth = 0.5;
          ctx.stroke();
        }
      }
    }
    requestAnimationFrame(drawParticles);
  }
  drawParticles();
}

/* ─── Navbar Active State ──────────────────────────────── */
const navLinks = document.querySelectorAll('.nav-links a');
navLinks.forEach(link => {
  if (link.href === window.location.href) link.classList.add('active');
});

/* ─── Page Enter Animation ─────────────────────────────── */
document.querySelectorAll('.page-enter').forEach(el => el.classList.add('page-enter'));

/* ─── Clock ────────────────────────────────────────────── */
function updateClock() {
  const el = document.getElementById('live-clock');
  if (!el) return;
  const now = new Date();
  el.textContent = now.toLocaleTimeString('en-IN', { hour12: false });
}
setInterval(updateClock, 1000);
updateClock();

/* ─── Register Face Page ───────────────────────────────── */
const videoFeed = document.getElementById('videoFeed');
const captureBtn = document.getElementById('captureBtn');
const startCamBtn = document.getElementById('startCamBtn');
let stream = null;
let capturedPhotos = 0;
const MAX_PHOTOS = 25;

if (startCamBtn) {
  startCamBtn.addEventListener('click', async () => {
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });
      videoFeed.srcObject = stream;
      videoFeed.play();
      startCamBtn.style.display = 'none';
      captureBtn.style.display = 'inline-flex';
      showAlert('Camera started successfully!', 'success', 'cam-alert');
    } catch (err) {
      showAlert('Camera access denied: ' + err.message, 'danger', 'cam-alert');
    }
  });
}

if (captureBtn) {
  captureBtn.addEventListener('click', () => {
    if (!stream) return;
    const canvas2 = document.createElement('canvas');
    canvas2.width = 320; canvas2.height = 240;
    canvas2.getContext('2d').drawImage(videoFeed, 0, 0, 320, 240);
    const dataURL = canvas2.toDataURL('image/jpeg', 0.8);

    capturedPhotos++;
    document.getElementById('photo-count').textContent = capturedPhotos + '/' + MAX_PHOTOS;

    // Update thumbnail grid
    const grid = document.getElementById('photo-grid');
    if (grid) {
      const thumb = grid.querySelector('.photo-thumb:not(.filled)');
      if (thumb) {
        const img = document.createElement('img');
        img.src = dataURL;
        thumb.appendChild(img);
        thumb.classList.add('filled');
      }
    }

    // Send to server
    const formData = new FormData();
    formData.append('photo', dataURL);
    formData.append('name', document.getElementById('reg-name')?.value || '');
    formData.append('id', document.getElementById('reg-id')?.value || '');
    formData.append('dept', document.getElementById('reg-dept')?.value || '');
    formData.append('count', capturedPhotos);
    fetch('/capture_photo', { method: 'POST', body: formData })
      .then(r => r.json())
      .then(data => {
        if (capturedPhotos >= MAX_PHOTOS) {
          captureBtn.disabled = true;
          showAlert('✓ All ' + MAX_PHOTOS + ' photos captured! Training model...', 'success', 'cam-alert');
          setTimeout(() => { window.location.href = '/train'; }, 1500);
        }
      })
      .catch(err => console.error(err));
  });
}

/* ─── Live Recognition Page ────────────────────────────── */
const liveVideo = document.getElementById('liveVideo');
const startRecBtn = document.getElementById('startRecBtn');
const stopRecBtn  = document.getElementById('stopRecBtn');
let recStream = null;
let recognitionInterval = null;

if (startRecBtn) {
  startRecBtn.addEventListener('click', async () => {
    try {
      recStream = await navigator.mediaDevices.getUserMedia({ video: true });
      liveVideo.srcObject = recStream;
      liveVideo.play();
      startRecBtn.style.display = 'none';
      stopRecBtn.style.display  = 'inline-flex';
      startRecognitionLoop();
    } catch (err) {
      showAlert('Camera error: ' + err.message, 'danger', 'rec-alert');
    }
  });
}

if (stopRecBtn) {
  stopRecBtn.addEventListener('click', () => {
    if (recStream) { recStream.getTracks().forEach(t => t.stop()); recStream = null; }
    if (recognitionInterval) { clearInterval(recognitionInterval); recognitionInterval = null; }
    liveVideo.srcObject = null;
    stopRecBtn.style.display  = 'none';
    startRecBtn.style.display = 'inline-flex';
    resetResult();
  });
}

function startRecognitionLoop() {
  recognitionInterval = setInterval(() => {
    if (!liveVideo || !liveVideo.srcObject) return;
    const canvas3 = document.createElement('canvas');
    canvas3.width = liveVideo.videoWidth || 640;
    canvas3.height = liveVideo.videoHeight || 480;
    canvas3.getContext('2d').drawImage(liveVideo, 0, 0);
    const frameData = canvas3.toDataURL('image/jpeg', 0.7);
    fetch('/recognize_frame', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ frame: frameData })
    })
    .then(r => r.json())
    .then(updateResult)
    .catch(console.error);
  }, 1500);
}

function updateResult(data) {
  const badge    = document.getElementById('result-badge');
  const name     = document.getElementById('result-name');
  const idEl     = document.getElementById('result-id');
  const timeEl   = document.getElementById('result-time');
  const confFill = document.getElementById('conf-fill');

  if (!badge) return;

  if (data.recognized) {
    badge.className = 'result-badge known';
    badge.innerHTML = '● IDENTIFIED';
    name.textContent = data.name || '—';
    idEl.textContent  = 'ID: ' + (data.student_id || '—');
    timeEl.textContent = 'Detected: ' + new Date().toLocaleTimeString();
    if (confFill) confFill.style.width = (data.confidence || 90) + '%';
    // Flash effect
    badge.style.animation = 'none';
    setTimeout(() => badge.style.animation = '', 10);
  } else {
    badge.className = 'result-badge unknown';
    badge.innerHTML = '⚠ UNKNOWN FACE';
    name.textContent = 'Unknown';
    idEl.textContent  = 'ID: —';
    if (confFill) confFill.style.width = '0%';
  }

  // Update today's count
  const cnt = document.getElementById('today-count');
  if (cnt && data.today_count !== undefined) cnt.textContent = data.today_count;
}

function resetResult() {
  const badge = document.getElementById('result-badge');
  const name  = document.getElementById('result-name');
  const idEl  = document.getElementById('result-id');
  if (badge) { badge.className = 'result-badge waiting'; badge.innerHTML = '◌ WAITING'; }
  if (name)  name.textContent = '—';
  if (idEl)  idEl.textContent = '—';
}

/* ─── Alert Helper ─────────────────────────────────────── */
function showAlert(msg, type, containerId) {
  const cont = document.getElementById(containerId);
  if (!cont) return;
  const icons = { success: '✓', danger: '✕', info: 'ℹ', warn: '⚠' };
  cont.innerHTML = `<div class="alert alert-${type}">${icons[type] || '•'} ${msg}</div>`;
  setTimeout(() => { cont.innerHTML = ''; }, 4000);
}

/* ─── Search Table ─────────────────────────────────────── */
const searchInput = document.getElementById('searchInput');
if (searchInput) {
  searchInput.addEventListener('input', function () {
    const q = this.value.toLowerCase();
    document.querySelectorAll('tbody tr').forEach(row => {
      row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  });
}

/* ─── Flash Messages Auto-hide ─────────────────────────── */
document.querySelectorAll('.flash-msg').forEach(el => {
  setTimeout(() => el.style.opacity = '0', 3000);
  setTimeout(() => el.remove(), 3500);
});

/* ─── Counter Animation ────────────────────────────────── */
function animateCounter(el, target, duration = 1500) {
  let start = 0;
  const step = (target / duration) * 16;
  const interval = setInterval(() => {
    start += step;
    if (start >= target) { el.textContent = target; clearInterval(interval); return; }
    el.textContent = Math.floor(start);
  }, 16);
}
document.querySelectorAll('.stat-number[data-count]').forEach(el => {
  const target = parseInt(el.getAttribute('data-count'));
  const observer = new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) { animateCounter(el, target); observer.disconnect(); }
  });
  observer.observe(el);
});

/* ─── Attendance Chart ─────────────────────────────────── */
function buildChart(data) {
  const container = document.getElementById('attendance-chart');
  if (!container || !data) return;
  const maxVal = Math.max(...data.map(d => d.count), 1);
  container.innerHTML = data.map(d => `
    <div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:4px">
      <div style="font-family:'Share Tech Mono',monospace;font-size:.7rem;color:var(--cyan)">${d.count}</div>
      <div class="chart-bar" style="height:${(d.count/maxVal*100)}%;min-height:4px;width:100%">
        <span class="chart-bar-label">${d.label}</span>
      </div>
    </div>`).join('');
}
const chartData = document.getElementById('chart-data');
if (chartData) {
  try { buildChart(JSON.parse(chartData.textContent)); } catch(e) {}
}
