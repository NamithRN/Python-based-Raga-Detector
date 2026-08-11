"""
🎵 Voice Raaga Detector - Made with Love by Namith ❤️
Interactive modern UI with robust audio recording using sounddevice.
All audio issues fixed with proper device detection and fallback handling.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import numpy as np
import math
import time
import sys
import os

# Install sounddevice if not present
try:
    import sounddevice as sd
except ImportError:
    os.system(f"{sys.executable} -m pip install sounddevice")
    import sounddevice as sd


# ============================================================
# AUDIO DEVICE MANAGER - FIXES ALL RECORDING ISSUES
# ============================================================

class AudioDeviceManager:
    """Handles audio device detection, testing, and fallback."""

    def __init__(self):
        self.working_device = None
        self.working_samplerate = None
        self.working_channels = None
        self.device_name = "Unknown"
        self.error_log = []

    def get_all_input_devices(self):
        """List all available input devices."""
        devices = []
        try:
            all_devices = sd.query_devices()
            for i, dev in enumerate(all_devices):
                if dev['max_input_channels'] > 0:
                    devices.append({
                        'index': i,
                        'name': dev['name'],
                        'channels': dev['max_input_channels'],
                        'default_sr': dev['default_samplerate'],
                        'is_default': (i == sd.default.device[0])
                    })
        except Exception as e:
            self.error_log.append(f"Device query error: {e}")
        return devices

    def test_device(self, device_index, samplerate, channels=1, duration=0.3):
        """Test if a specific device configuration works."""
        try:
            recording = sd.rec(
                int(samplerate * duration),
                samplerate=samplerate,
                channels=channels,
                device=device_index,
                dtype='float32',
                blocking=True
            )
            sd.stop()
            if recording is not None and len(recording) > 0:
                max_val = np.max(np.abs(recording))
                return True, max_val
        except Exception as e:
            self.error_log.append(f"Device {device_index} @ {samplerate}Hz: {e}")
        return False, 0

    def find_working_device(self, callback=None):
        """Find a working audio input device with multiple fallback strategies."""
        self.error_log = []
        devices = self.get_all_input_devices()

        if not devices:
            self.error_log.append("No input devices found!")
            return False

        # Sample rates to try (in order of preference)
        sample_rates = [44100, 48000, 22050, 16000, 8000, 96000, 32000]

        # Strategy 1: Try default device first
        try:
            default_idx = sd.default.device[0]
            if default_idx is not None and default_idx >= 0:
                default_dev = sd.query_devices(default_idx)
                if default_dev['max_input_channels'] > 0:
                    if callback:
                        callback(f"Testing default: {default_dev['name']}...")

                    # Try default samplerate first
                    default_sr = int(default_dev['default_samplerate'])
                    rates_to_try = [default_sr] + [r for r in sample_rates if r != default_sr]

                    for sr in rates_to_try:
                        success, level = self.test_device(default_idx, sr, 1)
                        if success:
                            self.working_device = default_idx
                            self.working_samplerate = sr
                            self.working_channels = 1
                            self.device_name = default_dev['name']
                            return True
        except Exception as e:
            self.error_log.append(f"Default device error: {e}")

        # Strategy 2: Try all other devices
        for dev in devices:
            if callback:
                callback(f"Testing: {dev['name']}...")

            default_sr = int(dev['default_sr'])
            rates_to_try = [default_sr] + [r for r in sample_rates if r != default_sr]

            for sr in rates_to_try:
                for ch in [1, 2]:
                    if ch > dev['channels']:
                        continue
                    success, level = self.test_device(dev['index'], sr, ch)
                    if success:
                        self.working_device = dev['index']
                        self.working_samplerate = sr
                        self.working_channels = ch
                        self.device_name = dev['name']
                        return True

        # Strategy 3: Try with None (let sounddevice choose)
        if callback:
            callback("Testing system default...")
        for sr in sample_rates:
            try:
                rec = sd.rec(int(sr * 0.3), samplerate=sr, channels=1,
                             dtype='float32', blocking=True)
                sd.stop()
                if rec is not None and len(rec) > 0:
                    self.working_device = None
                    self.working_samplerate = sr
                    self.working_channels = 1
                    self.device_name = "System Default"
                    return True
            except:
                pass

        return False

    def get_error_report(self):
        """Generate a detailed error report."""
        report = "=== AUDIO DEVICE ERROR REPORT ===\n\n"

        devices = self.get_all_input_devices()
        if devices:
            report += "Available Input Devices:\n"
            for dev in devices:
                marker = " ⭐" if dev['is_default'] else ""
                report += f"  [{dev['index']}] {dev['name']}{marker}\n"
                report += f"       Channels: {dev['channels']}, "
                report += f"Sample Rate: {dev['default_sr']}Hz\n"
        else:
            report += "❌ NO INPUT DEVICES FOUND!\n"

        if self.error_log:
            report += "\nError Details:\n"
            for err in self.error_log[-10:]:
                report += f"  • {err}\n"

        report += "\n=== TROUBLESHOOTING ===\n"
        report += "1. Check if microphone is connected\n"
        report += "2. Check system audio permissions\n"
        report += "3. On Windows: Settings → Privacy → Microphone → Allow\n"
        report += "4. On macOS: System Preferences → Security → Microphone\n"
        report += "5. On Linux: Check PulseAudio/ALSA configuration\n"
        report += "6. Try: pip install sounddevice --upgrade\n"
        report += "7. Close other apps using the microphone\n"

        return report


# ============================================================
# SWARA & RAAGA DEFINITIONS
# ============================================================

SWARA_NAMES = ['Sa', 'Re♭', 'Re', 'Ga♭', 'Ga', 'Ma', 'Ma♯', 'Pa', 'Dha♭', 'Dha', 'Ni♭', 'Ni']
SWARA_SHORT = ['S', 'r', 'R', 'g', 'G', 'M', 'M♯', 'P', 'd', 'D', 'n', 'N']

RAAGA_DATABASE = {
    'Yaman': {
        'aroha': [0, 2, 4, 6, 7, 9, 11, 12],
        'avaroha': [12, 11, 9, 7, 6, 4, 2, 0],
        'vadi': 4, 'samvadi': 9,
        'thaat': 'Kalyan',
        'mood': 'Devotional, Romantic, Serene',
        'time': 'Evening (1st Prahar of Night)',
        'description': 'One of the most fundamental raagas. Uses Teevra Ma.',
        'pakad': 'N R G — M# D N S\''
    },
    'Bhairav': {
        'aroha': [0, 1, 4, 5, 7, 8, 11, 12],
        'avaroha': [12, 11, 8, 7, 5, 4, 1, 0],
        'vadi': 9, 'samvadi': 2,
        'thaat': 'Bhairav',
        'mood': 'Solemn, Devotional, Majestic',
        'time': 'Early Morning (Dawn)',
        'description': 'A morning raaga with serious devotional character.',
        'pakad': 'S r G M P — d P, G M r S'
    },
    'Bhimpalasi': {
        'aroha': [0, 3, 5, 7, 10, 12],
        'avaroha': [12, 11, 9, 7, 5, 3, 2, 0],
        'vadi': 5, 'samvadi': 0,
        'thaat': 'Kafi',
        'mood': 'Romantic, Tender, Yearning',
        'time': 'Afternoon',
        'description': 'Beautiful afternoon raaga with romantic feel.',
        'pakad': 'g M P — n P D P, M g R S'
    },
    'Malkauns': {
        'aroha': [0, 3, 5, 8, 10, 12],
        'avaroha': [12, 10, 8, 5, 3, 0],
        'vadi': 5, 'samvadi': 10,
        'thaat': 'Bhairavi',
        'mood': 'Serious, Meditative, Mystical',
        'time': 'Late Night (3rd Prahar)',
        'description': 'Pentatonic raaga of great depth and mystical quality.',
        'pakad': 'S g M d n — d M g S'
    },
    'Bhairavi': {
        'aroha': [0, 1, 3, 5, 7, 8, 10, 12],
        'avaroha': [12, 10, 8, 7, 5, 3, 1, 0],
        'vadi': 5, 'samvadi': 0,
        'thaat': 'Bhairavi',
        'mood': 'Devotional, Compassionate, Serene',
        'time': 'Morning (sung anytime as conclusion)',
        'description': 'Queen of Raagas. Uses all komal swaras.',
        'pakad': 'S r g M P — d P, g M r S'
    },
    'Darbari Kanada': {
        'aroha': [0, 2, 3, 5, 7, 8, 10, 12],
        'avaroha': [12, 10, 8, 7, 5, 3, 2, 0],
        'vadi': 2, 'samvadi': 7,
        'thaat': 'Asavari',
        'mood': 'Majestic, Grave, Royal',
        'time': 'Late Night (2nd Prahar)',
        'description': 'Majestic raaga associated with Tansen.',
        'pakad': 'S R g — M P, d M P g — M R S'
    },
    'Todi': {
        'aroha': [0, 1, 3, 6, 7, 8, 11, 12],
        'avaroha': [12, 11, 8, 7, 6, 3, 1, 0],
        'vadi': 8, 'samvadi': 3,
        'thaat': 'Todi',
        'mood': 'Pathos, Yearning, Intense',
        'time': 'Late Morning',
        'description': 'Deeply emotional raaga with intense yearning.',
        'pakad': 'S r g — M# d — d P, M# g r S'
    },
    'Marwa': {
        'aroha': [0, 1, 4, 6, 9, 11, 12],
        'avaroha': [12, 11, 9, 6, 4, 1, 0],
        'vadi': 9, 'samvadi': 2,
        'thaat': 'Marwa',
        'mood': 'Restless, Intense, Sunset',
        'time': 'Evening (Sunset)',
        'description': 'Sunset raaga creating restless contemplation. No Pa.',
        'pakad': 'r G — M# D N D — N r\' S\''
    },
    'Kafi': {
        'aroha': [0, 2, 3, 5, 7, 9, 10, 12],
        'avaroha': [12, 10, 9, 7, 5, 3, 2, 0],
        'vadi': 7, 'samvadi': 0,
        'thaat': 'Kafi',
        'mood': 'Romantic, Playful, Spring-like',
        'time': 'Late Night',
        'description': 'Romantic raaga associated with Holi.',
        'pakad': 'S R g M P — D n P, M g R S'
    },
    'Bihag': {
        'aroha': [0, 4, 5, 6, 7, 9, 11, 12],
        'avaroha': [12, 11, 9, 7, 5, 4, 2, 0],
        'vadi': 4, 'samvadi': 9,
        'thaat': 'Bilawal',
        'mood': 'Romantic, Dreamy, Beautiful',
        'time': 'Late Night (2nd Prahar)',
        'description': 'Romantic raaga with characteristic M M# P movement.',
        'pakad': 'S G M M# P — G M G R S'
    },
    'Des': {
        'aroha': [0, 2, 4, 5, 7, 9, 10, 12],
        'avaroha': [12, 11, 9, 7, 5, 4, 2, 0],
        'vadi': 2, 'samvadi': 7,
        'thaat': 'Khamaj',
        'mood': 'Romantic, Patriotic, Monsoon',
        'time': 'Late Night',
        'description': 'Popular raaga for romance and monsoon season.',
        'pakad': 'S R M P — n D P, M G R S'
    },
    'Bageshri': {
        'aroha': [0, 2, 3, 5, 7, 9, 10, 12],
        'avaroha': [12, 10, 9, 7, 5, 3, 2, 0],
        'vadi': 3, 'samvadi': 10,
        'thaat': 'Kafi',
        'mood': 'Romantic, Tender, Nighttime',
        'time': 'Night (2nd Prahar)',
        'description': 'Tender romantic raaga with komal Ga and Ni.',
        'pakad': 'S g M D n — D M g R S'
    },
    'Durga': {
        'aroha': [0, 2, 5, 7, 9, 12],
        'avaroha': [12, 9, 7, 5, 2, 0],
        'vadi': 2, 'samvadi': 7,
        'thaat': 'Bilawal',
        'mood': 'Valor, Strength, Devotional',
        'time': 'Night',
        'description': 'Pentatonic raaga of strength. No Ga, No Ni.',
        'pakad': 'S R M P — D P M R S'
    },
    'Hansadhwani': {
        'aroha': [0, 2, 4, 7, 11, 12],
        'avaroha': [12, 11, 7, 4, 2, 0],
        'vadi': 2, 'samvadi': 7,
        'thaat': 'Bilawal',
        'mood': 'Auspicious, Joyful, Bright',
        'time': 'First Prahar of Night',
        'description': 'Auspicious pentatonic raaga. No Ma, No Dha.',
        'pakad': 'S R G P N — G P R S'
    },
    'Kedar': {
        'aroha': [0, 5, 6, 7, 9, 11, 12],
        'avaroha': [12, 11, 9, 7, 5, 4, 2, 0],
        'vadi': 5, 'samvadi': 0,
        'thaat': 'Kalyan',
        'mood': 'Devotional, Peaceful, Meditative',
        'time': 'Night (1st Prahar)',
        'description': 'Devotional raaga of Lord Shiva.',
        'pakad': 'S M M# P — D M P, G M R S'
    },
    'Ahir Bhairav': {
        'aroha': [0, 1, 4, 5, 7, 9, 10, 12],
        'avaroha': [12, 10, 9, 7, 5, 4, 1, 0],
        'vadi': 4, 'samvadi': 7,
        'thaat': 'Bhairav',
        'mood': 'Devotional, Serene, Morning calm',
        'time': 'Morning',
        'description': 'Mix of Ahir and Bhairav. Komal Re with Shuddha Ga.',
        'pakad': 'S r G M P — D n P, M G r S'
    },
    'Jaunpuri': {
        'aroha': [0, 2, 3, 5, 7, 8, 10, 12],
        'avaroha': [12, 10, 8, 7, 5, 3, 2, 0],
        'vadi': 8, 'samvadi': 3,
        'thaat': 'Asavari',
        'mood': 'Gentle, Peaceful',
        'time': 'Late Morning',
        'description': 'Gentle late morning raaga.',
        'pakad': 'S R g M P — d M P, g M R S'
    },
    'Shankara': {
        'aroha': [0, 2, 4, 6, 7, 9, 12],
        'avaroha': [12, 9, 7, 6, 4, 2, 0],
        'vadi': 7, 'samvadi': 2,
        'thaat': 'Kalyan',
        'mood': 'Devotional, Majestic, Uplifting',
        'time': 'Night',
        'description': 'Raaga of Lord Shiva. Teevra Ma. No Ni.',
        'pakad': 'S R G — M# P D P, G M# G R S'
    },
    'Puriya Dhanashri': {
        'aroha': [0, 1, 4, 6, 7, 8, 11, 12],
        'avaroha': [12, 11, 8, 7, 6, 4, 1, 0],
        'vadi': 7, 'samvadi': 4,
        'thaat': 'Purvi',
        'mood': 'Contemplative, Devotional',
        'time': 'Evening',
        'description': 'Serious evening raaga with Teevra Ma.',
        'pakad': 'N r G — M# P, d N P d — M# G r S'
    },
    'Yaman Kalyan': {
        'aroha': [0, 2, 4, 6, 7, 9, 11, 12],
        'avaroha': [12, 11, 9, 7, 5, 4, 2, 0],
        'vadi': 4, 'samvadi': 9,
        'thaat': 'Kalyan',
        'mood': 'Romantic, Gentle, Contemplative',
        'time': 'Evening',
        'description': 'Uses both Shuddha and Teevra Ma.',
        'pakad': 'N R G R — G M# D N S\''
    },
}


# ============================================================
# PITCH DETECTION ENGINE
# ============================================================

class PitchDetector:
    """Robust pitch detection using YIN + Autocorrelation."""

    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        self.min_freq = 60.0
        self.max_freq = 1200.0
        self.history = []
        self.history_max = 20

    def detect_pitch_autocorrelation(self, audio_data):
        """Normalized autocorrelation pitch detection."""
        audio = audio_data.astype(np.float64)
        audio = audio - np.mean(audio)
        max_val = np.max(np.abs(audio))
        if max_val < 0.005:
            return 0.0
        audio = audio / max_val

        window = np.hanning(len(audio))
        audio = audio * window

        rms = np.sqrt(np.mean(audio ** 2))
        if rms < 0.015:
            return 0.0

        min_lag = int(self.sample_rate / self.max_freq)
        max_lag = min(int(self.sample_rate / self.min_freq), len(audio) - 1)
        if min_lag >= max_lag:
            return 0.0

        autocorr = np.correlate(audio, audio, mode='full')
        autocorr = autocorr[len(audio) - 1:]
        if autocorr[0] == 0:
            return 0.0
        autocorr = autocorr / autocorr[0]

        d = np.diff(autocorr[min_lag:max_lag])
        peaks = []
        for i in range(1, len(d)):
            if d[i - 1] > 0 and d[i] <= 0:
                peaks.append((i + min_lag, autocorr[i + min_lag]))

        if not peaks:
            return 0.0

        best_lag = max(peaks, key=lambda x: x[1])
        if best_lag[1] < 0.25:
            return 0.0

        lag = best_lag[0]
        if 0 < lag < len(autocorr) - 1:
            s0 = autocorr[lag - 1]
            s1 = autocorr[lag]
            s2 = autocorr[lag + 1]
            denom = s0 + s2 - 2 * s1
            if denom != 0:
                lag = lag + 0.5 * (s0 - s2) / denom

        freq = self.sample_rate / lag
        return freq if self.min_freq <= freq <= self.max_freq else 0.0

    def detect_pitch_yin(self, audio_data):
        """YIN algorithm for pitch detection."""
        audio = audio_data.astype(np.float64)
        audio = audio - np.mean(audio)
        max_val = np.max(np.abs(audio))
        if max_val < 0.005:
            return 0.0

        w = len(audio) // 2
        min_tau = int(self.sample_rate / self.max_freq)
        max_tau = min(int(self.sample_rate / self.min_freq), w)
        if min_tau >= max_tau:
            return 0.0

        diff = np.zeros(max_tau)
        for tau in range(min_tau, max_tau):
            diff[tau] = np.sum((audio[:w] - audio[tau:tau + w]) ** 2)

        cmndf = np.zeros(max_tau)
        cmndf[0] = 1.0
        running_sum = 0.0
        for tau in range(min_tau, max_tau):
            running_sum += diff[tau]
            cmndf[tau] = diff[tau] * tau / running_sum if running_sum > 0 else 1.0

        threshold = 0.15
        tau_best = -1
        for tau in range(min_tau, max_tau):
            if cmndf[tau] < threshold:
                while tau + 1 < max_tau and cmndf[tau + 1] < cmndf[tau]:
                    tau += 1
                tau_best = tau
                break

        if tau_best == -1:
            if min_tau < max_tau:
                tau_best = min_tau + np.argmin(cmndf[min_tau:max_tau])
                if cmndf[tau_best] > 0.4:
                    return 0.0
            else:
                return 0.0

        if 0 < tau_best < len(cmndf) - 1:
            s0 = cmndf[tau_best - 1]
            s1 = cmndf[tau_best]
            s2 = cmndf[tau_best + 1]
            denom = 2 * s1 - s2 - s0
            if denom != 0:
                tau_best = tau_best + 0.5 * (s0 - s2) / denom

        freq = self.sample_rate / tau_best
        return freq if self.min_freq <= freq <= self.max_freq else 0.0

    def detect(self, audio_data):
        """Combined detection with smoothing."""
        freq_yin = self.detect_pitch_yin(audio_data)
        freq_auto = self.detect_pitch_autocorrelation(audio_data)

        if freq_yin > 0 and freq_auto > 0:
            ratio = freq_yin / freq_auto
            if 0.9 < ratio < 1.1:
                freq = (freq_yin + freq_auto) / 2
            else:
                freq = freq_yin
        elif freq_yin > 0:
            freq = freq_yin
        elif freq_auto > 0:
            freq = freq_auto
        else:
            return 0.0

        if freq > 0:
            self.history.append(freq)
            if len(self.history) > self.history_max:
                self.history.pop(0)
            if len(self.history) >= 3:
                recent = sorted(self.history[-5:])
                freq = recent[len(recent) // 2]

        return freq


# ============================================================
# RAAGA ANALYZER
# ============================================================

class RaagaAnalyzer:
    """Analyzes detected notes to identify the Raaga."""

    def __init__(self):
        self.reference_freq = 261.63
        self.note_histogram = [0] * 12
        self.note_durations = [0.0] * 12
        self.note_transitions = [[0] * 12 for _ in range(12)]
        self.last_note = -1
        self.total_duration = 0.0
        self.recent_notes = []

    def set_reference(self, freq):
        self.reference_freq = freq

    def reset(self):
        self.note_histogram = [0] * 12
        self.note_durations = [0.0] * 12
        self.note_transitions = [[0] * 12 for _ in range(12)]
        self.last_note = -1
        self.total_duration = 0.0
        self.recent_notes = []

    def freq_to_swara(self, freq):
        if freq <= 0 or self.reference_freq <= 0:
            return -1, 0
        ratio = freq / self.reference_freq
        semitones = 12 * math.log2(ratio)
        swara_index = round(semitones) % 12
        cents = (semitones - round(semitones)) * 100
        return swara_index, cents

    def add_note(self, freq, duration=0.05):
        if freq <= 0:
            return None
        swara_index, cents = self.freq_to_swara(freq)
        if swara_index < 0:
            return None

        self.note_histogram[swara_index] += 1
        self.note_durations[swara_index] += duration
        self.total_duration += duration
        self.recent_notes.append((swara_index, time.time()))
        if len(self.recent_notes) > 500:
            self.recent_notes.pop(0)

        if self.last_note >= 0 and self.last_note != swara_index:
            self.note_transitions[self.last_note][swara_index] += 1
        self.last_note = swara_index
        return swara_index, cents

    def get_active_swaras(self, threshold=0.025):
        if self.total_duration == 0:
            return set()
        return {i for i in range(12)
                if self.note_durations[i] / self.total_duration > threshold}

    def analyze_raaga(self):
        active = self.get_active_swaras()
        if len(active) < 3:
            return []

        results = []
        for name, data in RAAGA_DATABASE.items():
            score = self._score(data, active)
            if score > 0:
                results.append((name, score, data))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:5]

    def _score(self, raaga, active):
        aroha_set = set(s % 12 for s in raaga['aroha'])
        avaroha_set = set(s % 12 for s in raaga['avaroha'])
        raaga_swaras = aroha_set | avaroha_set

        score = 0.0

        # Swara match (40)
        inter = active & raaga_swaras
        union = active | raaga_swaras
        score += (len(inter) / len(union)) * 40 if union else 0

        # Foreign penalty (20)
        foreign = active - raaga_swaras
        score -= (len(foreign) / len(active)) * 20 if active else 0

        # Vadi/Samvadi (20)
        if self.total_duration > 0:
            v = raaga.get('vadi', -1)
            sv = raaga.get('samvadi', -1)
            if v >= 0 and v in active:
                score += min(self.note_durations[v] / self.total_duration * 100, 10)
            if sv >= 0 and sv in active:
                score += min(self.note_durations[sv] / self.total_duration * 80, 10)

        # Transitions (20)
        total_trans = sum(sum(row) for row in self.note_transitions)
        if total_trans > 0:
            matches = 0
            checks = 0
            for seq in [raaga['aroha'], raaga['avaroha']]:
                mods = [s % 12 for s in seq]
                for i in range(len(mods) - 1):
                    if self.note_transitions[mods[i]][mods[i + 1]] > 0:
                        matches += 1
                    checks += 1
            if checks > 0:
                score += (matches / checks) * 20

        return max(score, 0)

    def get_note_distribution(self):
        total = sum(self.note_histogram)
        if total == 0:
            return [0.0] * 12
        return [c / total for c in self.note_histogram]


# ============================================================
# COLOR THEME
# ============================================================

class Colors:
    BG_DARK = '#0a0a1a'
    BG_MED = '#141428'
    BG_CARD = '#1a1a3e'
    BG_HOVER = '#222255'
    ACCENT = '#6c5ce7'
    ACCENT2 = '#a29bfe'
    ACCENT3 = '#fd79a8'
    TEXT = '#ffffff'
    TEXT2 = '#b2b2d8'
    TEXT_M = '#6c6c8a'
    OK = '#00b894'
    WARN = '#fdcb6e'
    ERR = '#e17055'
    SWARA = ['#ff6b6b', '#ffa502', '#ff8c00', '#ffd43b', '#ffe066',
             '#51cf66', '#20c997', '#339af0', '#845ef7', '#9775fa',
             '#f06595', '#e64980']


# ============================================================
# MAIN APPLICATION
# ============================================================

class RaagaDetectorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎵 Raaga Detector — Made with ❤️ by Namith")
        self.root.geometry("1200x820")
        self.root.minsize(1000, 700)
        self.root.configure(bg=Colors.BG_DARK)

        # Audio
        self.device_mgr = AudioDeviceManager()
        self.sample_rate = 44100
        self.buffer_size = 4096
        self.pitch_detector = PitchDetector(self.sample_rate)
        self.raaga_analyzer = RaagaAnalyzer()

        # State
        self.is_recording = False
        self.is_calibrating = False
        self.stream = None
        self.current_freq = 0.0
        self.current_swara = ""
        self.current_cents = 0.0
        self.audio_level = 0.0
        self.sa_freq = 261.63
        self.calibration_freqs = []
        self.animation_angle = 0
        self.pulse_size = 0
        self.update_counter = 0
        self.audio_ready = False
        self.setup_error = ""

        # Threading lock
        self.lock = threading.Lock()

        self._build_ui()
        self._start_animation()

        # Auto-detect audio device in background
        self.root.after(500, self._auto_detect_audio)

    # --------------------------------------------------------
    # AUDIO DEVICE DETECTION
    # --------------------------------------------------------

    def _auto_detect_audio(self):
        """Auto-detect working audio device in background thread."""
        self.status_label.configure(text="  🔍 Detecting audio devices...",
                                     fg=Colors.WARN)
        thread = threading.Thread(target=self._detect_audio_thread, daemon=True)
        thread.start()

    def _detect_audio_thread(self):
        """Background thread for audio device detection."""
        def update_status(msg):
            try:
                self.root.after(0, lambda: self.status_label.configure(
                    text=f"  🔍 {msg}", fg=Colors.WARN))
            except:
                pass

        found = self.device_mgr.find_working_device(callback=update_status)

        if found:
            self.sample_rate = self.device_mgr.working_samplerate
            self.pitch_detector = PitchDetector(self.sample_rate)
            self.audio_ready = True
            dev_name = self.device_mgr.device_name
            sr = self.device_mgr.working_samplerate

            self.root.after(0, lambda: self._on_audio_ready(dev_name, sr))
        else:
            self.setup_error = self.device_mgr.get_error_report()
            self.root.after(0, self._on_audio_failed)

    def _on_audio_ready(self, dev_name, sr):
        """Called when audio device is successfully detected."""
        short_name = dev_name[:35] + "..." if len(dev_name) > 35 else dev_name
        self.status_label.configure(
            text=f"  ✅ Ready: {short_name} @ {sr}Hz",
            fg=Colors.OK
        )
        self.record_btn.configure(state='normal')
        self.device_info_label.configure(
            text=f"🎧 {short_name} | {sr}Hz",
            fg=Colors.TEXT2
        )

    def _on_audio_failed(self):
        """Called when no audio device could be found."""
        self.status_label.configure(
            text="  ❌ No working microphone found!",
            fg=Colors.ERR
        )
        self.record_btn.configure(state='normal')  # Still allow retry

    # --------------------------------------------------------
    # BUILD UI
    # --------------------------------------------------------

    def _build_ui(self):
        main = tk.Frame(self.root, bg=Colors.BG_DARK)
        main.pack(fill='both', expand=True)

        self._build_header(main)

        content = tk.Frame(main, bg=Colors.BG_DARK)
        content.pack(fill='both', expand=True, padx=20, pady=(0, 15))

        left = tk.Frame(content, bg=Colors.BG_DARK)
        left.pack(side='left', fill='both', expand=True, padx=(0, 10))

        right = tk.Frame(content, bg=Colors.BG_DARK, width=390)
        right.pack(side='right', fill='both', padx=(10, 0))
        right.pack_propagate(False)

        self._build_pitch_display(left)
        self._build_controls(left)
        self._build_swara_bars(left)
        self._build_raaga_panel(right)

    def _build_header(self, parent):
        header = tk.Frame(parent, bg=Colors.BG_MED, height=70)
        header.pack(fill='x')
        header.pack_propagate(False)

        left = tk.Frame(header, bg=Colors.BG_MED)
        left.pack(side='left', padx=25, pady=10)

        tk.Label(left, text="🎵", font=("Segoe UI Emoji", 24),
                 bg=Colors.BG_MED, fg=Colors.ACCENT).pack(side='left')
        tk.Label(left, text=" Raaga Detector", font=("Segoe UI", 22, "bold"),
                 bg=Colors.BG_MED, fg=Colors.TEXT).pack(side='left')
        tk.Label(left, text="  Voice-based Indian Classical Music Analysis",
                 font=("Segoe UI", 9), bg=Colors.BG_MED,
                 fg=Colors.TEXT_M).pack(side='left', padx=(10, 0))

        right = tk.Frame(header, bg=Colors.BG_MED)
        right.pack(side='right', padx=25, pady=10)
        tk.Label(right, text="Made with ❤️ by Namith",
                 font=("Segoe UI", 12, "italic"),
                 bg=Colors.BG_MED, fg=Colors.ACCENT3).pack()
        self.device_info_label = tk.Label(right, text="🎧 Detecting...",
                                           font=("Segoe UI", 8),
                                           bg=Colors.BG_MED, fg=Colors.TEXT_M)
        self.device_info_label.pack()

    def _build_pitch_display(self, parent):
        frame = tk.Frame(parent, bg=Colors.BG_CARD,
                         highlightbackground=Colors.ACCENT, highlightthickness=1)
        frame.pack(fill='x', pady=(0, 10))

        self.viz_canvas = tk.Canvas(frame, height=200, bg=Colors.BG_CARD,
                                    highlightthickness=0)
        self.viz_canvas.pack(fill='x', padx=2, pady=2)

        info = tk.Frame(frame, bg=Colors.BG_CARD)
        info.pack(fill='x', padx=20, pady=(0, 15))

        # Frequency
        f1 = tk.Frame(info, bg=Colors.BG_CARD)
        f1.pack(side='left', expand=True)
        tk.Label(f1, text="FREQUENCY", font=("Segoe UI", 8, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.TEXT_M).pack()
        self.freq_label = tk.Label(f1, text="— Hz", font=("Segoe UI", 14, "bold"),
                                    bg=Colors.BG_CARD, fg=Colors.ACCENT2)
        self.freq_label.pack()

        # Swara
        f2 = tk.Frame(info, bg=Colors.BG_CARD)
        f2.pack(side='left', expand=True)
        tk.Label(f2, text="CURRENT SWARA", font=("Segoe UI", 8, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.TEXT_M).pack()
        self.swara_label = tk.Label(f2, text="—", font=("Segoe UI", 28, "bold"),
                                     bg=Colors.BG_CARD, fg=Colors.ACCENT)
        self.swara_label.pack()

        # Cents
        f3 = tk.Frame(info, bg=Colors.BG_CARD)
        f3.pack(side='left', expand=True)
        tk.Label(f3, text="CENTS", font=("Segoe UI", 8, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.TEXT_M).pack()
        self.cents_label = tk.Label(f3, text="0¢", font=("Segoe UI", 14, "bold"),
                                     bg=Colors.BG_CARD, fg=Colors.OK)
        self.cents_label.pack()

        # Level
        f4 = tk.Frame(info, bg=Colors.BG_CARD)
        f4.pack(side='left', expand=True)
        tk.Label(f4, text="LEVEL", font=("Segoe UI", 8, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.TEXT_M).pack()
        self.level_label = tk.Label(f4, text="░" * 10, font=("Consolas", 12, "bold"),
                                     bg=Colors.BG_CARD, fg=Colors.WARN)
        self.level_label.pack()

    def _build_controls(self, parent):
        ctrl = tk.Frame(parent, bg=Colors.BG_DARK)
        ctrl.pack(fill='x', pady=(0, 10))

        self.record_btn = tk.Button(
            ctrl, text="🎤  Start Listening", font=("Segoe UI", 12, "bold"),
            bg=Colors.ACCENT, fg='white', activebackground=Colors.ACCENT2,
            activeforeground='white', relief='flat', padx=20, pady=10,
            cursor='hand2', command=self.toggle_recording, state='disabled'
        )
        self.record_btn.pack(side='left', padx=(0, 8))

        self.calibrate_btn = tk.Button(
            ctrl, text="🎯  Calibrate Sa", font=("Segoe UI", 11, "bold"),
            bg=Colors.BG_CARD, fg=Colors.TEXT2, activebackground=Colors.BG_HOVER,
            relief='flat', padx=15, pady=10, cursor='hand2',
            command=self.start_calibration
        )
        self.calibrate_btn.pack(side='left', padx=(0, 8))

        tk.Button(
            ctrl, text="🔄  Reset", font=("Segoe UI", 11, "bold"),
            bg=Colors.BG_CARD, fg=Colors.TEXT2, activebackground=Colors.BG_HOVER,
            relief='flat', padx=15, pady=10, cursor='hand2',
            command=self.reset_analysis
        ).pack(side='left', padx=(0, 8))

        tk.Button(
            ctrl, text="🔧  Audio Fix", font=("Segoe UI", 10, "bold"),
            bg=Colors.BG_CARD, fg=Colors.TEXT_M, activebackground=Colors.BG_HOVER,
            relief='flat', padx=12, pady=10, cursor='hand2',
            command=self.show_audio_settings
        ).pack(side='left', padx=(0, 8))

        # Sa display
        sa_f = tk.Frame(ctrl, bg=Colors.BG_CARD, padx=12, pady=5)
        sa_f.pack(side='right')
        tk.Label(sa_f, text="Sa:", font=("Segoe UI", 10),
                 bg=Colors.BG_CARD, fg=Colors.TEXT_M).pack(side='left')
        self.sa_label = tk.Label(sa_f, text=f" {self.sa_freq:.1f} Hz",
                                  font=("Segoe UI", 10, "bold"),
                                  bg=Colors.BG_CARD, fg='#ff6b6b')
        self.sa_label.pack(side='left')

        self.status_label = tk.Label(ctrl, text="  Initializing...",
                                      font=("Segoe UI", 10),
                                      bg=Colors.BG_DARK, fg=Colors.TEXT_M)
        self.status_label.pack(side='right', padx=10)

    def _build_swara_bars(self, parent):
        frame = tk.Frame(parent, bg=Colors.BG_CARD,
                         highlightbackground='#2a2a5e', highlightthickness=1)
        frame.pack(fill='both', expand=True)

        tk.Label(frame, text="SWARA DISTRIBUTION", font=("Segoe UI", 9, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.TEXT_M).pack(pady=(10, 5))

        self.bars_canvas = tk.Canvas(frame, height=150, bg=Colors.BG_CARD,
                                      highlightthickness=0)
        self.bars_canvas.pack(fill='x', padx=15, pady=(0, 10))
        self._draw_swara_bars([0.0] * 12)

    def _build_raaga_panel(self, parent):
        title = tk.Frame(parent, bg=Colors.BG_MED)
        title.pack(fill='x')
        tk.Label(title, text="🎼  DETECTED RAAGA", font=("Segoe UI", 12, "bold"),
                 bg=Colors.BG_MED, fg=Colors.TEXT, pady=12, padx=15).pack(fill='x')

        main_f = tk.Frame(parent, bg=Colors.BG_CARD)
        main_f.pack(fill='x', pady=(2, 0))

        self.raaga_name_label = tk.Label(
            main_f, text="🎵 Sing to detect...",
            font=("Segoe UI", 20, "bold"),
            bg=Colors.BG_CARD, fg=Colors.ACCENT2,
            pady=15, padx=15, wraplength=350
        )
        self.raaga_name_label.pack(fill='x')

        self.raaga_conf_label = tk.Label(
            main_f, text="", font=("Segoe UI", 11),
            bg=Colors.BG_CARD, fg=Colors.TEXT_M, padx=15
        )
        self.raaga_conf_label.pack(fill='x')

        self.conf_canvas = tk.Canvas(main_f, height=8, bg=Colors.BG_DARK,
                                      highlightthickness=0)
        self.conf_canvas.pack(fill='x', padx=15, pady=(5, 15))

        info_f = tk.Frame(parent, bg=Colors.BG_CARD)
        info_f.pack(fill='x', pady=(2, 0))

        self.info_labels = {}
        for key, title_text in [('thaat', 'Thaat'), ('mood', 'Mood'),
                                 ('time', 'Time'), ('pakad', 'Pakad'),
                                 ('description', 'About')]:
            row = tk.Frame(info_f, bg=Colors.BG_CARD)
            row.pack(fill='x', padx=15, pady=3)
            tk.Label(row, text=f"{title_text}:", font=("Segoe UI", 9, "bold"),
                     bg=Colors.BG_CARD, fg=Colors.TEXT_M,
                     width=10, anchor='w').pack(side='left')
            lbl = tk.Label(row, text="—", font=("Segoe UI", 9),
                           bg=Colors.BG_CARD, fg=Colors.TEXT2,
                           wraplength=250, anchor='w', justify='left')
            lbl.pack(side='left', fill='x', expand=True)
            self.info_labels[key] = lbl

        tk.Frame(info_f, bg='#2a2a5e', height=1).pack(fill='x', padx=15, pady=10)
        tk.Label(info_f, text="OTHER MATCHES", font=("Segoe UI", 9, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.TEXT_M, padx=15).pack(fill='x')

        matches = tk.Frame(info_f, bg=Colors.BG_CARD)
        matches.pack(fill='both', expand=True, padx=15, pady=(5, 15))

        self.match_labels = []
        for _ in range(4):
            row = tk.Frame(matches, bg=Colors.BG_CARD)
            row.pack(fill='x', pady=2)
            n = tk.Label(row, text="—", font=("Segoe UI", 10),
                         bg=Colors.BG_CARD, fg=Colors.TEXT_M, anchor='w')
            n.pack(side='left')
            s = tk.Label(row, text="", font=("Segoe UI", 9),
                         bg=Colors.BG_CARD, fg=Colors.TEXT_M, anchor='e')
            s.pack(side='right')
            self.match_labels.append((n, s))

        self.notes_label = tk.Label(parent, text="Notes: 0",
                                     font=("Segoe UI", 9),
                                     bg=Colors.BG_DARK, fg=Colors.TEXT_M, pady=5)
        self.notes_label.pack(fill='x')

    # --------------------------------------------------------
    # AUDIO SETTINGS / TROUBLESHOOT
    # --------------------------------------------------------

    def show_audio_settings(self):
        """Show audio settings and troubleshooting window."""
        win = tk.Toplevel(self.root)
        win.title("🔧 Audio Settings & Troubleshoot")
        win.geometry("650x550")
        win.configure(bg=Colors.BG_DARK)
        win.transient(self.root)

        tk.Label(win, text="🔧 Audio Device Settings",
                 font=("Segoe UI", 16, "bold"),
                 bg=Colors.BG_DARK, fg=Colors.TEXT, pady=15).pack()

        # Device list
        dev_frame = tk.Frame(win, bg=Colors.BG_CARD, padx=15, pady=10)
        dev_frame.pack(fill='x', padx=20, pady=5)

        tk.Label(dev_frame, text="Available Input Devices:",
                 font=("Segoe UI", 10, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.TEXT).pack(anchor='w')

        devices = self.device_mgr.get_all_input_devices()

        self.device_var = tk.StringVar()
        device_options = []

        if devices:
            for dev in devices:
                marker = " ⭐ DEFAULT" if dev['is_default'] else ""
                option = f"[{dev['index']}] {dev['name']}{marker} ({int(dev['default_sr'])}Hz)"
                device_options.append(option)

            self.device_listbox = tk.Listbox(
                dev_frame, font=("Consolas", 9), height=6,
                bg=Colors.BG_DARK, fg=Colors.TEXT2,
                selectbackground=Colors.ACCENT,
                selectforeground='white', relief='flat'
            )
            for opt in device_options:
                self.device_listbox.insert(tk.END, opt)
            self.device_listbox.pack(fill='x', pady=5)

            # Current working device
            if self.device_mgr.working_device is not None:
                tk.Label(dev_frame,
                         text=f"✅ Currently using: {self.device_mgr.device_name} "
                              f"@ {self.device_mgr.working_samplerate}Hz",
                         font=("Segoe UI", 9), bg=Colors.BG_CARD,
                         fg=Colors.OK).pack(anchor='w')
        else:
            tk.Label(dev_frame, text="❌ No input devices found!",
                     font=("Segoe UI", 10, "bold"),
                     bg=Colors.BG_CARD, fg=Colors.ERR).pack()

        # Buttons
        btn_frame = tk.Frame(win, bg=Colors.BG_DARK)
        btn_frame.pack(fill='x', padx=20, pady=10)

        tk.Button(btn_frame, text="🔄 Re-detect Devices",
                  font=("Segoe UI", 10, "bold"),
                  bg=Colors.ACCENT, fg='white', relief='flat',
                  padx=15, pady=8, cursor='hand2',
                  command=lambda: self._redetect_audio(win)).pack(side='left', padx=5)

        tk.Button(btn_frame, text="🧪 Test Selected Device",
                  font=("Segoe UI", 10, "bold"),
                  bg=Colors.BG_CARD, fg=Colors.TEXT2, relief='flat',
                  padx=15, pady=8, cursor='hand2',
                  command=lambda: self._test_selected(win)).pack(side='left', padx=5)

        tk.Button(btn_frame, text="📋 Copy Error Report",
                  font=("Segoe UI", 10, "bold"),
                  bg=Colors.BG_CARD, fg=Colors.TEXT2, relief='flat',
                  padx=15, pady=8, cursor='hand2',
                  command=self._copy_error_report).pack(side='left', padx=5)

        # Troubleshooting tips
        tips_frame = tk.Frame(win, bg=Colors.BG_CARD, padx=15, pady=10)
        tips_frame.pack(fill='both', expand=True, padx=20, pady=5)

        tk.Label(tips_frame, text="💡 Troubleshooting Tips:",
                 font=("Segoe UI", 10, "bold"),
                 bg=Colors.BG_CARD, fg=Colors.WARN).pack(anchor='w')

        tips = [
            "1. Make sure a microphone is physically connected",
            "2. Check OS audio permissions for this app",
            "3. Windows: Settings → Privacy → Microphone → Allow",
            "4. macOS: System Preferences → Security → Microphone",
            "5. Linux: Check PulseAudio (pavucontrol) settings",
            "6. Close other apps that might be using the mic",
            "7. Try: pip install sounddevice --upgrade",
            "8. Try a different USB port for external mic",
            "9. Restart the application after connecting mic",
        ]
        for tip in tips:
            tk.Label(tips_frame, text=tip, font=("Segoe UI", 9),
                     bg=Colors.BG_CARD, fg=Colors.TEXT2,
                     anchor='w').pack(fill='x', pady=1)

    def _redetect_audio(self, win):
        """Re-detect audio devices."""
        win.destroy()
        self.audio_ready = False
        self.record_btn.configure(state='disabled')
        self._auto_detect_audio()

    def _test_selected(self, win):
        """Test the selected device from the list."""
        try:
            sel = self.device_listbox.curselection()
            if not sel:
                messagebox.showinfo("Select Device",
                                    "Please select a device from the list first.")
                return

            devices = self.device_mgr.get_all_input_devices()
            dev = devices[sel[0]]

            # Test it
            success, level = self.device_mgr.test_device(
                dev['index'], int(dev['default_sr']), 1
            )

            if success:
                self.device_mgr.working_device = dev['index']
                self.device_mgr.working_samplerate = int(dev['default_sr'])
                self.device_mgr.working_channels = 1
                self.device_mgr.device_name = dev['name']
                self.sample_rate = int(dev['default_sr'])
                self.pitch_detector = PitchDetector(self.sample_rate)
                self.audio_ready = True

                messagebox.showinfo("Success! ✅",
                                    f"Device works!\n\n"
                                    f"Device: {dev['name']}\n"
                                    f"Sample Rate: {int(dev['default_sr'])}Hz\n"
                                    f"Audio Level: {level:.4f}")
                win.destroy()
                self._on_audio_ready(dev['name'], int(dev['default_sr']))
            else:
                messagebox.showwarning("Failed ❌",
                                       f"Could not record from:\n{dev['name']}\n\n"
                                       f"Try another device.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _copy_error_report(self):
        """Copy error report to clipboard."""
        report = self.device_mgr.get_error_report()
        self.root.clipboard_clear()
        self.root.clipboard_append(report)
        messagebox.showinfo("Copied", "Error report copied to clipboard!")

    # --------------------------------------------------------
    # RECORDING
    # --------------------------------------------------------

    def toggle_recording(self):
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        """Start recording with robust error handling."""
        if not self.audio_ready:
            # Try one more time to find a device
            self.status_label.configure(text="  🔍 Searching for mic...",
                                         fg=Colors.WARN)
            self.root.update()

            found = self.device_mgr.find_working_device()
            if found:
                self.sample_rate = self.device_mgr.working_samplerate
                self.pitch_detector = PitchDetector(self.sample_rate)
                self.audio_ready = True
                self._on_audio_ready(self.device_mgr.device_name,
                                     self.device_mgr.working_samplerate)
            else:
                self.status_label.configure(text="  ❌ No mic found!",
                                             fg=Colors.ERR)
                self.show_audio_settings()
                return

        # Calculate buffer size based on sample rate
        self.buffer_size = max(2048, int(self.sample_rate * 0.1))

        try:
            stream_kwargs = {
                'samplerate': self.sample_rate,
                'blocksize': self.buffer_size,
                'channels': self.device_mgr.working_channels or 1,
                'dtype': 'float32',
                'callback': self._audio_callback_safe,
            }

            if self.device_mgr.working_device is not None:
                stream_kwargs['device'] = self.device_mgr.working_device

            self.stream = sd.InputStream(**stream_kwargs)
            self.stream.start()
            self.is_recording = True

            self.record_btn.configure(text="⏹  Stop Listening", bg=Colors.ERR)
            self.status_label.configure(text="  🔴 Recording...", fg=Colors.ERR)

        except sd.PortAudioError as e:
            error_msg = str(e)
            self.status_label.configure(text=f"  ❌ Audio Error", fg=Colors.ERR)

            # Try fallback
            if self._try_fallback_recording():
                return

            messagebox.showerror(
                "Audio Error",
                f"Could not start recording:\n\n{error_msg}\n\n"
                f"Click '🔧 Audio Fix' to troubleshoot."
            )

        except Exception as e:
            self.status_label.configure(text=f"  ❌ Error", fg=Colors.ERR)

            if self._try_fallback_recording():
                return

            messagebox.showerror(
                "Error",
                f"Unexpected error:\n\n{str(e)}\n\n"
                f"Click '🔧 Audio Fix' to troubleshoot."
            )

    def _try_fallback_recording(self):
        """Try fallback recording configurations."""
        fallback_configs = [
            {'samplerate': 44100, 'channels': 1, 'device': None},
            {'samplerate': 48000, 'channels': 1, 'device': None},
            {'samplerate': 22050, 'channels': 1, 'device': None},
            {'samplerate': 16000, 'channels': 1, 'device': None},
            {'samplerate': 8000, 'channels': 1, 'device': None},
        ]

        for config in fallback_configs:
            try:
                buf = max(2048, int(config['samplerate'] * 0.1))
                kwargs = {
                    'samplerate': config['samplerate'],
                    'blocksize': buf,
                    'channels': config['channels'],
                    'dtype': 'float32',
                    'callback': self._audio_callback_safe,
                }
                if config['device'] is not None:
                    kwargs['device'] = config['device']

                self.stream = sd.InputStream(**kwargs)
                self.stream.start()
                self.is_recording = True
                self.sample_rate = config['samplerate']
                self.pitch_detector = PitchDetector(self.sample_rate)

                self.record_btn.configure(text="⏹  Stop Listening", bg=Colors.ERR)
                self.status_label.configure(
                    text=f"  🔴 Recording (fallback {config['samplerate']}Hz)",
                    fg=Colors.WARN
                )
                return True
            except:
                continue

        return False

    def _audio_callback_safe(self, indata, frames, time_info, status):
        """Thread-safe audio callback with error handling."""
        try:
            if indata is None or len(indata) == 0:
                return

            audio = indata[:, 0].copy() if indata.ndim > 1 else indata.copy().flatten()

            rms = np.sqrt(np.mean(audio ** 2))

            with self.lock:
                self.audio_level = min(rms * 10, 1.0)

            freq = self.pitch_detector.detect(audio)

            with self.lock:
                if self.is_calibrating:
                    if freq > 0:
                        self.calibration_freqs.append(freq)
                    return

                self.current_freq = freq
                if freq > 0:
                    result = self.raaga_analyzer.add_note(freq)
                    if result:
                        idx, cents = result
                        self.current_swara = SWARA_NAMES[idx]
                        self.current_cents = cents
                else:
                    self.current_swara = ""
                    self.current_cents = 0.0

        except Exception:
            pass  # Never crash the audio thread

    def stop_recording(self):
        self.is_recording = False
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except:
                pass
            self.stream = None

        self.record_btn.configure(text="🎤  Start Listening", bg=Colors.ACCENT)
        self.status_label.configure(text="  ⏸ Stopped", fg=Colors.TEXT_M)
        self.audio_level = 0

    def start_calibration(self):
        if not self.is_recording:
            messagebox.showinfo(
                "Calibrate Sa",
                "Steps to calibrate:\n\n"
                "1. Click 'Start Listening' first\n"
                "2. Then click 'Calibrate Sa'\n"
                "3. Sing your Sa (tonic) steadily for 3 seconds\n\n"
                "This sets the reference pitch for accurate detection."
            )
            return

        self.is_calibrating = True
        self.calibration_freqs = []
        self.status_label.configure(text="  🎯 Sing Sa now! (3 seconds...)",
                                     fg=Colors.WARN)
        self.calibrate_btn.configure(text="🎯 Listening...", state='disabled')
        self.root.after(3000, self._finish_calibration)

    def _finish_calibration(self):
        self.is_calibrating = False
        self.calibrate_btn.configure(text="🎯  Calibrate Sa", state='normal')

        if len(self.calibration_freqs) > 5:
            sorted_f = sorted(self.calibration_freqs)
            # Remove outliers
            trim = max(1, len(sorted_f) // 5)
            trimmed = sorted_f[trim:-trim] if trim < len(sorted_f) // 2 else sorted_f
            self.sa_freq = trimmed[len(trimmed) // 2]
            self.raaga_analyzer.set_reference(self.sa_freq)
            self.sa_label.configure(text=f" {self.sa_freq:.1f} Hz")
            self.status_label.configure(
                text=f"  ✅ Sa = {self.sa_freq:.1f} Hz ({len(self.calibration_freqs)} samples)",
                fg=Colors.OK
            )
            self.reset_analysis()
        else:
            self.status_label.configure(
                text="  ❌ Calibration failed — sing louder/closer!",
                fg=Colors.ERR
            )

    def reset_analysis(self):
        with self.lock:
            self.raaga_analyzer.reset()
            self.pitch_detector.history = []

        self.raaga_name_label.configure(text="🎵 Sing to detect...",
                                         fg=Colors.ACCENT2)
        self.raaga_conf_label.configure(text="")
        for k in self.info_labels:
            self.info_labels[k].configure(text="—")
        for n, s in self.match_labels:
            n.configure(text="—", fg=Colors.TEXT_M)
            s.configure(text="")
        self.notes_label.configure(text="Notes: 0")
        self._draw_swara_bars([0.0] * 12)
        self._update_conf_bar(0)

    # --------------------------------------------------------
    # DRAWING
    # --------------------------------------------------------

    def _draw_swara_bars(self, dist):
        c = self.bars_canvas
        c.delete('all')
        w = c.winfo_width() or 700
        h = c.winfo_height() or 150
        if w < 50:
            return

        bw = (w - 40) / 12
        mx = max(dist) if max(dist) > 0 else 1
        pad = 20

        for i in range(12):
            x = pad + i * bw
            bh = (dist[i] / mx) * (h - 50) if mx > 0 else 0
            col = Colors.SWARA[i]

            c.create_rectangle(x + 3, 10, x + bw - 3, h - 25,
                               fill='#1a1a2e', outline='')
            if bh > 1:
                # Gradient effect with two overlapping bars
                c.create_rectangle(x + 3, h - 25 - bh, x + bw - 3, h - 25,
                                   fill=col, outline='')
                # Highlight top
                c.create_rectangle(x + 3, h - 25 - bh, x + bw - 3, h - 23 - bh,
                                   fill='white', outline='')

            c.create_text(x + bw / 2, h - 12, text=SWARA_SHORT[i],
                          font=("Segoe UI", 8, "bold"),
                          fill=col if dist[i] > 0 else Colors.TEXT_M)
            if dist[i] > 0.01:
                c.create_text(x + bw / 2, h - 32 - bh,
                              text=f"{dist[i] * 100:.0f}%",
                              font=("Segoe UI", 7), fill=Colors.TEXT2)

    def _draw_viz(self):
        c = self.viz_canvas
        c.delete('all')
        w = c.winfo_width() or 700
        h = c.winfo_height() or 200
        cx, cy = w // 2, h // 2

        if self.is_recording:
            self.animation_angle = (self.animation_angle + 2) % 360

            # Background rings
            for r in range(3):
                rad = 50 + r * 25
                c.create_oval(cx - rad, cy - rad, cx + rad, cy + rad,
                              outline='#1a1a3e', width=1)

            # Audio level pulse
            with self.lock:
                level = self.audio_level
                swara = self.current_swara

            if level > 0:
                lr = 40 + level * 80
                self.pulse_size = self.pulse_size * 0.8 + lr * 0.2
                for i, col in enumerate([Colors.ACCENT, '#4a3ed0', '#3a2eb0']):
                    r = self.pulse_size + i * 3
                    c.create_oval(cx - r, cy - r, cx + r, cy + r,
                                  outline=col, width=2)

            # Center swara
            if swara:
                idx = SWARA_NAMES.index(swara) if swara in SWARA_NAMES else 0
                c.create_text(cx, cy, text=swara,
                              font=("Segoe UI", 32, "bold"),
                              fill=Colors.SWARA[idx])
            else:
                c.create_text(cx, cy, text="♪",
                              font=("Segoe UI", 36), fill=Colors.ACCENT)
                c.create_text(cx, cy + 40, text="Listening...",
                              font=("Segoe UI", 10), fill=Colors.TEXT_M)

            # Swara ring
            dist = self.raaga_analyzer.get_note_distribution()
            for i in range(12):
                angle = i * 30 + self.animation_angle
                rad_a = math.radians(angle)
                d = 85
                x = cx + d * math.cos(rad_a)
                y = cy + d * math.sin(rad_a)

                if dist[i] > 0.01:
                    sz = 5 + dist[i] * 20
                    c.create_oval(x - sz, y - sz, x + sz, y + sz,
                                  fill=Colors.SWARA[i], outline='')
                else:
                    c.create_oval(x - 3, y - 3, x + 3, y + 3,
                                  fill='#2a2a4e', outline='')

                ld = 110
                lx = cx + ld * math.cos(rad_a)
                ly = cy + ld * math.sin(rad_a)
                c.create_text(lx, ly, text=SWARA_SHORT[i],
                              font=("Segoe UI", 7),
                              fill=Colors.SWARA[i] if dist[i] > 0.01 else '#3a3a5e')
        else:
            c.create_text(cx, cy - 15, text="🎵",
                          font=("Segoe UI Emoji", 40), fill=Colors.ACCENT)
            c.create_text(cx, cy + 40,
                          text="Press 'Start Listening' to begin",
                          font=("Segoe UI", 11), fill=Colors.TEXT_M)
            c.create_text(cx, cy + 62,
                          text="Sing a Raaga and watch the magic! ✨",
                          font=("Segoe UI", 9, "italic"), fill=Colors.TEXT_M)

    def _update_conf_bar(self, conf):
        c = self.conf_canvas
        c.delete('all')
        w = c.winfo_width() or 340
        c.create_rectangle(0, 0, w, 8, fill=Colors.BG_DARK, outline='')
        fw = w * conf / 100
        col = Colors.OK if conf > 60 else (Colors.WARN if conf > 30 else Colors.ERR)
        if fw > 0:
            c.create_rectangle(0, 0, fw, 8, fill=col, outline='')

    # --------------------------------------------------------
    # UPDATE LOOP
    # --------------------------------------------------------

    def _start_animation(self):
        self._update_ui()

    def _update_ui(self):
        self.update_counter += 1
        self._draw_viz()

        with self.lock:
            freq = self.current_freq
            swara = self.current_swara
            cents = self.current_cents
            level = self.audio_level

        if freq > 0 and self.is_recording:
            self.freq_label.configure(text=f"{freq:.1f} Hz")
        elif not self.is_recording:
            self.freq_label.configure(text="— Hz")

        if swara and self.is_recording:
            idx = SWARA_NAMES.index(swara) if swara in SWARA_NAMES else 0
            self.swara_label.configure(text=swara, fg=Colors.SWARA[idx])
            ct = f"{cents:+.0f}¢"
            cc = Colors.OK if abs(cents) < 10 else (Colors.WARN if abs(cents) < 25 else Colors.ERR)
            self.cents_label.configure(text=ct, fg=cc)
        elif not self.is_recording:
            self.swara_label.configure(text="—", fg=Colors.ACCENT)
            self.cents_label.configure(text="0¢", fg=Colors.OK)

        if self.is_recording:
            bars = int(level * 10)
            self.level_label.configure(text="█" * bars + "░" * (10 - bars))
        else:
            self.level_label.configure(text="░" * 10)

        if self.update_counter % 5 == 0:
            self._draw_swara_bars(self.raaga_analyzer.get_note_distribution())

        if self.update_counter % 12 == 0 and self.is_recording:
            self._update_raaga()

        total = sum(self.raaga_analyzer.note_histogram)
        self.notes_label.configure(text=f"Notes: {total}")

        self.root.after(50, self._update_ui)

    def _update_raaga(self):
        results = self.raaga_analyzer.analyze_raaga()
        if not results:
            return

        name, score, data = results[0]
        conf = min(score, 100)

        self.raaga_name_label.configure(
            text=f"🎵 {name}",
            fg=Colors.ACCENT if conf > 30 else Colors.TEXT_M
        )
        self.raaga_conf_label.configure(text=f"Confidence: {conf:.1f}%")
        self._update_conf_bar(conf)

        self.info_labels['thaat'].configure(text=data.get('thaat', '—'))
        self.info_labels['mood'].configure(text=data.get('mood', '—'))
        self.info_labels['time'].configure(text=data.get('time', '—'))
        self.info_labels['pakad'].configure(text=data.get('pakad', '—'))
        self.info_labels['description'].configure(text=data.get('description', '—'))

        for i, (nl, sl) in enumerate(self.match_labels):
            if i + 1 < len(results):
                rn, rs, _ = results[i + 1]
                nl.configure(text=f"  {rn}", fg=Colors.TEXT2)
                sl.configure(text=f"{min(rs, 100):.0f}%", fg=Colors.ACCENT2)
            else:
                nl.configure(text="—", fg=Colors.TEXT_M)
                sl.configure(text="")

    def on_close(self):
        self.stop_recording()
        self.root.destroy()


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 60)
    print("  🎵 Raaga Detector — Made with ❤️ by Namith")
    print("=" * 60)
    print()

    # Pre-check sounddevice
    print("  Checking audio system...")
    try:
        devices = sd.query_devices()
        input_count = sum(1 for d in devices if d['max_input_channels'] > 0)
        print(f"  Found {input_count} input device(s)")

        if input_count > 0:
            default = sd.default.device
            print(f"  Default input device: {default[0]}")
            if default[0] is not None and default[0] >= 0:
                dev_info = sd.query_devices(default[0])
                print(f"  Name: {dev_info['name']}")
                print(f"  Sample Rate: {dev_info['default_samplerate']}Hz")
                print(f"  Channels: {dev_info['max_input_channels']}")
        else:
            print("  ⚠ No input devices found!")
            print("  Connect a microphone and restart.")
    except Exception as e:
        print(f"  ⚠ Audio system check failed: {e}")

    print()
    print("  Starting UI...")
    print("-" * 60)

    root = tk.Tk()

    # Style
    style = ttk.Style()
    try:
        style.theme_use('clam')
    except:
        pass

    app = RaagaDetectorApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)

    # Center
    root.update_idletasks()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    w, h = 1200, 820
    x = (sw - w) // 2
    y = (sh - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()
