// stt.js - Speech-to-Text for ARN
// Usage: window.arnSTT.listen(callback, options)

const arnSTT = {
  recognition: null,
  isRecognizing: false,
  listen: function (callback, opts = {}) {
    if (
      !("webkitSpeechRecognition" in window) &&
      !("SpeechRecognition" in window)
    ) {
      window.arnTTS.speak(
        "Voice commands are best supported on Chrome browser."
      );
      return;
    }
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    this.recognition = new SpeechRecognition();
    this.recognition.lang = opts.lang || "en-US";
    this.recognition.interimResults = false;
    this.recognition.maxAlternatives = 1;
    this.recognition.onresult = function (event) {
      const transcript = event.results[0][0].transcript;
      callback(transcript);
    };
    this.recognition.onerror = function (event) {
      window.arnTTS.speak("I did not hear anything. Please try again.");
    };
    this.recognition.onend = function () {
      arnSTT.isRecognizing = false;
    };
    arnSTT.isRecognizing = true;
    this.recognition.start();
    window.arnTTS.speak("Listening. Please speak.");
  },
  stop: function () {
    if (this.recognition && this.isRecognizing) {
      this.recognition.stop();
      this.isRecognizing = false;
    }
  },
};
window.arnSTT = arnSTT;
