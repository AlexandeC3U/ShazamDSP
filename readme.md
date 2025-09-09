# Technical Documentation: Shazam-Like Music Recognition System

This document presents the complete technical know-how, mathematical foundations, system design, and implementation blueprint for building a Shazam-like music recognition system. It integrates research findings with step-by-step derivations, equations, and illustrative SVG visuals.

---

## 1. Introduction

Music recognition aims to identify songs from short audio snippets. Shazam pioneered this field by introducing robust audio fingerprints based on **spectral peaks** and a fast **hashing algorithm** for large-scale search. This document explains the full pipeline:

- **Signal analysis**: Fourier transform, spectrograms, and spectral peaks.
- **Fingerprinting**: constellation maps and anchor–target hashing.
- **Matching**: offset histograms and voting.
- **System architecture**: offline indexing, online query, distributed database.
- **Optimizations**: efficient DSP, probabilistic collision control.

---

## 2. Mathematical Foundations

### 2.1 Continuous and Discrete Fourier Transform

A continuous-time audio signal $x(t)$ can be decomposed into sinusoids:

$$
X(f) = \int_{-\infty}^{\infty} x(t) e^{-j 2 \pi f t} \, dt
$$

This reveals the frequency content. The inverse transform reconstructs the original waveform.

For discrete signals of length $N$:

$$
X[k] = \sum_{n=0}^{N-1} x[n] e^{-j 2 \pi k n / N}, \quad k = 0, \dots, N-1
$$

- $x[n]$: sampled signal
- $X[k]$: frequency bin at index $k$

Efficient computation is achieved using the **Fast Fourier Transform (FFT)**, reducing complexity from $O(N^2)$ to $O(N \log N)$.

**Illustration: Time-domain signal and its FFT**
![Time-domain signal](images/time_domain_signal.png)

![FFT spectrum](images/spectrum.png)

---

### 2.2 Short-Time Fourier Transform (STFT)

Applying a single FFT to an entire song loses timing information. The **STFT** solves this by computing local Fourier transforms on overlapping windows:

$$
X(t, k) = \sum_{m=0}^{M-1} x[tH + m] w[m] e^{-j 2 \pi k m / M}
$$

- $M$: window length
- $H$: hop size (shift between windows)
- $w[m]$: window function (Hann, Hamming)

The squared magnitude yields the **spectrogram**:

$$
S(t, k) = |X(t, k)|^2
$$

**Illustration: Spectrogram**
![Spectrogram](images/spectogram.png)

**Trade-off:**
- Long windows → high frequency resolution, poor time localization.
- Short windows → fine time resolution, coarse frequency bins.

This trade-off is formalized by the **time–frequency uncertainty principle**:

$$
\sigma_t \sigma_f \geq \frac{1}{4 \pi}
$$

---

## 3. From Spectrograms to Constellation Maps

### 3.1 Peak Detection

The spectrogram is dense. Shazam reduces it to a sparse **constellation map**:
- Peaks are local maxima above neighbors in a $(\tau, \kappa)$ neighborhood.
- Each peak is stored as $(t, f)$ coordinate.
- Magnitude is ignored → robustness to gain changes.

### 3.2 Advantages of Peaks
- **Robustness**: noise must be louder than peaks to obscure them.
- **Compactness**: small fraction of data is stored.
- **Specificity**: constellation patterns uniquely identify songs.
- **Invariance**: robust to equalization, volume changes.

**Illustration: Constellation Map**
![Constellation peaks](images/constellation.png)


## 4. Fingerprint Generation: Hashing Constellations

### 4.1 Anchor–Target Hashing

Shazam encodes relative relationships between peaks. For anchor $(t_a, f_a)$ and target $(t_t, f_t)$ within $T_{min} \leq t_t - t_a \leq T_{max}$:

$$
h = (f_a, f_t, \Delta t), \quad \Delta t = t_t - t_a
$$

- Frequencies $f_a, f_t$ and time difference $\Delta t$ are quantized.
- Packed into 32-bit integers.
- **Fan-out** parameter controls how many targets per anchor.

![Anchor-target hashing](images/anchor.png)

### 4.2 Collision Analysis

Let $R = 2^B$ possible hash values and $H$ hashes per song:

$$
p_c \approx 1 - e^{-H(H-1)/(2R)}
$$

Expected collisions across $S$ songs:

$$
E[\text{collisions}] \approx \frac{S H^2}{R}
$$

With $B = 30$–32 and controlled $H$, collisions remain negligible even for millions of songs.

---

## 5. Matching Algorithm

### 5.1 Offset Histogram Method

Recognition uses **offset histograms** to find temporal alignment:

