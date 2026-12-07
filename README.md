# Modular DSP Studio

A real-time visual node-based audio Digital Signal Processing (DSP) studio built in Python with PySide2, NodeGraphQt, pyqtgraph, sounddevice, NumPy/SciPy, and Numba.

Wire audio sources, effects, and analyzers on an interactive dark-themed patchbay and monitor both the time-domain waveform and live FFT spectrum as audio streams through the graph.

## Key Features

- **Pull-Based Real-Time Audio Graph:** Callback-driven `sounddevice` streams evaluate connected DSP nodes chunk-by-chunk (`1024` samples at `44.1 kHz`, mono `float32`) starting from `SoundOutputNode`.
- **Custom DSP Algorithms from Scratch:**
  - Stateful IIR biquad Bell and 2nd-order Butterworth low-pass/high-pass filters accelerated with **Numba (`@njit`)** to maintain sample continuity across audio blocks.
  - **Schroeder Reverb** built from four parallel circular-buffer comb filters feeding two series all-pass filters with RT60 decay tuning.
  - **Analog & Digital Modulation:** AM (`DSB-TC`, `DSB-SC`), Hilbert-based SSB (`USB`/`LSB`), FM/PM angle modulation, and ASK.
  - **Effects & Spectral Processing:** Hard/soft/fuzz/foldback distortion, circular-buffer echo, FFT magnitude thresholding noise reducer, impulse convolution, and downsampling.
- **Live Signal Visualization:** Side-by-side `pyqtgraph` time-domain oscilloscope (with per-buffer processing time readout) and live FFT frequency spectrum analyzer.
- **Interactive Parametric EQ:** Multi-band parametric equalizer node with an interactive frequency-response graph.

## Available DSP Nodes

### Sources & I/O
- `SoundInputNode` — Live microphone input stream via a bounded queue.
- `SoundFileNode` — Audio file playback via `soundfile` (a sample `demo.mp3` is included for quick testing).
- `OscilatorNode` — Signal generator supporting Sine, Sawtooth, Square, Triangle, and White Noise waveforms.
- `SoundOutputNode` — Real-time speaker output and live scope/FFT signal feed.

### Processors & Effects
- `EqualizerNode` — Multi-band parametric EQ with interactive curve and filter frequency response view.
- `ReverbNode` — Schroeder comb/all-pass reverberator with decay time (`T`) and wet/dry mix controls.
- `EchoNode` — Delay/feedback echo processor.
- `DistortionNode` — Nonlinear waveshaping (`hard`, `soft`, `fuzz`, `foldback`).
- `ModulationNode` — Amplitude, single-sideband, angle (FM/PM), and ASK modulation.
- `ConvolutionNode` — Time/frequency convolution processor.
- `DownsamplingNode` — Sample-rate reduction / decimation effect.
- `NoiseNode` — FFT-based spectral noise gate and test noise injection.
- `AddNode` — Signal mixer/summer for combining multiple node outputs.

## Tech Stack

- **GUI & Node Editor:** PySide2, NodeGraphQt, Qt.py, pyqtdarktheme, pywinstyles
- **Plotting:** pyqtgraph
- **Audio I/O:** sounddevice, soundfile
- **DSP & Acceleration:** NumPy, SciPy, Numba

## Getting Started

1. Create and activate a Python virtual environment (recommended Python 3.10–3.12):
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application from the repository root:
   ```bash
   python src/main.py
   ```
4. Connect `SoundInputNode`, `OscilatorNode`, or `SoundFileNode` (e.g., load `demo.mp3`) through any chain of DSP nodes into `SoundOutputNode`.

## Repository Branches

- **`main`**: Clean, modular node-based DSP studio.
- **`scratch`**: Archived experimental UI/node scripts and obsolete prototypes.
- **`legacy-prototype`**: Original April 2025 early prototype commits from the repository's initial history.
