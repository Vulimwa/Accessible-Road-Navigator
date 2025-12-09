// Web Speech API integration for TTS (Text-to-Speech) and STT (Speech-to-Text)
// This script provides reusable functions for TTS and STT, and simple UI hooks for demo.

// ---- TEXT TO SPEECH (TTS) ----
function speakText(text, lang = "en-US", rate = 1) {
  if (!("speechSynthesis" in window)) {
    alert("Sorry, your browser does not support Text-to-Speech.");
    return;
  }
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = lang;
  utterance.rate = rate;
  window.speechSynthesis.speak(utterance);
}

// ---- SPEECH TO TEXT (STT) ----
let recognition;
let isRecognizing = false;

function startRecognition(onResult, lang = "en-US") {
  if (
    !("webkitSpeechRecognition" in window) &&
    !("SpeechRecognition" in window)
  ) {
    alert("Sorry, your browser does not support Speech Recognition.");
    return;
  }
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;
  recognition = new SpeechRecognition();
  recognition.lang = lang;
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;
  recognition.onresult = function (event) {
    const transcript = event.results[0][0].transcript;
    if (onResult) onResult(transcript);
  };
  recognition.onerror = function (event) {
    alert("Speech recognition error: " + event.error);
  };
  recognition.onend = function () {
    isRecognizing = false;
  };
  isRecognizing = true;
  recognition.start();
}

function stopRecognition() {
  if (recognition && isRecognizing) {
    recognition.stop();
    isRecognizing = false;
  }
}

// ---- OPTIONAL: Simple UI Demo ----
document.addEventListener("DOMContentLoaded", function () {
  // Add demo TTS button if not present
  if (!document.getElementById("arn-tts-demo")) {
    const ttsBtn = document.createElement("button");
    ttsBtn.id = "arn-tts-demo";
    ttsBtn.className = "btn btn-arn-outline";
    ttsBtn.innerText = "🔊 Demo: Speak Welcome";
    ttsBtn.style.margin = "1rem";
    ttsBtn.onclick = function () {
      speakText("Welcome to Accessible Roads Navigator.");
    };
    document.body.appendChild(ttsBtn);
  }

  // Add demo STT button and output if not present
  if (!document.getElementById("arn-stt-demo")) {
    const sttBtn = document.createElement("button");
    sttBtn.id = "arn-stt-demo";
    sttBtn.className = "btn btn-arn-outline";
    sttBtn.innerText = "🎤 Demo: Speak to Text";
    sttBtn.style.margin = "1rem";
    const sttOut = document.createElement("div");
    sttOut.id = "arn-stt-output";
    sttOut.style.margin = "1rem";
    sttBtn.onclick = function () {
      sttOut.innerText = "Listening...";
      startRecognition(function (transcript) {
        sttOut.innerText = "You said: " + transcript;
      });
    };
    document.body.appendChild(sttBtn);
    document.body.appendChild(sttOut);
  }
});

// Export functions for use in other scripts
window.arnTTS = speakText;
window.arnSTT = startRecognition;
window.arnStopSTT = stopRecognition;