1. **Hash lookup**: For each query hash $h_i$, retrieve all candidates $(song\_id_j, t_{ref})$.
2. **Offset computation**: $\Delta_{ij} = t_{ref} - t_{query_i}$ for each candidate.
3. **Histogram voting**: Accumulate votes in offset bins. True matches create a strong peak.

**Mathematical formulation:**
For query with $Q$ hashes and database returning $C$ total candidates:

$$
H[\delta] = \sum_{i=1}^{Q} \sum_{j \in \mathcal{C}_i} \mathbb{1}[\Delta_{ij} = \delta]
$$

where $\mathcal{C}_i$ are candidates for hash $i$, and $\mathbb{1}[\cdot]$ is the indicator function.

### 5.2 Statistical Confidence Testing

**Likelihood Ratio Test:** Given $K$ matching hashes out of $Q$ total:

$$
\Lambda = K \log \frac{p_1}{p_0} + (Q-K) \log \frac{1-p_1}{1-p_0}
$$

where:
- $p_1$: probability of match given true song (≈ 0.8-0.9)
- $p_0$: probability of random match (≈ 1/database_size)

**Decision threshold:** $\Lambda > \tau$ indicates confident match.

**Binomial confidence:** For large $Q$, use normal approximation:

$$
z = \frac{K - Qp_0}{\sqrt{Qp_0(1-p_0)}} > z_{\alpha}
$$

### 5.3 Multi-Song Disambiguation

When multiple songs have significant peaks:

1. **Peak prominence**: Require winner to exceed runner-up by factor γ ≥ 2.
2. **Temporal consistency**: Check that matches span reasonable time range.
3. **Hash diversity**: Ensure matches come from different time regions.

**Score normalization:**
$$
S_{normalized} = \frac{S_{raw}}{\sqrt{Q \cdot H_{song}}}
$$

where $H_{song}$ is the total hashes for that song in the database.


---

## 6. System Architecture

### 6.1 Offline Processing
- Resample and normalize.
- Compute STFT.
- Detect peaks and generate hashes.
- Store in distributed key–value DB (e.g., RocksDB, Redis).

### 6.2 Online Recognition
- Client records 5–10s snippet.
- Compute peaks and hashes.
- Query database.
- Song with strongest histogram peak returned.

### 6.3 Distributed Index
- Hash index partitioned across shards.
- Hot cache for frequent hashes.
- Query fan-out to shards, merge results.

**Illustration: System Diagram**
![Distributed architecture](images/sequence.png)


---

## 7. Advanced DSP Topics

- **Window design:** Hann window main-lobe width $\tfrac{8\pi}{M}$; sidelobes −31 dB vs −13 dB for rectangular.
- **Reassignment:** Instantaneous frequency sharpening:

$$
\hat{\omega}_{t,k} = \angle X[t,k] - \angle X[t-1,k] + \frac{2\pi kH}{M}
$$

- **False peak control:** If noise magnitudes follow Rayleigh($\sigma$), adaptive threshold:

$$
\tau = \sigma \sqrt{-2 \ln \left(1 - (1-\alpha)^{1/B}\right)}
$$

---

## 8. Implementation Blueprint

### 8.1 Technology Stack

**Backend (Python):**
- **NumPy/SciPy**: Efficient numerical computations and signal processing
- **librosa**: Audio loading, resampling, and advanced DSP operations
- **FastAPI**: High-performance async API framework
- **Redis**: In-memory database for hash indexing and caching
- **SQLite/PostgreSQL**: Metadata storage (song info, artist, etc.)
- **Uvicorn**: ASGI server for production deployment

**Frontend:**
- **React/Next.js**: Modern UI framework
- **Web Audio API**: Browser-based audio recording and playback
- **Tailwind CSS**: Utility-first styling
- **Chart.js/D3.js**: Visualization of spectrograms and constellation maps

### 8.2 Python Module Structure

```
shazam-clone/
├── backend/
│   ├── dsp/
│   │   ├── __init__.py
│   │   ├── windowing.py      # Window functions & STFT
│   │   ├── peaks.py          # Spectrogram + peak detection
│   │   └── preprocessing.py  # Audio normalization & resampling
│   ├── fingerprinting/
│   │   ├── __init__.py
│   │   ├── hash.py          # Constellation hashing
│   │   └── quantization.py  # Frequency/time quantization
│   ├── database/
│   │   ├── __init__.py
│   │   ├── redis_index.py   # Hash storage & retrieval
│   │   └── metadata.py      # Song metadata management
│   ├── matching/
│   │   ├── __init__.py
│   │   └── recognition.py   # Offset histogram matching
│   ├── api/
│   │   ├── __init__.py
│   │   ├── server.py        # FastAPI application
│   │   └── endpoints.py     # API route handlers
│   ├── utils/
│   │   ├── __init__.py
│   │   └── config.py        # Configuration management
│   └── main.py              # Application entry point
├── frontend/
├── requirements.txt
├── docker-compose.yml
└── README.md
```

