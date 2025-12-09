// Map initialization and management
let map;

let reportMarker;
const API_BASE_URL = "http://localhost:8000/api";

// Get MapTiler API key from .env or environment
const MAPTILER_KEY = window.env?.MAPTILER_API_KEY || "IFmey4OXFZFcHyGBYMZ8";

const MAP_STYLES = {
  streets:
    "https://basemaps.cartocdn.com/gl/positron-nolabels-gl-style/style.json",
  light: "https://demotiles.maplibre.org/style.json",
  dark: "https://tiles.stadiamaps.com/styles/alidade_dark.json",
  satellite: `https://api.maptiler.com/maps/satellite/style.json?key=${MAPTILER_KEY}`,
};

let currentStyle = "streets";

// Initialize map for map.html
function initializeMap() {
  map = new maplibregl.Map({
    container: "map",
    style: MAP_STYLES[currentStyle],
    center: [36.8219, -1.2921], // Nairobi, Kenya
    zoom: 12,
    pitch: 0,
    bearing: 0,
  });

  map.on("load", () => {
    addMapControls();
  });

  // Click on map to show feature details
  // Removed click event for feature details
}

// Load infrastructure features from API
async function loadFeatures() {
  try {
    const response = await fetch(`${API_BASE_URL}/features/geojson_all/`);
    const geojson = await response.json();

    // Add source
    if (!map.getSource("features")) {
      map.addSource("features", {
        type: "geojson",
        data: geojson,
        cluster: true,
        clusterMaxZoom: 14,
        clusterRadius: 50,
      });
    }

    // Add layer for clusters
    map.addLayer({
      id: "clusters",
      type: "circle",
      source: "features",
      filter: ["has", "point_count"],
      paint: {
        "circle-color": "#C1121F",
        "circle-radius": ["step", ["get", "point_count"], 15, 100, 20, 750, 30],
        "circle-stroke-width": 3,
        "circle-stroke-color": "#000000",
      },
    });

    // Add layer for unclustered points
    map.addLayer({
      id: "features-layer",
      type: "circle",
      source: "features",
      filter: ["!", ["has", "point_count"]],
      paint: {
        "circle-radius": 8,
        "circle-color": [
          "match",
          ["get", "properties", ["properties", "status"]],
          "good",
          "#00AA00",
          "poor",
          "#FFAA00",
          "dangerous",
          "#C1121F",
          "#DDDDDD",
        ],
        "circle-stroke-width": 2,
        "circle-stroke-color": "#000000",
      },
    });

    // Add heatmap layer (hidden by default)
    map.addLayer(
      {
        id: "heatmap-layer",
        type: "heatmap",
        source: "features",
        paint: {
          "heatmap-weight": [
            "interpolate",
            ["linear"],
            ["get", "properties", ["properties", "accessibility_score"]],
            0,
            0,
            100,
            1,
          ],
          "heatmap-intensity": [
            "interpolate",
            ["linear"],
            ["zoom"],
            0,
            1,
            9,
            3,
          ],
          "heatmap-color": [
            "interpolate",
            ["linear"],
            ["heatmap-density"],
            0,
            "rgba(0, 0, 0, 0)",
            0.2,
            "#FFAA00",
            0.4,
            "#C1121F",
            0.6,
            "#8B0000",
            0.8,
            "#FFFFFF",
          ],
          "heatmap-radius": ["interpolate", ["linear"], ["zoom"], 0, 2, 9, 20],
          "heatmap-opacity": ["interpolate", ["linear"], ["zoom"], 7, 1, 9, 0],
        },
      },
      "waterway-label"
    );
  } catch (error) {
    console.error("Error loading features:", error);
  }
}

// Load reports from API
async function loadReports() {
  try {
    const response = await fetch(`${API_BASE_URL}/reports/?status=approved`);
    const reports = await response.json();

    const geojson = {
      type: "FeatureCollection",
      features: reports.results.map((r) => ({
        type: "Feature",
        geometry: r.geometry,
        properties: r,
      })),
    };

    if (!map.getSource("reports")) {
      map.addSource("reports", {
        type: "geojson",
        data: geojson,
      });

      map.addLayer({
        id: "reports-layer",
        type: "circle",
        source: "reports",
        paint: {
          "circle-radius": 6,
          "circle-color": "#FF6B6B",
          "circle-stroke-width": 2,
          "circle-stroke-color": "#FFFFFF",
        },
      });
    }
  } catch (error) {
    console.error("Error loading reports:", error);
  }
}

// Add map controls
function addMapControls() {
  map.addControl(new maplibregl.NavigationControl());
  map.addControl(new maplibregl.FullscreenControl());

  // Custom zoom buttons
  document.getElementById("zoomInBtn").addEventListener("click", () => {
    map.zoomTo(map.getZoom() + 1);
  });

  document.getElementById("zoomOutBtn").addEventListener("click", () => {
    map.zoomTo(map.getZoom() - 1);
  });

  // Basemap style switcher
  document
    .getElementById("basemapStyle")
    .addEventListener("change", function (e) {
      const styleKey = e.target.value;
      if (MAP_STYLES[styleKey]) {
        currentStyle = styleKey;
        map.setStyle(MAP_STYLES[styleKey]);
        // Reload features/reports after style change
        map.once("styledata", () => {
          // Removed loading features and reports after style change
        });
      }
    });
}

// (Feature details code removed; only basemap is loaded)
