// Dashboard with Charts.js
const API_BASE_URL = "http://localhost:8000/api";
let dashboardMap;
let charts = {};

async function initializeDashboard() {
  // Load statistics
  await loadDashboardStats();

  // Initialize charts
  initializeCharts();

  // Initialize map
  initializeDashboardMap();

  // Load interventions
  await loadInterventions();
}

async function loadDashboardStats() {
  try {
    const response = await fetch(`${API_BASE_URL}/analytics/dashboard_stats/`);
    const stats = await response.json();

    // Update cards
    document.getElementById("totalFeatures").textContent = stats.total_features;
    document.getElementById("goodFeatures").textContent = stats.good_features;
    document.getElementById("poorFeatures").textContent = stats.poor_features;
    document.getElementById("dangerousFeatures").textContent =
      stats.dangerous_features;
    document.getElementById("totalReports").textContent = stats.total_reports;
    document.getElementById("approvedReports").textContent =
      stats.approved_reports;
    document.getElementById("avgScore").textContent =
      stats.avg_accessibility_score.toFixed(1);

    // Store for charts
    window.dashboardStats = stats;
  } catch (error) {
    console.error("Error loading stats:", error);
  }
}

function initializeCharts() {
  // Feature Types Chart
  if (window.dashboardStats?.feature_types) {
    const ctx1 = document.getElementById("featureTypesChart").getContext("2d");
    charts.featureTypes = new Chart(ctx1, {
      type: "doughnut",
      data: {
        labels: Object.keys(window.dashboardStats.feature_types),
        datasets: [
          {
            data: Object.values(window.dashboardStats.feature_types),
            backgroundColor: [
              "#C1121F",
              "#FFAA00",
              "#00AA00",
              "#0066CC",
              "#FF6B6B",
              "#6B4CFF",
            ],
            borderColor: "#000000",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        plugins: {
          legend: { position: "bottom" },
        },
      },
    });
  }

  // Status Chart
  if (window.dashboardStats) {
    const ctx2 = document.getElementById("statusChart").getContext("2d");
    charts.status = new Chart(ctx2, {
      type: "bar",
      data: {
        labels: ["Good", "Poor", "Dangerous"],
        datasets: [
          {
            label: "Count",
            data: [
              window.dashboardStats.good_features,
              window.dashboardStats.poor_features,
              window.dashboardStats.dangerous_features,
            ],
            backgroundColor: ["#00AA00", "#FFAA00", "#C1121F"],
            borderColor: "#000000",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        scales: {
          y: { beginAtZero: true },
        },
      },
    });
  }

  // Trends Chart (mock data)
  const ctx3 = document.getElementById("trendsChart").getContext("2d");
  charts.trends = new Chart(ctx3, {
    type: "line",
    data: {
      labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
      datasets: [
        {
          label: "New Reports",
          data: [12, 19, 8, 25, 20, 18],
          borderColor: "#C1121F",
          backgroundColor: "rgba(193, 18, 31, 0.1)",
          borderWidth: 2,
          tension: 0.1,
        },
        {
          label: "Approved Reports",
          data: [10, 16, 7, 22, 18, 16],
          borderColor: "#00AA00",
          backgroundColor: "rgba(0, 170, 0, 0.1)",
          borderWidth: 2,
          tension: 0.1,
        },
      ],
    },
    options: {
      responsive: true,
      scales: {
        y: { beginAtZero: true },
      },
    },
  });
}

function initializeDashboardMap() {
  dashboardMap = new maplibregl.Map({
    container: "dashboardMap",
    style:
      "https://basemaps.cartocdn.com/gl/positron-nolabels-gl-style/style.json",
    center: [36.8219, -1.2921],
    zoom: 11,
  });

  dashboardMap.on("load", async () => {
    // Load heatmap data
    try {
      const response = await fetch(`${API_BASE_URL}/analytics/heatmap_data/`);
      const heatmapData = await response.json();

      // Convert to GeoJSON
      const geojson = {
        type: "FeatureCollection",
        features: heatmapData.map((point) => ({
          type: "Feature",
          geometry: point.geometry,
          properties: point,
        })),
      };

      dashboardMap.addSource("heatmap", {
        type: "geojson",
        data: geojson,
      });

      dashboardMap.addLayer({
        id: "heatmap-layer",
        type: "circle",
        source: "heatmap",
        paint: {
          "circle-radius": [
            "interpolate",
            ["linear"],
            ["get", "density_score"],
            0,
            5,
            100,
            20,
          ],
          "circle-color": [
            "interpolate",
            ["linear"],
            ["get", "density_score"],
            0,
            "#00AA00",
            50,
            "#FFAA00",
            100,
            "#C1121F",
          ],
          "circle-opacity": 0.7,
          "circle-stroke-width": 2,
          "circle-stroke-color": "#000000",
        },
      });
    } catch (error) {
      console.error("Error loading heatmap:", error);
    }
  });
}

async function loadInterventions() {
  try {
    const response = await fetch(`${API_BASE_URL}/analytics/recommendations/`);
    const interventions = await response.json();

    const list = document.getElementById("interventionsList");
    list.innerHTML = "";

    interventions.forEach((intervention) => {
      const card = document.createElement("div");
      card.className = "arn-card mb-2";
      card.innerHTML = `
                <div class="row">
                    <div class="col-md-8">
                        <h5>${intervention.name}</h5>
                        <p class="mb-1"><strong>Type:</strong> ${
                          intervention.type
                        }</p>
                        <p class="mb-1"><strong>Score:</strong> ${intervention.accessibility_score.toFixed(
                          1
                        )}/100</p>
                        <p class="mb-1"><strong>Impact:</strong> <span class="badge badge-${
                          intervention.impact_potential === "high"
                            ? "danger"
                            : "warning"
                        }">${intervention.impact_potential.toUpperCase()}</span></p>
                        <p class="small text-muted mb-0">${
                          intervention.recommended_action
                        }</p>
                    </div>
                    <div class="col-md-4 text-center">
                        <button class="btn btn-sm btn-arn" onclick="markIntervention(${
                          intervention.feature_id
                        })">Mark Done</button>
                    </div>
                </div>
            `;
      list.appendChild(card);
    });
  } catch (error) {
    console.error("Error loading interventions:", error);
  }
}

// Export functions
document.getElementById("exportGeoJSON").addEventListener("click", async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/features/geojson_all/`);
    const geojson = await response.json();
    downloadJSON(geojson, "features.geojson");
  } catch (error) {
    alert("Error exporting GeoJSON: " + error);
  }
});

document.getElementById("exportCSV").addEventListener("click", async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/features/?format=csv`);
    const csv = await response.text();
    downloadCSV(csv, "features.csv");
  } catch (error) {
    alert("Error exporting CSV: " + error);
  }
});

document.getElementById("exportShapefile").addEventListener("click", () => {
  alert(
    "Shapefile export is processing. You will receive an email with the download link soon."
  );
});

function downloadJSON(data, filename) {
  const blob = new Blob([JSON.stringify(data, null, 2)], {
    type: "application/json",
  });
  downloadFile(blob, filename);
}

function downloadCSV(data, filename) {
  const blob = new Blob([data], { type: "text/csv" });
  downloadFile(blob, filename);
}

function downloadFile(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

function markIntervention(featureId) {
  alert(`Intervention for feature ${featureId} marked as completed.`);
}

// Apply filters
document.getElementById("applyFilters").addEventListener("click", () => {
  const county = document.getElementById("filterCounty").value;
  const type = document.getElementById("filterType").value;
  const status = document.getElementById("filterStatus").value;

  // Reload with filters (in production, would use API parameters)
  console.log(`Filters: county=${county}, type=${type}, status=${status}`);
  alert("Filters applied (see console)");
});

// Initialize on page load
document.addEventListener("DOMContentLoaded", initializeDashboard);
