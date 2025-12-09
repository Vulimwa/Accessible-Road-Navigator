// Web Speech API for voice commands and navigation
const API_BASE_URL = "http://localhost:8000/api";
let currentNavSession = null;
let isListening = false;
let recognitionInstance;

function initializeNavigation() {
  // Speech recognition is now handled by arnSTT in app.js

  // Get current location
  ARN.Location.getCurrentPosition().then((pos) => {
    document.getElementById("currentLat").textContent = pos.lat.toFixed(6);
    document.getElementById("currentLon").textContent = pos.lon.toFixed(6);
    document.getElementById("locationPermission").style.display = "none";
  });

  // Attach click handlers to voice command buttons
  document.querySelectorAll(".voice-cmd-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const command = btn.dataset.command;
      processVoiceCommand(command);
    });
  });

  // Audio controls
  document.getElementById("volumeControl").addEventListener("change", (e) => {
    window.speechSynthesis.cancel();
  });

  document.getElementById("speechRate").addEventListener("change", (e) => {
    window.speechSynthesis.cancel();
  });
}

async function processVoiceCommand(command) {
  // This is now handled by handleVoiceCommand in app.js
  // Kept for legacy support if called directly
  window.handleVoiceCommand(command, (msg) => speakMessage(msg));
}

async function handleNearestFeature(type) {
  try {
    const pos = await ARN.Location.getCurrentPosition();
    const response = await fetch(
      `${API_BASE_URL}/navigation/nearest/?lat=${pos.lat}&lon=${pos.lon}&type=${type}`
    );
    const data = await response.json();

    if (data.feature) {
      const feature = data.feature;
      const message = `${
        type === "footbridge" ? "Footbridge" : "Zebra crossing"
      } ${feature.distance_meters} meters to your ${
        feature.distance_meters < 100 ? "left" : "right"
      }. ${feature.safety_notes || ""}`;

      displayInstruction(message, data.navigation_hint);
      await speakMessage(message);

      // Start session
      currentNavSession = {
        featureId: feature.id,
        featureName: feature.name,
        distance: feature.distance_meters,
      };

      document.getElementById("destinationCard").style.display = "block";
      document.getElementById("destName").textContent = feature.name;
      document.getElementById("destDistance").textContent =
        feature.distance_meters;
      document.getElementById("destStatus").textContent = feature.status;
      document.getElementById(
        "destStatus"
      ).className = `status-${feature.status}`;
    } else {
      await speakMessage(
        `No ${
          type === "footbridge" ? "footbridge" : "zebra crossing"
        } found nearby.`
      );
    }
  } catch (error) {
    throw error;
  }
}

async function startNavigation() {
  try {
    const pos = await ARN.Location.getCurrentPosition();
    const response = await fetch(`${API_BASE_URL}/navigation/start_session/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        lat: pos.lat,
        lon: pos.lon,
        feature_id: currentNavSession.featureId,
      }),
    });

    const data = await response.json();
    currentNavSession.sessionId = data.session_id;

    await speakMessage(
      `Navigation started to ${currentNavSession.featureName}. Let's go!`
    );
    updateStatusText("🧭 Navigation in progress");
    ARN.Vibration.pulse3();

    // Get first instruction
    await getNextInstruction();
  } catch (error) {
    throw error;
  }
}

async function getNextInstruction() {
  if (!currentNavSession?.sessionId) return;

  try {
    const response = await fetch(
      `${API_BASE_URL}/navigation/next_instruction/?session_id=${currentNavSession.sessionId}`
    );
    const data = await response.json();

    if (data.instruction) {
      const instruction = data.instruction;
      displayInstruction(
        instruction.instruction_text,
        instruction.spoken_instruction
      );
      await speakMessage(instruction.spoken_instruction);
      ARN.Vibration.pulse();
    } else {
      await speakMessage("You have arrived at your destination!");
      ARN.Vibration.success();
      currentNavSession = null;
      document.getElementById("destinationCard").style.display = "none";
    }
  } catch (error) {
    console.error("Error getting instruction:", error);
  }
}

function displayInstruction(text, spoken) {
  const display = document.getElementById("instructionDisplay");
  display.innerHTML = `
        <h3 style="color: #0a3d62;">${text}</h3>
        <p>${spoken || ""}</p>
        <button class="btn btn-sm btn-arn mt-2" onclick="window.arnTTS.speak('${(
          spoken || text
        ).replace(/'/g, "\\'")}')">
            Play Again
        </button>
    `;
}

function repeatLastInstruction() {
  const instruction = document.getElementById("instructionDisplay").innerText;
  if (instruction) {
    window.arnTTS.speak(instruction);
  }
}

function describeLocation() {
  ARN.Location.getCurrentPosition().then((pos) => {
    const message = `You are at latitude ${pos.lat.toFixed(
      4
    )}, longitude ${pos.lon.toFixed(
      4
    )}. Location accuracy is approximately ${Math.round(pos.accuracy)} meters.`;
    displayInstruction("Current Location", message);
    speakMessage(message);
  });
}

function stopNavigation() {
  currentNavSession = null;
  document.getElementById("destinationCard").style.display = "none";
  document.getElementById("instructionDisplay").innerHTML =
    '<h3 style="color: #C1121F;">Navigation stopped</h3>';
  speakMessage("Navigation stopped.");
  updateStatusText("Ready. Say a command.");
}

function speakMessage(message) {
  // Use arnTTS for all speech
  window.arnTTS.speak(message);
}

function speakHelp() {
  const help = `Available commands: Say nearest footbridge, nearest zebra, start guidance, where am I, repeat, or stop. For high contrast mode, press the button at the top right.`;
  window.arnTTS.speak(help);
  updateStatusText("Help requested");
}

function addToCommandHistory(command) {
  const history = document.getElementById("commandHistory");
  const item = document.createElement("div");
  item.className = "small mb-1 p-1 border-bottom";
  item.textContent = `• ${command}`;
  history.prepend(item);

  // Keep only last 5
  while (history.children.length > 5) {
    history.removeChild(history.lastChild);
  }
}

function updateStatusText(text) {
  document.getElementById("statusText").textContent = text;
}

// Expose navigation functions for app.js
window.arnFindNearest = function(type) {
  if (type === 'footbridge') handleNearestFeature('footbridge');
  else if (type === 'zebra') handleNearestFeature('zebra_crossing');
};
window.arnStartGuidance = startNavigation;
window.arnLocateMe = describeLocation;
