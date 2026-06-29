/**
 * 8-bit style sound effects and gentle background music using Web Audio API.
 */

const SoundEngine = (() => {
  let ctx = null;
  let musicOscillators = [];
  let musicPlaying = false;

  function getContext() {
    if (!ctx) {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
    }
    return ctx;
  }

  function playTone(freq, duration, type = "square", volume = 0.08) {
    const audio = getContext();
    const osc = audio.createOscillator();
    const gain = audio.createGain();
    osc.type = type;
    osc.frequency.value = freq;
    gain.gain.value = volume;
    gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + duration);
    osc.connect(gain);
    gain.connect(audio.destination);
    osc.start();
    osc.stop(audio.currentTime + duration);
  }

  function playMailboxOpen() {
    playTone(440, 0.1);
    setTimeout(() => playTone(554, 0.1), 80);
    setTimeout(() => playTone(659, 0.15), 160);
  }

  function playLetterSlide() {
    playTone(330, 0.08, "triangle", 0.06);
    setTimeout(() => playTone(392, 0.1, "triangle", 0.06), 100);
    setTimeout(() => playTone(523, 0.12, "triangle", 0.06), 200);
  }

  function playFavorite() {
    playTone(523, 0.1, "sine", 0.1);
    setTimeout(() => playTone(659, 0.15, "sine", 0.1), 100);
  }

  function playClick() {
    playTone(800, 0.05, "square", 0.04);
  }

  function startMusic() {
    if (musicPlaying) return;
    const audio = getContext();
    musicPlaying = true;

    const notes = [262, 294, 330, 349, 392, 330, 294, 262];
    let noteIndex = 0;

    function playNextNote() {
      if (!musicPlaying) return;
      const freq = notes[noteIndex % notes.length];
      const osc = audio.createOscillator();
      const gain = audio.createGain();
      osc.type = "sine";
      osc.frequency.value = freq;
      gain.gain.value = 0.02;
      gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.8);
      osc.connect(gain);
      gain.connect(audio.destination);
      osc.start();
      osc.stop(audio.currentTime + 0.8);
      musicOscillators.push(osc);
      noteIndex++;
      setTimeout(playNextNote, 900);
    }

    playNextNote();
  }

  function stopMusic() {
    musicPlaying = false;
    musicOscillators.forEach((osc) => {
      try { osc.stop(); } catch (_) { /* already stopped */ }
    });
    musicOscillators = [];
  }

  function toggleMusic() {
    if (musicPlaying) {
      stopMusic();
      return false;
    }
    startMusic();
    return true;
  }

  return {
    playMailboxOpen,
    playLetterSlide,
    playFavorite,
    playClick,
    toggleMusic,
    isPlaying: () => musicPlaying,
  };
})();
