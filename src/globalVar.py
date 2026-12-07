from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

chunksize = 1024
samplerate = 44100
buffertime = chunksize / samplerate
# fs = 44100