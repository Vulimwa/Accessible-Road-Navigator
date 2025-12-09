// app.js - Main controller for ARN speech/navigation UI
// Loads TTS, STT, and navigation logic

document.addEventListener('DOMContentLoaded', function() {
  // Welcome message on app load
  arnTTS.speak('Welcome to Accessible Roads Navigator. Tap the red button to start voice navigation.');

  // Add speech buttons if not present
  if (!document.getElementById('arn-voice-btn')) {
    const voiceBtn = document.createElement('button');
    voiceBtn.id = 'arn-voice-btn';
    voiceBtn.className = 'btn btn-danger btn-lg arn-voice-btn';
    voiceBtn.innerText = 'Start Voice Navigation';
    voiceBtn.style = 'position:fixed;bottom:32px;right:32px;z-index:2000;font-size:1.5rem;padding:1.2rem 2.5rem;border-radius:50px;box-shadow:0 4px 16px rgba(0,0,0,0.15);';
    document.body.appendChild(voiceBtn);
  }
  if (!document.getElementById('arn-repeat-btn')) {
    const repeatBtn = document.createElement('button');
    repeatBtn.id = 'arn-repeat-btn';
    repeatBtn.className = 'btn btn-dark btn-lg arn-repeat-btn';
    repeatBtn.innerText = 'Play Instruction';
    repeatBtn.style = 'position:fixed;bottom:32px;right:220px;z-index:2000;font-size:1.2rem;padding:1rem 2rem;border-radius:50px;box-shadow:0 4px 16px rgba(0,0,0,0.10);';
    document.body.appendChild(repeatBtn);
  }

  // Store last instruction
  let lastInstruction = '';
  function speakAndRemember(text) {
    lastInstruction = text;
    arnTTS.speak(text);
  }

  // Voice button triggers STT
  document.getElementById('arn-voice-btn').onclick = function() {
    arnSTT.listen(function(transcript) {
      handleVoiceCommand(transcript, speakAndRemember);
    });
  };

  // Repeat button replays last instruction
  document.getElementById('arn-repeat-btn').onclick = function() {
    if (lastInstruction) arnTTS.speak(lastInstruction);
    else arnTTS.speak('No instruction to repeat yet.');
  };

  // Example: Map loaded event
  if (window.arnMapLoaded) {
    speakAndRemember('Your location is detected. You may now ask for directions.');
  }

  // Expose for navigation.js
  window.arnSpeakAndRemember = speakAndRemember;
});

// Voice command handler
function handleVoiceCommand(text, speakFn) {
  const cmd = text.trim().toLowerCase();
  if (cmd.includes('footbridge')) {
    speakFn('Finding the nearest footbridge.');
    if (window.arnFindNearest) window.arnFindNearest('footbridge');
  } else if (cmd.includes('zebra')) {
    speakFn('Finding the nearest zebra crossing.');
    if (window.arnFindNearest) window.arnFindNearest('zebra');
  } else if (cmd.includes('guide')) {
    speakFn('Starting guidance.');
    if (window.arnStartGuidance) window.arnStartGuidance();
  } else if (cmd.includes('where am i')) {
    speakFn('Locating your position.');
    if (window.arnLocateMe) window.arnLocateMe();
  } else if (cmd.includes('repeat')) {
    speakFn('Repeating last instruction.');
  } else if (cmd.includes('stop')) {
    arnTTS.stop();
    speakFn('Voice guidance stopped.');
  } else if (cmd.includes('what can you do')) {
    speakFn('You can ask for the nearest footbridge, nearest zebra crossing, start guidance, or ask where am I.');
  } else {
    speakFn('I did not understand that command.');
  }
}
