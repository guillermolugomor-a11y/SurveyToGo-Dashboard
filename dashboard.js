// Javascript Controller - SurveyToGo Dashboard

let rawData = [];
let charts = {};

// Candidate mapping lists
const MORENA_CANDIDATES = [
    { key: "T_P7_1", name: "Javier Bolaños" },
    { key: "T_P7_2", name: "Víctor Wero Mercado" },
    { key: "T_P7_3", name: "Luis Machuca" },
    { key: "T_P7_4", name: "Sandra Anaya" },
    { key: "T_P7_5", name: "Ale Flores" },
    { key: "T_P7_6", name: "Meggie Salgado" },
    { key: "T_P7_7", name: "Johann Moreno" },
    { key: "T_P7_8", name: "Jesús Rosales" },
    { key: "T_P7_9", name: "Agustín Alonso" },
    { key: "T_P7_10", name: "Juan Ángel Flores" },
    { key: "T_P7_11", name: "Elia Ortiz" },
    { key: "T_P7_12", name: "Paula Trade" }
];

const OPOSITION_CANDIDATES = [
    { key: "T_P16_1", name: "Jorge Argüelles" },
    { key: "T_P16_2", name: "Lucy Meza" },
    { key: "T_P16_3", name: "Jorge Meade" },
    { key: "T_P16_4", name: "Manuel Martínez Garrigos" },
    { key: "T_P16_5", name: "Daniel Terrazas" },
    { key: "T_P16_6", name: "Andy Gordillo" },
    { key: "T_P16_7", name: "Jessica Ortega" }
];

document.addEventListener("DOMContentLoaded", () => {
    // Navigation setup
    setupNavigation();
    
    // Auto-load default CSV if available on server
    loadDefaultData();

    // Event listener for custom CSV uploads
    document.getElementById("csv-upload").addEventListener("change", handleFileUpload);
    
    // Search filter for table
    document.getElementById("search-input").addEventListener("input", filterTable);

    // Modal Close
    document.getElementById("modal-close").addEventListener("click", () => {
        document.getElementById("modal-details").classList.add("hidden");
    });
});

// Setup navigation tabs
function setupNavigation() {
    const btnDashboard = document.getElementById("btn-dashboard");
    const btnCandidates = document.getElementById("btn-candidates");
    const btnTable = document.getElementById("btn-table");

    const secSummary = document.getElementById("section-charts-summary");
    const secCandidates = document.getElementById("section-charts-candidates");
    const secTable = document.getElementById("section-table");

    btnDashboard.addEventListener("click", (e) => {
        e.preventDefault();
        setActiveTab(btnDashboard);
        showSections([secSummary, secTable]);
        hideSections([secCandidates]);
    });

    btnCandidates.addEventListener("click", (e) => {
        e.preventDefault();
        setActiveTab(btnCandidates);
        showSections([secCandidates]);
        hideSections([secSummary, secTable]);
    });

    btnTable.addEventListener("click", (e) => {
        e.preventDefault();
        setActiveTab(btnTable);
        showSections([secTable]);
        hideSections([secSummary, secCandidates]);
    });
}

function setActiveTab(activeBtn) {
    document.querySelectorAll(".nav-item").forEach(btn => btn.classList.remove("active"));
    activeBtn.classList.add("active");
}

function showSections(sections) {
    sections.forEach(sec => sec.classList.remove("hidden"));
}

function hideSections(sections) {
    sections.forEach(sec => sec.classList.add("hidden"));
}

// Load default local data (encuestas_tabuladas.csv)
function loadDefaultData() {
    fetch("encuestas_tabuladas.csv")
        .then(response => {
            if (!response.ok) throw new Error("CSV local no encontrado.");
            return response.text();
        })
        .then(csvText => {
            parseCSV(csvText);
        })
        .catch(err => {
            console.log("Aviso: Cargando sin CSV local pre-cargado. Suba uno manualmente.");
        });
}

