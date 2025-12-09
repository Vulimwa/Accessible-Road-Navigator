// Report form handling
const API_BASE_URL = "http://localhost:8000/api";
let reportMap;
let reportMarker;
let currentLocation = { lat: -1.2921, lon: 36.8219 };
let recordingMediaRecorder;

// Initialize report map
function initReportMap() {
  reportMap = new maplibregl.Map({
    container: "reportMap",
    style:
      "https://basemaps.cartocdn.com/gl/positron-nolabels-gl-style/style.json",
    center: [currentLocation.lon, currentLocation.lat],
    zoom: 14,
  });

  reportMap.on("load", () => {
    // Get current location
    ARN.Location.getCurrentPosition()
      .then((pos) => {
        currentLocation = pos;
        reportMap.flyTo({
          center: [pos.lon, pos.lat],
          zoom: 15,
          duration: 500,
        });
        addReportMarker(pos.lat, pos.lon);
        updateGPSDisplay(pos);
      })
      .catch((error) => {
        console.log("Location permission denied or unavailable:", error);
      });

    // Click to place marker
    reportMap.on("click", (e) => {
      const { lat, lng } = e.lngLat;
      addReportMarker(lat, lng);
      currentLocation = { lat, lon: lng };
      updateGPSDisplay({ lat, lon: lng });
    });
  });
}

function addReportMarker(lat, lon) {
  if (reportMarker) {
    reportMarker.remove();
  }

  const el = document.createElement("div");
  el.style.width = "30px";
  el.style.height = "30px";
  el.style.backgroundColor = "#C1121F";
  el.style.border = "3px solid #000000";
  el.style.borderRadius = "50%";
  el.style.cursor = "pointer";

  reportMarker = new maplibregl.Marker(el, { draggable: true })
    .setLngLat([lon, lat])
    .addTo(reportMap);

  reportMarker.on("dragend", () => {
    const { lng, lat } = reportMarker.getLngLat();
    currentLocation = { lat, lon: lng };
    updateGPSDisplay(currentLocation);
  });
}

function updateGPSDisplay(pos) {
  document.getElementById("gpsLocation").value = `${pos.lat.toFixed(
    6
  )}, ${pos.lon.toFixed(6)}`;
}

// GPS Update Button
document.getElementById("updateGpsBtn").addEventListener("click", async () => {
  try {
    const pos = await ARN.Location.getCurrentPosition();
    currentLocation = pos;
    reportMap.flyTo({
      center: [pos.lon, pos.lat],
      zoom: 15,
    });
    addReportMarker(pos.lat, pos.lon);
    updateGPSDisplay(pos);
    showAlert("Location updated", "success");
  } catch (error) {
    showAlert("Could not update location: " + error, "danger");
  }
});

// Photo Upload Handling
document.getElementById("photoUpload").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;

  try {
    // Show preview
    const reader = new FileReader();
    reader.onload = (event) => {
      document.getElementById("previewImage").src = event.target.result;
      document.getElementById("photoPreview").style.display = "block";
    };
    reader.readAsDataURL(file);

    // Compress image
    const compressed = await ARN.Image.compressImage(file);
    // Store compressed blob for later upload
    e.target.dataset.compressed = compressed;
  } catch (error) {
    showAlert("Error processing image: " + error, "danger");
  }
});

// Audio Recording
let isRecording = false;
let recordedChunks = [];

document.getElementById("recordBtn").addEventListener("click", async () => {
  try {
    const { mediaRecorder, stream } = await ARN.Audio.recordAudio();
    recordingMediaRecorder = mediaRecorder;
    recordedChunks = [];

    mediaRecorder.ondataavailable = (e) => recordedChunks.push(e.data);
    mediaRecorder.onstop = () => {
      const blob = new Blob(recordedChunks, { type: "audio/webm" });
      document.getElementById("audioNote").dataset.blob = blob;
    };

    mediaRecorder.start();
    isRecording = true;

    document.getElementById("recordBtn").style.display = "none";
    document.getElementById("stopRecordBtn").style.display = "inline-block";

    const status = document.getElementById("recordingStatus");
    status.style.display = "block";
    status.textContent = "Recording... Speak now";

    ARN.Vibration.pulse();
  } catch (error) {
    showAlert("Microphone access denied: " + error, "danger");
  }
});

document.getElementById("stopRecordBtn").addEventListener("click", () => {
  if (recordingMediaRecorder) {
    recordingMediaRecorder.stop();
    isRecording = false;

    document.getElementById("recordBtn").style.display = "inline-block";
    document.getElementById("stopRecordBtn").style.display = "none";
    document.getElementById("playRecordBtn").style.display = "inline-block";

    const status = document.getElementById("recordingStatus");
    status.textContent = "Recording saved. Click Play to listen.";

    ARN.Vibration.success();
  }
});

document.getElementById("playRecordBtn").addEventListener("click", () => {
  if (document.getElementById("audioNote").dataset.blob) {
    const blob = document.getElementById("audioNote").dataset.blob;
    const audio = new Audio(URL.createObjectURL(blob));
    audio.play();
  }
});

// Form Submit
document.getElementById("reportForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const formData = {
    category: document.getElementById("category").value,
    severity: document.getElementById("severity").value,
    description: document.getElementById("description").value,
    street_address: document.getElementById("streetAddress").value,
    area_landmark: document.getElementById("landmark").value,
    anonymous: document.getElementById("anonymousReport").checked,
    location: {
      type: "Point",
      coordinates: [currentLocation.lon, currentLocation.lat],
    },
    gps_accuracy: currentLocation.accuracy || null,
  };

  try {
    // Create report
    const response = await fetch(`${API_BASE_URL}/reports/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${
          ARN.API.getAuthToken ? ARN.API.getAuthToken() : ""
        }`,
      },
      body: JSON.stringify(formData),
    });

    const report = await response.json();

    if (!response.ok) {
      throw new Error(report.detail || "Failed to create report");
    }

    // Upload photo if present
    if (document.getElementById("photoUpload").files.length > 0) {
      const photoFormData = new FormData();
      photoFormData.append(
        "file",
        document.getElementById("photoUpload").files[0]
      );
      photoFormData.append(
        "description",
        document.getElementById("category").value
      );

      await fetch(`${API_BASE_URL}/media/upload_report_media/`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${
            ARN.API.getAuthToken ? ARN.API.getAuthToken() : ""
          }`,
        },
        body: photoFormData,
      });
    }

    showAlert(
      "Report submitted successfully! Thank you for helping improve accessibility.",
      "success"
    );
    ARN.Vibration.success();

    // Reset form
    document.getElementById("reportForm").reset();
    document.getElementById("photoPreview").style.display = "none";
    setTimeout(() => (window.location.href = "map.html"), 2000);
  } catch (error) {
    showAlert("Error submitting report: " + error, "danger");
    ARN.Vibration.error();
  }
});

function showAlert(message, type) {
  const alert = document.createElement("div");
  alert.className = `alert alert-arn-${type}`;
  alert.textContent = message;
  alert.style.position = "fixed";
  alert.style.top = "100px";
  alert.style.right = "20px";
  alert.style.zIndex = "1000";
  alert.style.maxWidth = "400px";
  document.body.appendChild(alert);

  setTimeout(() => alert.remove(), 4000);
}

// Initialize on page load
document.addEventListener("DOMContentLoaded", initReportMap);
