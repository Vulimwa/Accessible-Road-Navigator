// tts.js - Text-to-Speech for ARN
// Usage: window.arnTTS.speak(text, options)

const arnTTS = {
  speak: function (text, opts = {}) {
    if (!("speechSynthesis" in window)) {
      alert("Sorry, your browser does not support Text-to-Speech.");
      return;
    }
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = opts.lang || "en-US";
    utter.rate = opts.rate || 1;
    utter.pitch = opts.pitch || 1;
    utter.volume = opts.volume || 1;
    window.speechSynthesis.cancel(); // Stop any ongoing speech
    window.speechSynthesis.speak(utter);
  },
  stop: function () {
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  },
};
window.arnTTS = arnTTS;
