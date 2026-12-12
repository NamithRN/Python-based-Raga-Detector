<div align="center">

<img src="assets/hero-banner.svg" alt="Raaga Detector — Real-Time Hindustani Classical Raga & Swara DSP Engine" width="100%"/>

<br/><br/>

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/DSP-NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://numpy.org/)
[![SoundDevice](https://img.shields.io/badge/Audio-sounddevice%20%2F%20PortAudio-6c5ce7?style=for-the-badge)](https://python-sounddevice.readthedocs.io/)
[![Tkinter](https://img.shields.io/badge/UI-Tkinter%2020FPS%20Canvas-fd79a8?style=for-the-badge)](https://docs.python.org/3/library/tkinter.html)
[![Raagas](https://img.shields.io/badge/Built--in%20Raagas-20%20Hindustani-00b894?style=for-the-badge)](#-the-20-raaga-atlas)

<h3>
  <em>Listen → Calibrate Sa → Track Swaras → Map Transitions → Discover the Raaga</em>
</h3>

<p>
  <strong>A zero-bloat, single-file Python desktop studio</strong> (<code>rag.py</code>) that captures live microphone audio, fuses <strong>YIN + Normalized Autocorrelation</strong> pitch tracking with <strong>3-second tonic (Sa) calibration</strong>, and classifies <strong>20 Hindustani classical raagas</strong> using a 100-point musicological scoring engine.
</p>

<p>
  <a href="#-live-studio-interface">UI Preview</a> •
  <a href="#-dsp--classification-pipeline">DSP Pipeline</a> •
  <a href="#-100-point-raaga-scoring-engine">Scoring Math</a> •
  <a href="#-the-20-raaga-atlas">20-Raaga Atlas</a> •
  <a href="#-quickstart">Quickstart</a> •
  <a href="#-add-a-new-raaga-in-30-seconds">Extend</a>
</p>

</div>

---

## ✨ Why This Project Stands Out

Most audio-to-raga demos break on the first real microphone or rely on fragile cloud APIs. **`rag.py` runs 100% locally offline** and packs four specialized engines into a cohesive, real-time studio:

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🎙️ Bulletproof 3-Tier Audio Discovery</h3>
      <p><code>AudioDeviceManager</code> automatically probes your default mic, iterates all system input devices across <code>1</code> &amp; <code>2</code> channels and 7 sample rates (<code>44.1kHz</code> → <code>8kHz</code>), and provides a built-in <strong>🔧 Audio Fix</strong> diagnostic modal with live device testing and one-click error reports.</p>
    </td>
    <td width="50%" valign="top">
      <h3>⚡ Hybrid YIN + Autocorrelation Pitch</h3>
      <p><code>PitchDetector</code> runs both <strong>CMNDF YIN</strong> and <strong>Hanning-windowed Normalized Autocorrelation</strong> across <code>60 Hz – 1200 Hz</code>, refines lags via <strong>parabolic interpolation</strong>, fuses agreeing estimates, and applies a <strong>5-frame median filter</strong> to suppress vocal jitter.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎯 Interactive 3-Second Sa Calibration</h3>
      <p>Indian classical music is <em>relative to the performer's tonic</em>. Hit <strong>🎯 Calibrate Sa</strong>, sing your Sa for 3 seconds, and a <strong>trimmed-median outlier filter</strong> locks your reference frequency (default <code>261.63 Hz</code>) for microtonal cent-accurate swara mapping.</p>
    </td>
    <td width="50%" valign="top">
      <h3>🧠 Musicological 12×12 Transition Brain</h3>
      <p>Instead of naive note matching, <code>RaagaAnalyzer</code> builds a live <strong>duration-weighted swara profile</strong> and a <strong>12×12 swara transition matrix</strong>—evaluating swara overlap, foreign-note penalties, <strong>Vadi/Samvadi</strong> dominance, and <strong>Aroha/Avaroha</strong> movement.</p>
    </td>
  </tr>
</table>

---

## 🖥️ Live Studio Interface

<div align="center">
  <img src="assets/studio-preview.svg" alt="Raaga Detector Studio Interface Blueprint" width="100%"/>
</div>

| Studio Region | What It Displays in Real Time | Refresh Cadence |
| :--- | :--- | :--- |
| **Swara Mandala (`viz_canvas`)** | Pulsing RMS energy rings + rotating 12-node chromatic swara constellation (`S r R g G M M♯ P d D n N`) | `50 ms` (`20 FPS`) |
| **Telemetry Strip** | Live pitch (`Hz`), current **Swara**, color-coded **Cents Tuner** (`<10¢` green, `<25¢` amber, `≥25¢` red), and 10-bar RMS meter | `50 ms` (`20 FPS`) |
| **Swara Histogram (`bars_canvas`)** | Normalized 12-swara distribution bars with peak highlights and exact percentage share | Every `250 ms` |
| **Raaga Intelligence Panel** | Top-ranked Raaga, `0–100%` confidence bar, **Thaat**, **Mood**, **Prahar/Time**, **Pakad**, description, and top-4 runner-ups | Every `600 ms` |

---

## 🔬 DSP & Classification Pipeline

```mermaid
flowchart LR
    A["🎙️ Live Microphone<br/>sounddevice InputStream<br/>float32 · ~100ms blocks"] --> B["🔊 Dual Pitch Engine<br/>60 Hz – 1200 Hz"]

    subgraph B ["PitchDetector (rag.py)"]
      direction TB
      B1["YIN (CMNDF, thr=0.15)<br/>+ Parabolic Interp"]
      B2["Normalized Autocorrelation<br/>Hanning + RMS ≥ 0.015"]
      B3["Consensus Fusion<br/>0.9 &lt; ratio &lt; 1.1 → Mean<br/>+ 5-Sample Median Filter"]
      B1 --> B3
      B2 --> B3
    end

    B --> C{"🎯 Calibrating Sa?"}
    C -- "Yes (3s window)" --> D["Trimmed Median<br/>Updates Sa Reference Hz"]
    C -- "No (Live Analysis)" --> E["🎼 Semitone & Cents Mapper<br/>12 · log₂(f / f_Sa)"]

    E --> F["📊 RaagaAnalyzer State<br/>• Note Histogram [12]<br/>• Cumulative Durations [12]<br/>• Transition Matrix [12×12]"]
    F --> G["🧠 100-Pt Musicological Scorer<br/>Active Swaras (&gt;2.5% dur, ≥3)"]
    G --> H["✨ Top-5 Ranked Raagas<br/>Confidence + Thaat + Pakad"]
```

<details>
<summary><strong>🛡️ View 3-Tier AudioDeviceManager Fallback &amp; Recovery State Machine</strong></summary>

<br/>

When the app launches, `AudioDeviceManager.find_working_device()` probes audio hardware on a background thread so the UI never freezes:

```mermaid
stateDiagram-v2
    [*] --> ProbeDefault: App Launch (500ms)
    ProbeDefault --> Ready: Default input succeeds\n(default SR -> 44.1k..32k)
    ProbeDefault --> ScanAllDevices: Default fails
    ScanAllDevices --> Ready: Any device succeeds\n(channels 1 & 2 x 7 SRs)
    ScanAllDevices --> SystemNoneFallback: All explicit devices fail
    SystemNoneFallback --> Ready: device=None succeeds
    SystemNoneFallback --> AudioFixModal: All strategies exhausted\n(🔧 Audio Fix Diagnostics)
```

Even if a live stream raises `sd.PortAudioError` after startup, `_try_fallback_recording()` automatically retries `44100`, `48000`, `22050`, `16000`, and `8000 Hz` mono streams on `device=None` before alerting the user.

</details>

---

## 🧮 100-Point Raaga Scoring Engine

Once at least **3 distinct swaras** exceed `2.5%` of total sung duration (`get_active_swaras(threshold=0.025)`), `RaagaAnalyzer._score()` evaluates every candidate in `RAAGA_DATABASE` across four weighted musicological dimensions:

| Signal Component | Max Weight | Mathematical Formula / Logic | Musical Intuition |
| :--- | :---: | :--- | :--- |
| **1. Swara Set Jaccard** | **`+40 pts`** | `40 × \|Active ∩ Raaga\| / \|Active ∪ Raaga\|` | Rewards matching the exact scale (*Aroha ∪ Avaroha*) without missing core notes. |
| **2. Foreign Swara Penalty** | **`-20 pts`** | `-20 × \|Active \ Raaga\| / \|Active\|` | Penalizes singing *varjit* (forbidden) notes that violate the raaga's grammar. |
| **3. Vadi & Samvadi Dominance** | **`+20 pts`** | `min(dur[Vadi]/T × 100, 10) + min(dur[Samvadi]/T × 80, 10)` | Differentiates raagas with identical scales (e.g., *Bageshri* vs *Kafi*) by king/queen note emphasis. |
| **4. Aroha / Avaroha Transitions** | **`+20 pts`** | `20 × (matched sequential bigrams / total Aroha+Avaroha steps)` | Checks whether consecutive swara movements follow authentic ascending/descending paths. |

<details>
<summary><strong>📐 Dive into Pitch &amp; Microtonal Formulas Inside <code>rag.py</code></strong></summary>

- **Semitone & Swara Index**:
  $$\text{semitones} = 12 \cdot \log_2\left(\frac{f}{f_{\text{Sa}}}\right), \quad \text{swara\_index} = \text{round}(\text{semitones}) \bmod 12$$
- **Microtonal Cent Deviation**:
  $$\text{cents} = (\text{semitones} - \text{round}(\text{semitones})) \times 100$$
- **YIN Cumulative Mean Normalized Difference Function (CMNDF)**:
  $$d'(\tau) = \begin{cases} 1 & \tau = 0 \\ \dfrac{d(\tau)}{\frac{1}{\tau}\sum_{j=1}^{\tau} d(j)} & \tau > 0 \end{cases}, \quad d(\tau) = \sum_{j=0}^{W-1} (x_j - x_{j+\tau})^2$$
  Picks the first local minimum below `threshold = 0.15` (with fallback `< 0.4`) and refines $\tau$ via 3-point parabolic interpolation.

</details>

---

## 🎼 The 20-Raaga Atlas

All **20 Hindustani classical raagas** built into `RAAGA_DATABASE`, spanning **8 Thaats** across the full **24-hour Prahar cycle**:

```text
🌅 Dawn / Morning      ──► Bhairav · Bhairavi · Ahir Bhairav
☀️ Late Morning        ──► Todi · Jaunpuri
🌤️ Afternoon           ──► Bhimpalasi
🌆 Sunset / Evening    ──► Marwa · Puriya Dhanashri · Yaman · Yaman Kalyan
🌙 Night (1st–2nd)     ──► Hansadhwani · Kedar · Durga · Shankara · Bageshri · Bihag · Darbari Kanada
🌌 Late Night (3rd+)   ──► Kafi · Des · Malkauns
```

<details open>
<summary><strong>📖 Complete 20-Raaga Reference Table (Exact Aroha, Avaroha, Vadi/Samvadi &amp; Pakad from <code>rag.py</code>)</strong></summary>

| # | Raaga | Thaat | Vadi / Samvadi | Aroha | Avaroha | Pakad (Signature Phrase) | Time &amp; Mood |
| :-: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| 1 | **Yaman** | Kalyan | `Ga` / `Dha` | `S R G M♯ P D N S'` | `S' N D P M♯ G R S` | `N R G — M# D N S'` | Evening (1st Prahar) · *Devotional, Romantic, Serene* |
| 2 | **Yaman Kalyan** | Kalyan | `Ga` / `Dha` | `S R G M♯ P D N S'` | `S' N D P M G R S` | `N R G R — G M# D N S'` | Evening · *Romantic, Gentle, Contemplative* |
| 3 | **Kedar** | Kalyan | `Ma` / `Sa` | `S M M♯ P D N S'` | `S' N D P M G R S` | `S M M# P — D M P, G M R S` | Night (1st Prahar) · *Devotional, Peaceful, Meditative* |
| 4 | **Shankara** | Kalyan | `Pa` / `Re` | `S R G M♯ P D S'` | `S' D P M♯ G R S` | `S R G — M# P D P, G M# G R S` | Night · *Devotional, Majestic, Uplifting* |
| 5 | **Bhairav** | Bhairav | `Dha` / `Re` | `S r G M P d N S'` | `S' N d P M G r S` | `S r G M P — d P, G M r S` | Early Morning (Dawn) · *Solemn, Devotional, Majestic* |
| 6 | **Ahir Bhairav** | Bhairav | `Ga` / `Pa` | `S r G M P D n S'` | `S' n D P M G r S` | `S r G M P — D n P, M G r S` | Morning · *Devotional, Serene, Morning calm* |
| 7 | **Bhairavi** | Bhairavi | `Ma` / `Sa` | `S r g M P d n S'` | `S' n d P M g r S` | `S r g M P — d P, g M r S` | Morning / Finale · *Devotional, Compassionate, Serene* |
| 8 | **Malkauns** | Bhairavi | `Ma` / `Ni♭` | `S g M d n S'` | `S' n d M g S` | `S g M d n — d M g S` | Late Night (3rd Prahar) · *Serious, Meditative, Mystical* |
| 9 | **Bhimpalasi** | Kafi | `Ma` / `Sa` | `S g M P n S'` | `S' N D P M g R S` | `g M P — n P D P, M g R S` | Afternoon · *Romantic, Tender, Yearning* |
| 10 | **Kafi** | Kafi | `Pa` / `Sa` | `S R g M P D n S'` | `S' n D P M g R S` | `S R g M P — D n P, M g R S` | Late Night · *Romantic, Playful, Spring-like* |
| 11 | **Bageshri** | Kafi | `Ga♭` / `Ni♭` | `S R g M P D n S'` | `S' n D P M g R S` | `S g M D n — D M g R S` | Night (2nd Prahar) · *Romantic, Tender, Nighttime* |
| 12 | **Darbari Kanada** | Asavari | `Re` / `Pa` | `S R g M P d n S'` | `S' n d P M g R S` | `S R g — M P, d M P g — M R S` | Late Night (2nd Prahar) · *Majestic, Grave, Royal* |
| 13 | **Jaunpuri** | Asavari | `Dha♭` / `Ga♭` | `S R g M P d n S'` | `S' n d P M g R S` | `S R g M P — d M P, g M R S` | Late Morning · *Gentle, Peaceful* |
| 14 | **Bihag** | Bilawal | `Ga` / `Dha` | `S G M M♯ P D N S'` | `S' N D P M G R S` | `S G M M# P — G M G R S` | Late Night (2nd Prahar) · *Romantic, Dreamy, Beautiful* |
| 15 | **Durga** | Bilawal | `Re` / `Pa` | `S R M P D S'` | `S' D P M R S` | `S R M P — D P M R S` | Night · *Valor, Strength, Devotional* |
| 16 | **Hansadhwani** | Bilawal | `Re` / `Pa` | `S R G P N S'` | `S' N P G R S` | `S R G P N — G P R S` | 1st Prahar of Night · *Auspicious, Joyful, Bright* |
| 17 | **Des** | Khamaj | `Re` / `Pa` | `S R G M P D n S'` | `S' N D P M G R S` | `S R M P — n D P, M G R S` | Late Night · *Romantic, Patriotic, Monsoon* |
| 18 | **Todi** | Todi | `Dha♭` / `Ga♭` | `S r g M♯ P d N S'` | `S' N d P M♯ g r S` | `S r g — M# d — d P, M# g r S` | Late Morning · *Pathos, Yearning, Intense* |
| 19 | **Marwa** | Marwa | `Dha` / `Re` | `S r G M♯ D N S'` | `S' N D M♯ G r S` | `r G — M# D N D — N r' S'` | Evening (Sunset) · *Restless, Intense, Sunset* |
| 20 | **Puriya Dhanashri** | Purvi | `Pa` / `Ga` | `S r G M♯ P d N S'` | `S' N d P M♯ G r S` | `N r G — M# P, d N P d — M# G r S` | Evening · *Contemplative, Devotional* |

</details>

<details>
<summary><strong>🎨 12-Swara Chromatic &amp; UI Color Mapping Reference</strong></summary>

| Index | Swara | Notation | Default Freq (`Sa = C4`) | UI Color | Role in Visualizer |
| :-: | :--- | :---: | :---: | :--- | :--- |
| `0` | **Sa** | `S` | `261.63 Hz` | `#ff6b6b` | Shadja (Calibrated Tonic Anchor) |
| `1` | **Re♭** | `r` | `277.19 Hz` | `#ffa502` | Komal Rishabh |
| `2` | **Re** | `R` | `293.67 Hz` | `#ff8c00` | Shuddha Rishabh |
| `3` | **Ga♭** | `g` | `311.13 Hz` | `#ffd43b` | Komal Gandhar |
| `4` | **Ga** | `G` | `329.63 Hz` | `#ffe066` | Shuddha Gandhar |
| `5` | **Ma** | `M` | `349.23 Hz` | `#51cf66` | Shuddha Madhyam |
| `6` | **Ma♯** | `M♯` | `370.00 Hz` | `#20c997` | Teevra Madhyam |
| `7` | **Pa** | `P` | `392.00 Hz` | `#339af0` | Pancham |
| `8` | **Dha♭** | `d` | `415.31 Hz` | `#845ef7` | Komal Dhaivat |
| `9` | **Dha** | `D` | `440.01 Hz` | `#9775fa` | Shuddha Dhaivat |
| `10` | **Ni♭** | `n` | `466.17 Hz` | `#f06595` | Komal Nishad |
| `11` | **Ni** | `N` | `493.89 Hz` | `#e64980` | Shuddha Nishad |

</details>

---

## 🚀 Quickstart

### 1. Clone the repository

```bash
git clone https://github.com/NamithRN/Python-based-Raga-Detector.git
cd Python-based-Raga-Detector
```

### 2. Create & activate a virtual environment

```bash
python -m venv .venv
```

| OS | Activation Command |
| :--- | :--- |
| **Windows (PowerShell / CMD)** | `.venv\Scripts\activate` |
| **Linux / macOS** | `source .venv/bin/activate` |

### 3. Install dependencies & run

```bash
pip install numpy sounddevice
python rag.py
```

> **Note:** `rag.py` also attempts an automatic `pip install sounddevice` if `sounddevice` is missing. On Linux, if `tkinter` or PortAudio isn't preinstalled, install your distro packages first:
> ```bash
> sudo apt-get install python3-tk libportaudio2
> ```

---

## 🎯 How to Get Pinpoint Accuracy

1. **Wait for the green `✅ Ready` status** — `AudioDeviceManager` auto-selects the cleanest sample rate on startup.
2. **Click `🎤 Start Listening`** — grant OS microphone permission if prompted.
3. **Click `🎯 Calibrate Sa` and hold your tonic (`Sa`) steadily for 3 seconds** — this tailors the entire semitone lattice to your vocal range or instrument scale (e.g., C♯, D, F, or G♯ instead of default `261.63 Hz`).
4. **Sing or play an *Alap* or *Pakad* phrase** — once 3+ active swaras are captured, the right-hand panel locks onto the top Raaga and displays runner-up candidates in real time.
5. **Hit `🔄 Reset`** between different raagas to clear the transition matrix and note histogram.

<details>
<summary><strong>🔧 Audio Troubleshooting Tips (Built Into <code>🔧 Audio Fix</code>)</strong></summary>

- Click **`🔧 Audio Fix`** inside the app to inspect all detected input devices, test any specific microphone index, re-run auto-detection, or copy a full diagnostic error report to your clipboard.
- **Windows:** *Settings → Privacy & Security → Microphone → Allow desktop apps to access your microphone*.
- **macOS:** *System Settings → Privacy & Security → Microphone* — allow Terminal / IDE / Python.
- **Linux:** Verify your active source in `pavucontrol` (PulseAudio / PipeWire) and ensure `libportaudio2` is installed.

</details>

---

## 🧩 Add a New Raaga in 30 Seconds

`RAAGA_DATABASE` inside `rag.py` uses clean 12-tone semitone indices (`0 = Sa` through `12 = Upper Sa'`). Drop a new entry into `RAAGA_DATABASE` and it immediately becomes detectable in the live engine:

```python
'Hamsadhwani_Custom': {
    'aroha':   [0, 2, 4, 7, 11, 12],   # S  R  G  P  N  S'
    'avaroha': [12, 11, 7, 4, 2, 0],   # S' N  P  G  R  S
    'vadi': 2,                         # Re (index 2)
    'samvadi': 7,                      # Pa (index 7)
    'thaat': 'Bilawal',
    'mood': 'Auspicious, Joyful, Bright',
    'time': 'First Prahar of Night',
    'description': 'Auspicious pentatonic raaga. No Ma, No Dha.',
    'pakad': 'S R G P N — G P R S'
}
```

---

## 📁 Repository Layout

```text
Python-based-Raga-Detector/
├── rag.py                    # Complete desktop application (AudioDeviceManager, PitchDetector, RaagaAnalyzer, UI)
├── assets/
│   ├── hero-banner.svg       # Custom 12-Swara Mandala hero graphic
│   └── studio-preview.svg    # Vector blueprint of the live Tkinter studio UI
└── README.md                 # Project documentation
```

---

## ⚠️ Scope & Musical Disclaimer

Indian classical music thrives on microtonal inflections (*shrutis*), expressive glides (*meend*), oscillations (*gamak* / *andolan*), and subtle phraseology (*chalan*) that distinguish allied raagas sharing identical scales. This tool is built for **education, vocal practice, and DSP experimentation** — treat its output as an intelligent musicological estimate rather than an absolute concert-hall authority.

---

<div align="center">

### 👨‍💻 Author

**Namith RN** ([@NamithRN](https://github.com/NamithRN))
<br/>
Python Developer • Music Enthusiast • Builder

<br/>

<sub>If this project helped you explore Indian classical music through Python DSP, consider giving it a ⭐ <strong>Star</strong>!</sub>

</div>
