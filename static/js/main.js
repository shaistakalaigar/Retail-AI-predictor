// ============================================================
// RetailAI - Main JavaScript (Dashboard + Features)
// ============================================================

// Toast Notifications
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const icons = { success: 'fa-check-circle', error: 'fa-circle-xmark', warning: 'fa-triangle-exclamation', info: 'fa-circle-info' };
  const icon = icons[type] || icons.info;
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `
    <i class="fa-solid ${icon} toast-icon"></i>
    <span>${message}</span>
    <i class="fa-solid fa-xmark toast-close" onclick="this.parentElement.remove()"></i>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideOut 0.3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// Loading overlay
function showLoading(show) {
  const overlay = document.getElementById('loadingOverlay');
  if (overlay) overlay.style.display = show ? 'flex' : 'none';
}

// Password toggle
function togglePw(id, el) {
  const input = document.getElementById(id);
  if (!input) return;
  if (input.type === 'password') {
    input.type = 'text';
    el.classList.replace('fa-eye', 'fa-eye-slash');
  } else {
    input.type = 'password';
    el.classList.replace('fa-eye-slash', 'fa-eye');
  }
}

// Mobile nav toggle
function toggleNav() {
  const links = document.getElementById('navLinks');
  if (links) links.classList.toggle('open');
}

// Navbar scroll effect
window.addEventListener('scroll', () => {
  const nav = document.getElementById('navbar');
  if (nav) nav.classList.toggle('scrolled', window.scrollY > 30);
});

// Dashboard specific functions
let uploadedFilename = '';
let uploadedData = null;
let mainChart, barResultChart, scatterChart, trendChart;

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', () => {
      const nl = document.getElementById('navLinks');
      if (nl) nl.classList.remove('open');
    });
  });

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = '1';
        e.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.glass-card, .module-card, .tech-card, .step-item').forEach(el => {
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    observer.observe(el);
  });
});

// Upload/Drag-drop
function initUpload() {
  const zone = document.getElementById('uploadZone');
  if (!zone) return;
  zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('drag-active'); });
  zone.addEventListener('dragleave', () => zone.classList.remove('drag-active'));
  zone.addEventListener('drop', e => {
    e.preventDefault(); zone.classList.remove('drag-active');
    const file = e.dataTransfer.files[0];
    if (file && file.name.endsWith('.csv')) {
      document.getElementById('csvFile').files = e.dataTransfer.files;
      handleFileSelect({files: [file]});
    } else showToast('Please drop a CSV file', 'error');
  });
}

// All dashboard functions...
async function handleFileSelect(input) {
  const file = input.files[0];
  if (!file) return;
  showLoading(true);
  const fd = new FormData();
  fd.append('file', file);
  try {
    const res = await fetch('/upload_csv', {method: 'POST', body: fd});
    const data = await res.json();
    showLoading(false);
    if (data.status === 'success') {
      showToast(data.message, 'success');
      uploadedFilename = data.filename;
      uploadedData = data;
      document.getElementById('kpiProducts').textContent = data.products.length;
      showUploadInfo(data);
      renderPreviewTable(data.columns, data.preview);
      populateSelects(data.columns, data.numeric_columns, data.products);
      document.getElementById('dataset-section').style.display = '';
      document.getElementById('predict-section').style.display = '';
    } else {
      showToast(data.message, 'error');
    }
  } catch (e) {
    showLoading(false);
    showToast('Upload failed: ' + e.message, 'error');
  }
}

function showUploadInfo(data) {
  const el = document.getElementById('uploadInfo');
  el.innerHTML = `<div class="file-info-bar"><i class="fa-solid fa-file-csv"></i><span>${data.rows} rows</span><span>${data.columns.length} columns</span><span class="text-green"><i class="fa-solid fa-check-circle"></i> Ready</span></div>`;
  el.style.display = '';
}

function renderPreviewTable(cols, rows) {
  const head = document.getElementById('tableHead');
  const body = document.getElementById('tableBody');
  head.innerHTML = '<tr>' + cols.map(c => `<th>${c}</th>`).join('') + '</tr>';
  body.innerHTML = rows.map(r => '<tr>' + cols.map(c => `<td>${r[c] ?? ''}</td>`).join('') + '</tr>').join('');
  document.getElementById('datasetBadge').textContent = `${rows.length} rows shown`;
}

function populateSelects(cols, numericCols, products) {
  const pCol = document.getElementById('productCol');
  const pName = document.getElementById('productName');
  const tCol = document.getElementById('targetCol');
  pCol.innerHTML = '<option value="">— Select column —</option>' + cols.map(c => `<option value="${c}">${c}</option>`).join('');
  tCol.innerHTML = '<option value="">— Select target —</option>' + numericCols.map(c => `<option value="${c}">${c}</option>`).join('');
  pName.innerHTML = '<option value="">— Select product —</option>' + products.map(p => `<option value="${p}">${p}</option>`).join('');
  const colLower = cols.map(c => c.toLowerCase());
  const prodIdx = colLower.findIndex(c => c.includes('product') || c.includes('name') || c.includes('item'));
  if (prodIdx >= 0) { pCol.value = cols[prodIdx]; loadProducts(); }
  const demIdx = colLower.findIndex(c => c.includes('demand') || c.includes('sales') || c.includes('qty'));
  if (demIdx >= 0) tCol.value = cols[demIdx];
}

function loadProducts() {
  if (!uploadedData) return;
  const col = document.getElementById('productCol').value;
  const pName = document.getElementById('productName');
  if (!col) {
    pName.innerHTML = '<option value="">— Select product —</option>';
    return;
  }
  pName.innerHTML = '<option value="">— Select product —</option>' + uploadedData.products.map(p => `<option value="${p}">${p}</option>`).join('');
}

async function runPrediction() {
  const productCol = document.getElementById('productCol').value;
  const productName = document.getElementById('productName').value;
  const targetCol = document.getElementById('targetCol').value;
  const model = document.getElementById('mlModel').value;
  if (!uploadedFilename) {
    showToast('Please upload a CSV file first', 'error');
    return;
  }
  if (!productCol || !productName || !targetCol) {
    showToast('Please select all fields', 'error');
    return;
  }
  showLoading(true);
  try {
    const res = await fetch('/predict', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({filename: uploadedFilename, product_col: productCol, product_name: productName, target_col: targetCol, model_type: model})
    });
    const data = await res.json();
    showLoading(false);
    if (data.status === 'success') {
      showToast(`✅ Prediction complete for ${data.product}!`, 'success');
      document.getElementById('kpiAccuracy').textContent = data.r2;
      showResults(data);
      document.getElementById('results-section').style.display = '';
      document.getElementById('results-section').scrollIntoView({behavior: 'smooth'});
    } else {
      showToast(data.message, 'error');
    }
  } catch (e) {
    showLoading(false);
    showToast('Prediction failed: ' + e.message, 'error');
  }
}

function showResults(data) {
  document.getElementById('resultCards').innerHTML = `
    <div class="result-card" style="--accent:#667eea">
      <div class="rc-icon"><i class="fa-solid fa-chart-line"></i></div>
      <div class="rc-val">${data.predicted_demand}</div>
      <div class="rc-label">Predicted Demand (${data.model})</div>
    </div>
    <div class="result-card" style="--accent:#43e97b">
      <div class="rc-icon"><i class="fa-solid fa-calculator"></i></div>
      <div class="rc-val">${data.avg_demand}</div>
      <div class="rc-label">Average Demand</div>
    </div>
    <div class="result-card" style="--accent:#4facfe">
      <div class="rc-icon"><i class="fa-solid fa-bullseye"></i></div>
      <div class="rc-val">${data.r2}</div>
      <div class="rc-label">R² Score</div>
    </div>
    <div class="result-card" style="--accent:#fa709a">
      <div class="rc-icon"><i class="fa-solid fa-triangle-exclamation"></i></div>
      <div class="rc-val">${data.mae}</div>
      <div class="rc-label">MAE</div>
    </div>
    <div class="result-card" style="--accent:#a855f7">
      <div class="rc-icon"><i class="fa-solid fa-wave-square"></i></div>
      <div class="rc-val">${data.rmse}</div>
      <div class="rc-label">RMSE</div>
    </div>
    <div class="result-card" style="--accent:#f093fb">
      <div class="rc-icon"><i class="fa-solid fa-boxes-stacked"></i></div>
      <div class="rc-val">${data.reorder_point}</div>
      <div class="rc-label">Reorder Point</div>
    </div>
    <div class="result-card" style="--accent:#fee140">
      <div class="rc-icon"><i class="fa-solid fa-shield-halved"></i></div>
      <div class="rc-val">${data.safety_stock}</div>
      <div class="rc-label">Safety Stock</div>
    </div>`;

  // Model Comparison Table
  if (data.model_comparison) {
    const tbody = document.getElementById('comparisonTableBody');
    tbody.innerHTML = data.model_comparison.map((m, i) => `
      <tr>
        <td><span class="badge-model">${m.model}</span></td>
        <td><strong>${m.pred.toFixed(1)}</strong></td>
        <td>${m.r2.toFixed(4)}</td>
        <td>${m.mae.toFixed(4)}</td>
        <td>${m.rmse.toFixed(4)}</td>
        <td>${i == 0 ? '<i class="fa-solid fa-crown" style="color:gold;"></i>' : '<i class="fa-solid fa-minus" style="color:grey;"></i>'}</td>
      </tr>
    `).join('');
    document.getElementById('modelComparison').style.display = 'block';
  }

  const recBox = document.getElementById('recommendationBox');
  recBox.innerHTML = `<div class="rec-inner rec-${data.rec_class}"><i class="fa-solid fa-lightbulb"></i><div><strong>Inventory Recommendation</strong><p>${data.recommendation}</p></div></div>`;
  recBox.style.display = '';

  renderCharts(data);
}

function renderCharts(data) {
  if (mainChart) mainChart.destroy();
  if (barResultChart) barResultChart.destroy();
  if (scatterChart) scatterChart.destroy();
  if (trendChart) trendChart.destroy();

  const labels = data.chart_labels;
  const actual = data.actual;
  const predicted = data.predicted;
  const alt_predicted = data.alt_predicted || predicted;
  const ci_upper = data.ci_upper || predicted.map(p => p + data.rmse);
  const ci_lower = data.ci_lower || predicted.map(p => Math.max(0, p - data.rmse));

  // Main Chart with CI bands
  mainChart = new Chart(document.getElementById('mainChart'), {
    type: 'line',
    data: {labels, datasets: [
      {label: 'Actual', data: actual, borderColor: '#4facfe', backgroundColor: 'rgba(79,172,254,0.15)', tension: 0.4, fill: true, pointRadius: 4},
      {label: 'Predicted (' + data.model + ')', data: predicted, borderColor: '#fa709a', backgroundColor: 'rgba(250,112,154,0.15)', tension: 0.4, fill: false, pointRadius: 4},
      {label: 'Alt Model', data: alt_predicted, borderColor: '#667eea', borderDash: [6, 3], tension: 0.4, fill: false, pointRadius: 3},
      {label: 'CI Upper', data: ci_upper, borderColor: 'rgba(250,112,154,0.3)', backgroundColor: 'rgba(250,112,154,0.1)', fill: '-1', tension: 0.4},
      {label: 'CI Lower', data: ci_lower, borderColor: 'rgba(250,112,154,0.3)', backgroundColor: 'transparent', fill: false, tension: 0.4}
    ]},
    options: {responsive: true, plugins: {legend: {labels: {color: '#ccc'}}}, scales: {x: {ticks: {color: '#888'}}, y: {ticks: {color: '#888'}}}}
  });

  // Other charts (unchanged)
  barResultChart = new Chart(document.getElementById('barResultChart'), {
    type: 'bar',
    data: {labels: labels.slice(0,10), datasets: [
      {label: 'Actual', data: actual.slice(0,10), backgroundColor: 'rgba(79,172,254,0.7)', borderRadius: 6},
      {label: 'Predicted', data: predicted.slice(0,10), backgroundColor: 'rgba(250,112,154,0.7)', borderRadius: 6}
    ]},
    options: {responsive: true, plugins: {legend: {labels: {color: '#ccc'}}}, scales: {x: {ticks: {color: '#888'}}, y: {ticks: {color: '#888'}}}}
  });

  const scatterData = actual.map((a, i) => ({x: a, y: predicted[i]}));
  scatterChart = new Chart(document.getElementById('scatterChart'), {
    type: 'scatter',
    data: {datasets: [{label: 'Actual vs Predicted', data: scatterData, backgroundColor: 'rgba(102,126,234,0.6)', pointRadius: 5}]},
    options: {responsive: true, plugins: {legend: {labels: {color: '#ccc'}}}, scales: {x: {title: {display: true, text: 'Actual', color: '#888'}, ticks: {color: '#888'}}, y: {title: {display: true, text: 'Predicted', color: '#888'}, ticks: {color: '#888'}}}}
  });

  const ma = data.moving_avg || actual.map((_, i, arr) => {
    const s = arr.slice(Math.max(0, i - 2), i + 1);
    return s.reduce((a, b) => a + b, 0) / s.length;
  });
  trendChart = new Chart(document.getElementById('trendChart'), {
    type: 'line',
    data: {labels, datasets: [
      {label: 'Actual', data: actual, borderColor: '#667eea', tension: 0.4, pointRadius: 2, borderWidth: 1.5},
      {label: 'Moving Avg (3)', data: ma, borderColor: '#43e97b', tension: 0.4, borderWidth: 2.5, pointRadius: 0, fill: false}
    ]},
    options: {responsive: true, plugins: {legend: {labels: {color: '#ccc'}}}, scales: {x: {ticks: {color: '#888'}}, y: {ticks: {color: '#888'}}}}
  });
}

function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
}

function scrollTo(id) {
  document.getElementById(id).scrollIntoView({behavior: 'smooth'});
  document.querySelectorAll('.sb-link').forEach(l => l.classList.remove('active'));
  event.target.classList.add('active');
}

// Auto-init dashboard
if (document.getElementById('uploadZone')) initUpload();