// Handle file uploading manually
function handleFileUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = function(evt) {
        parseCSV(evt.target.result);
    };
    reader.readAsText(file);
}

// Parse CSV text with PapaParse
function parseCSV(csvText) {
    Papa.parse(csvText, {
        header: true,
        dynamicTyping: true,
        skipEmptyLines: true,
        complete: function(results) {
            rawData = results.data;
            console.log("CSV cargado con éxito. Filas:", rawData.length);
            updateDashboard();
        }
    });
}

// Update all indicators, tables, and charts
function updateDashboard() {
    if (!rawData || rawData.length === 0) return;

    updateMetrics();
    buildCharts();
    buildTable(rawData);
}

// Compute key metrics
function updateMetrics() {
    const total = rawData.length;
    const completedList = rawData.filter(d => String(d.Completed).toLowerCase() === 'true');
    const completed = completedList.length;
    const rate = total > 0 ? Math.round((completed / total) * 100) : 0;

    // Avg Age calculation (F1)
    const ages = rawData.map(d => Number(d.F1)).filter(age => !isNaN(age) && age > 0);
    const avgAge = ages.length > 0 ? (ages.reduce((sum, a) => sum + a, 0) / ages.length).toFixed(1) : "N/A";

    document.getElementById("val-total-interviews").innerText = total;
    document.getElementById("val-completed-interviews").innerText = completed;
    document.getElementById("val-completion-rate").innerText = `${rate}%`;
    document.getElementById("val-avg-age").innerText = avgAge;
}

