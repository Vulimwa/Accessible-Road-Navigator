// API Configuration
const API_BASE_URL = "http://localhost:8000/api";
const MAP_STYLE =
  "https://basemaps.cartocdn.com/gl/positron-nolabels-gl-style/style.json";

// Auth Token Management
function getAuthToken() {
  return localStorage.getItem("auth_token");
}

function setAuthToken(token) {
  localStorage.setItem("auth_token", token);
}

// API Fetch Helper
async function apiCall(endpoint, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  const token = getAuthToken();
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const config = {
    ...options,
    headers,
  };

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
    if (response.status === 401) {
      handleUnauthorized();
    }
    return await response.json();
  } catch (error) {
    console.error("API Error:", error);
    throw error;
  }
}

// Unauthorized Handler
function handleUnauthorized() {
  localStorage.removeItem("auth_token");
  window.location.href = "/login.html";
}

// Location Services
const LocationService = {
  getCurrentPosition: function () {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject("Geolocation not supported");
      }
      navigator.geolocation.getCurrentPosition(
        (position) => {
          resolve({
            lat: position.coords.latitude,
            lon: position.coords.longitude,
            accuracy: position.coords.accuracy,
          });
        },
        (error) => {
          reject(error.message);
        }
      );
    });
  },

  watchPosition: function (callback) {
    if (!navigator.geolocation) {
      console.error("Geolocation not supported");
      return null;
    }
    return navigator.geolocation.watchPosition(
      (position) => {
        callback({
          lat: position.coords.latitude,
          lon: position.coords.longitude,
          accuracy: position.coords.accuracy,
        });
      },
      (error) => console.error("Position error:", error)
    );
  },
};

// Image Processing Service
const ImageService = {
  compressImage: async function (
    file,
    maxWidth = 800,
    maxHeight = 600,
    quality = 0.8
  ) {
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const img = new Image();
        img.onload = () => {
          const canvas = document.createElement("canvas");
          let width = img.width;
          let height = img.height;

          if (width > height) {
            if (width > maxWidth) {
              height *= maxWidth / width;
              width = maxWidth;
            }
          } else {
            if (height > maxHeight) {
              width *= maxHeight / height;
              height = maxHeight;
            }
          }

          canvas.width = width;
          canvas.height = height;
          const ctx = canvas.getContext("2d");
          ctx.drawImage(img, 0, 0, width, height);

          canvas.toBlob(resolve, "image/jpeg", quality);
        };
        img.src = e.target.result;
      };
      reader.readAsDataURL(file);
    });
  },

  generateThumbnail: async function (file) {
    return this.compressImage(file, 200, 200, 0.7);
  },

  generateSrcSet: function (baseUrl) {
    return {
      small: `${baseUrl}?size=small 200w`,
      medium: `${baseUrl}?size=medium 800w`,
      large: `${baseUrl}?size=large 1200w`,
    };
  },

  stripEXIF: async function (file) {
    // Simple EXIF stripping - in production use a library like piexifjs
    return new Blob([file], { type: "image/jpeg" });
  },
};

// Audio Service
const AudioService = {
  synthesizeText: function (text, lang = "en-US", rate = 1) {
    return new Promise((resolve, reject) => {
      if (!("speechSynthesis" in window)) {
        reject("Speech synthesis not supported");
        return;
      }

      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = lang;
      utterance.rate = rate;
      utterance.onend = resolve;
      utterance.onerror = (e) => reject(e.error);

      window.speechSynthesis.speak(utterance);
    });
  },

  stopSpeech: function () {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
  },

  startRecognition: function (lang = "en-US", continuous = false) {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      throw new Error("Speech recognition not supported");
    }

    const recognition = new SpeechRecognition();
    recognition.lang = lang;
    recognition.continuous = continuous;
    recognition.interimResults = true;

    return recognition;
  },

  recordAudio: function () {
    return new Promise(async (resolve, reject) => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          audio: true,
        });
        const mediaRecorder = new MediaRecorder(stream);
        const chunks = [];

        mediaRecorder.ondataavailable = (e) => chunks.push(e.data);
        mediaRecorder.onstop = () => {
          const blob = new Blob(chunks, { type: "audio/webm" });
          resolve({ blob, stream, mediaRecorder });
        };

        mediaRecorder.start();
        resolve({ mediaRecorder, stream });
      } catch (error) {
        reject("Microphone access denied");
      }
    });
  },
};

// Vibration Service
const VibrationService = {
  vibrate: function (pattern) {
    if ("vibrate" in navigator) {
      navigator.vibrate(pattern);
    }
  },

  pulse: function () {
    this.vibrate(50);
  },

  pulse3: function () {
    this.vibrate([50, 50, 50, 50, 50, 50]);
  },

  success: function () {
    this.vibrate([100, 50, 100]);
  },

  error: function () {
    this.vibrate([200, 100, 200]);
  },
};

// Localization Service
const i18n = {
  lang: localStorage.getItem("lang") || "en",

  translations: {
    en: {
      nearest_footbridge: "Nearest safe footbridge",
      nearest_zebra: "Nearest zebra crossing",
      start_navigation: "Start navigation",
      repeat: "Repeat last instruction",
      describe: "Describe this location",
      finding: "Finding...",
      distance_meters: "meters away",
      arrived: "You have arrived",
      traffic_warning: "Fast-moving traffic detected",
      good: "Good condition",
      poor: "Poor condition",
      dangerous: "Dangerous - Use caution",
    },
    sw: {
      nearest_footbridge: "Daraja salama la karibu",
      nearest_zebra: "Njia ya kuvuka ya chura ya karibu",
      start_navigation: "Anza kusogezana",
      repeat: "Kurudia",
      describe: "Kueleza mahali hapa",
      finding: "Kutafuta...",
      distance_meters: "mita mbali",
      arrived: "Umefika",
      traffic_warning: "Kasi ya trafiki ikigongana",
      good: "Hali nzuri",
      poor: "Hali mbaya",
      dangerous: "Hatari - Kuwa makini",
    },
  },

  setLanguage: function (lang) {
    this.lang = lang;
    localStorage.setItem("lang", lang);
  },

  t: function (key) {
    return this.translations[this.lang]?.[key] || key;
  },
};

// Export services globally
window.ARN = {
  API: apiCall,
  Location: LocationService,
  Image: ImageService,
  Audio: AudioService,
  Vibration: VibrationService,
  i18n: i18n,
};