### 8.3 Key Implementation Parameters

**STFT Configuration:**
- Sample rate: 22,050 Hz (reduces computational load)
- Window size: 2048 samples (~93ms at 22kHz)
- Hop size: 512 samples (75% overlap)
- Window function: Hann window

**Peak Detection:**
- Neighborhood size: 20 time frames × 10 frequency bins
- Minimum peak separation: 10 Hz in frequency, 50ms in time
- Dynamic threshold: 3σ above local noise floor

**Hashing Parameters:**
- Anchor-target time range: 0.1s to 2.0s
- Fan-out factor: 15 targets per anchor
- Frequency quantization: 1023 bins (10 bits)
- Time quantization: 255 bins (8 bits)
- Hash size: 32 bits total

### 8.4 Performance Optimizations

**DSP Optimizations:**
```python
# Pre-allocate STFT buffers
stft_buffer = np.zeros((n_fft // 2 + 1, n_frames), dtype=np.complex64)

# Vectorized peak detection using scipy.ndimage
from scipy.ndimage import maximum_filter
peaks = (spectrogram == maximum_filter(spectrogram, size=neighborhood))
```

**Database Optimizations:**
- Hash bucketing to reduce collision chains
- LRU cache for frequently accessed hashes
- Batch operations for bulk indexing
- Connection pooling for concurrent requests

**Memory Management:**
- Stream processing for large audio files
- Garbage collection hints after heavy computations
- Memory-mapped files for large datasets

### 8.5 API Design

**Core Endpoints:**

```python
# Recognition endpoint
POST /api/recognize
Content-Type: multipart/form-data
Body: audio file (WAV/MP3, max 30s)
Response: {
    "match": {
        "song_id": "abc123",
        "title": "Song Title",
        "artist": "Artist Name",
        "confidence": 0.95,
        "offset": 45.2  # seconds into original song
    },
    "processing_time": 0.234
}

# Indexing endpoint (admin)
POST /api/index
Content-Type: multipart/form-data
Body: {
    "audio": file,
    "metadata": {
        "title": "Song Title",
        "artist": "Artist Name",
        "album": "Album Name"
    }
}

# Health check
GET /api/health
Response: {"status": "healthy", "database_size": 10000}
```

### 8.6 Deployment Architecture

**Production Stack:**
- **Load Balancer**: Nginx with SSL termination
- **API Gateway**: Rate limiting, authentication
- **Application Servers**: Multiple FastAPI instances behind Gunicorn
- **Cache Layer**: Redis cluster for hash lookups
- **Database**: PostgreSQL for metadata, Redis for fingerprints
- **File Storage**: S3/MinIO for audio files
- **Monitoring**: Prometheus + Grafana

**Docker Configuration:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Kubernetes Deployment:**
- Horizontal Pod Autoscaler based on CPU/memory
- Redis StatefulSet with persistence
- Ingress controller for HTTPS
- ConfigMaps for environment-specific settings

### 8.7 Complete Docker Deployment

**One-Command Deployment:**
```bash
# Start the complete stack
docker-compose up -d

# Initialize database
docker-compose exec api python cli.py init-db

# Access the application
# Frontend: http://localhost:3000
# API: http://localhost:8000
# Production: http://localhost (with nginx)
```

**Services Included:**
- **Frontend**: React app with nginx (port 3000)
- **Backend API**: Python FastAPI (port 8000)
- **Redis**: Hash index storage (port 6379)
- **PostgreSQL**: Metadata database (port 5432)
- **Nginx**: Production load balancer (port 80/443)

**Production Features:**
- SSL termination and HTTPS support
- Rate limiting and security headers
- Health checks and auto-restart
- Gzip compression and caching
- Container networking and isolation

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete deployment guide.

---

## 9. Alternatives and Extensions
- **Chromaprint (AcoustID)**: Chroma features + Hamming distance.
- **Deep learning**: CNN/transformer embeddings + vector search.
- **Wavelet features**: time–frequency decomposition.

---

## 10. Conclusion

The Shazam algorithm combines **signal processing**, **information theory**, and **system design** to deliver real-time recognition. By:
- Extracting spectral peaks,
- Encoding them into robust hashes,
- Matching via offset histograms,

it achieves scalability and robustness across millions of tracks.

This blueprint enables building a full Shazam-like system and provides a foundation for further exploration with deep learning and hybrid fingerprinting methods.