// Build Chart.js Visualizations
function buildCharts() {
    // Destroy previous charts if any to avoid rendering issues
    Object.keys(charts).forEach(key => {
        if (charts[key]) charts[key].destroy();
    });

    // 1. Voting Intention (P5_Text)
    const voteData = aggregateColumn("P5_Text");
    charts["voting-intention"] = new Chart(document.getElementById("chart-voting-intention"), {
        type: 'doughnut',
        data: {
            labels: Object.keys(voteData),
            datasets: [{
                data: Object.values(voteData),
                backgroundColor: ['#6366f1', '#ef4444', '#14b8a6', '#f59e0b', '#8b5cf6', '#3b82f6', '#ec4899', '#10b981', '#6b7280']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#fff', font: { family: 'Inter' } } }
            }
        }
    });

    // 2. Voting Rejection (P6_Text)
    const rejectionData = aggregateColumn("P6_Text");
    charts["voting-rejection"] = new Chart(document.getElementById("chart-voting-rejection"), {
        type: 'pie',
        data: {
            labels: Object.keys(rejectionData),
            datasets: [{
                data: Object.values(rejectionData),
                backgroundColor: ['#ef4444', '#6366f1', '#14b8a6', '#f59e0b', '#8b5cf6', '#ec4899', '#10b981', '#3b82f6', '#6b7280']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#fff', font: { family: 'Inter' } } }
            }
        }
    });

    // 3. Media consumption (P1_Text)
    const mediaData = aggregateColumn("P1_Text");
    charts["media-consumption"] = new Chart(document.getElementById("chart-media-consumption"), {
        type: 'bar',
        data: {
            labels: Object.keys(mediaData),
            datasets: [{
                label: 'Cantidad de menciones',
                data: Object.values(mediaData),
                backgroundColor: '#14b8a6',
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { ticks: { color: '#9ca3af' }, grid: { color: 'rgba(255,255,255,0.05)' } },
                y: { ticks: { color: '#9ca3af' }, grid: { display: false } }
            }
        }
    });

    // 4. Candidate Knowledge (Morena)
    const morenaLabels = MORENA_CANDIDATES.map(c => c.name);
    const morenaRates = MORENA_CANDIDATES.map(c => calculateKnowledgeRate(c.key));
    charts["morena-knowledge"] = new Chart(document.getElementById("chart-candidates-knowledge"), {
        type: 'bar',
        data: {
            labels: morenaLabels,
            datasets: [{
                label: '% de Conocimiento',
                data: morenaRates,
                backgroundColor: 'rgba(99, 102, 241, 0.85)',
                borderColor: '#6366f1',
                borderWidth: 1,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: '#9ca3af', font: { size: 10 } }, grid: { display: false } },
                y: { min: 0, max: 100, ticks: { color: '#9ca3af', callback: v => `${v}%` }, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });

    // 5. Candidate Knowledge (Opposition)
    const opLabels = OPOSITION_CANDIDATES.map(c => c.name);
    const opRates = OPOSITION_CANDIDATES.map(c => calculateKnowledgeRate(c.key));
    charts["opposition-knowledge"] = new Chart(document.getElementById("chart-opposition-knowledge"), {
        type: 'bar',
        data: {
            labels: opLabels,
            datasets: [{
                label: '% de Conocimiento',
                data: opRates,
                backgroundColor: 'rgba(245, 158, 11, 0.85)',
                borderColor: '#f59e0b',
                borderWidth: 1,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: '#9ca3af', font: { size: 10 } }, grid: { display: false } },
                y: { min: 0, max: 100, ticks: { color: '#9ca3af', callback: v => `${v}%` }, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

// Helper to count frequencies in a column
function aggregateColumn(colName) {
    const counts = {};
    rawData.forEach(row => {
        let val = row[colName];
        if (val === null || val === undefined || val === "") {
            val = "Sin respuesta / Nulo";
        }
        counts[val] = (counts[val] || 0) + 1;
    });
    return counts;
}

// Calculate % of respondents who have heard of candidate (P7/P16 answer was "Si" / Code = 1)
function calculateKnowledgeRate(topicPrefix) {
    const colName = `${topicPrefix}_Text`;
    const validRows = rawData.filter(row => row[colName] !== null && row[colName] !== undefined && row[colName] !== "");
    if (validRows.length === 0) return 0;

    const positiveCount = validRows.filter(row => {
        const val = String(row[colName]).toLowerCase();
        return val.includes("si") || val.includes("sí");
    }).length;

    return Math.round((positiveCount / validRows.length) * 100);
}

// Populate Table rows
function buildTable(data) {
    const tbody = document.querySelector("#table-interviews tbody");
    tbody.innerHTML = "";

    data.forEach(row => {
        const tr = document.createElement("tr");

        const statusClass = String(row.Completed).toLowerCase() === 'true' ? 'badge-success' : 'badge-warning';
        const statusText = String(row.Completed).toLowerCase() === 'true' ? 'Completo' : 'Incompleto';

        tr.innerHTML = `
            <td>${row.InterviewID || "N/A"}</td>
            <td>${formatDate(row.Date)}</td>
            <td>${row.SurveyorName || "N/A"}</td>
            <td>${row.Duration || "00:00"}</td>
            <td>${row.F1 || "-"}</td>
            <td>${row.F4_Text || "-"}</td>
            <td>${row.F3_Text || "-"}</td>
            <td><span class="badge ${statusClass}">${statusText}</span></td>
            <td>
                <button class="btn-icon btn-view-details" data-id="${row.InterviewID}">
                    <i class="fa-solid fa-eye"></i>
                </button>
            </td>
        `;

        tbody.appendChild(tr);
    });

    // Add click event for view details buttons
    document.querySelectorAll(".btn-view-details").forEach(btn => {
        btn.addEventListener("click", (e) => {
            const id = btn.getAttribute("data-id");
            showInterviewDetails(id);
        });
    });
}

function formatDate(dateStr) {
    if (!dateStr) return "-";
    try {
        const date = new Date(dateStr);
        return date.toLocaleDateString('es-MX', { day: '2-digit', month: '2-digit', year: 'numeric' }) + 
               " " + date.toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
        return dateStr;
    }
}

// Search and filter table records
function filterTable(e) {
    const searchVal = e.target.value.toLowerCase();
    const filtered = rawData.filter(row => {
        const id = String(row.InterviewID || "").toLowerCase();
        const surveyor = String(row.SurveyorName || "").toLowerCase();
        const date = String(row.Date || "").toLowerCase();
        return id.includes(searchVal) || surveyor.includes(searchVal) || date.includes(searchVal);
    });
    buildTable(filtered);
}

// Display Detailed Responses in Modal
function showInterviewDetails(interviewId) {
    const row = rawData.find(d => String(d.InterviewID) === String(interviewId));
    if (!row) return;

    const modalBody = document.getElementById("modal-content");
    modalBody.innerHTML = "";

    // Group info sections
    const metaSection = document.createElement("div");
    metaSection.innerHTML = `
        <h4 class="modal-section-title">Información de Cabecera</h4>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-top: 8px;">
            <p class="modal-q-text">ID: <strong style="color: #fff">${row.InterviewID}</strong></p>
            <p class="modal-q-text">Encuestador: <strong style="color: #fff">${row.SurveyorName}</strong></p>
            <p class="modal-q-text">Fecha: <strong style="color: #fff">${formatDate(row.Date)}</strong></p>
            <p class="modal-q-text">Modelo del Dispositivo: <strong style="color: #fff">${row.DeviceModel || "Web App"}</strong></p>
        </div>
    `;
    modalBody.appendChild(metaSection);

    // Section 1: Filtros
    const filtersSection = document.createElement("div");
    filtersSection.innerHTML = `<h4 class="modal-section-title">FILTROS</h4>`;
    addQuestionResult(filtersSection, "F1. Edad de la persona", row.F1);
    addQuestionResult(filtersSection, "F2. Credencial de Elector de Morelos", row.F2_Text);
    addQuestionResult(filtersSection, "F3. Municipio donde vive", row.F3_Text);
    addQuestionResult(filtersSection, "F4. Sexo anotado", row.F4_Text);
    modalBody.appendChild(filtersSection);

    // Section 2: Consumo de medios
    const mediaSection = document.createElement("div");
    mediaSection.innerHTML = `<h4 class="modal-section-title">I. CONSUMO DE MEDIOS</h4>`;
    addQuestionResult(mediaSection, "1. ¿En qué medio confía más?", row.P1_Text);
    addQuestionResult(mediaSection, "2. ¿Qué tanto le interesa la política?", row.P2_Text);
    modalBody.appendChild(mediaSection);

    // Section 3: Situación actual
    const currentSection = document.createElement("div");
    currentSection.innerHTML = `<h4 class="modal-section-title">II. SITUACIÓN ACTUAL</h4>`;
    addQuestionResult(currentSection, "3. ¿Las cosas en Morelos van en dirección correcta?", row.P3_Text);
    addQuestionResult(currentSection, "4. Problema más importante en Cuernavaca", row.P4);
    modalBody.appendChild(currentSection);

    // Section 4: Votación por partido
    const voteSection = document.createElement("div");
    voteSection.innerHTML = `<h4 class="modal-section-title">III. INTENCIÓN DE VOTO</h4>`;
    addQuestionResult(voteSection, "5. ¿Por cuál partido votaría para Presidente Municipal?", row.P5_Text);
    addQuestionResult(voteSection, "6. ¿Por cuál partido NUNCA votaría?", row.P6_Text);
    modalBody.appendChild(voteSection);

    // Open Modal
    document.getElementById("modal-details").classList.remove("hidden");
}

function addQuestionResult(container, qText, aText) {
    const div = document.createElement("div");
    div.className = "modal-q-item";
    div.style.marginTop = "8px";
    div.innerHTML = `
        <div class="modal-q-text">${qText}</div>
        <div class="modal-q-ans">${aText || "Sin respuesta / Salteado"}</div>
    `;
    container.appendChild(div);
}
