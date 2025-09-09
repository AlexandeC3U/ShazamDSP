import { AudioVisualizationData } from '../types';

export class AudioProcessor {
  private audioContext: AudioContext | null = null;
  private analyser: AnalyserNode | null = null;
  private dataArray: Uint8Array | null = null;

  constructor() {
    this.initAudioContext();
  }

  private initAudioContext() {
    try {
      this.audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
    } catch (error) {
      console.error('Web Audio API not supported:', error);
    }
  }

  async setupAnalyzer(stream: MediaStream): Promise<void> {
    if (!this.audioContext) {
      throw new Error('AudioContext not available');
    }

    this.analyser = this.audioContext.createAnalyser();
    this.analyser.fftSize = 2048;
    this.analyser.smoothingTimeConstant = 0.8;

    const source = this.audioContext.createMediaStreamSource(stream);
    source.connect(this.analyser);

    this.dataArray = new Uint8Array(this.analyser.frequencyBinCount);
  }

  getFrequencyData(): number[] {
    if (!this.analyser || !this.dataArray) {
      return [];
    }

    this.analyser.getByteFrequencyData(this.dataArray);
    return Array.from(this.dataArray);
  }

  getTimeDomainData(): number[] {
    if (!this.analyser || !this.dataArray) {
      return [];
    }

    this.analyser.getByteTimeDomainData(this.dataArray);
    return Array.from(this.dataArray);
  }

  getVisualizationData(): AudioVisualizationData {
    const frequencies = this.getFrequencyData();
    const timeDomain = this.getTimeDomainData();

    // Calculate frequency bins (simplified)
    const sampleRate = this.audioContext?.sampleRate || 44100;
    const nyquist = sampleRate / 2;
    const binCount = frequencies.length;
    
    const freqBins = frequencies.map((_, index) => {
      return (index * nyquist) / binCount;
    });

    // Detect peaks (simplified peak detection)
    const peaks: Array<{ time: number; frequency: number; magnitude: number }> = [];
    const threshold = Math.max(...frequencies) * 0.7; // 70% of max amplitude

    frequencies.forEach((amplitude, index) => {
      if (amplitude > threshold && index > 0 && index < frequencies.length - 1) {
        // Check if it's a local maximum
        if (amplitude > frequencies[index - 1] && amplitude > frequencies[index + 1]) {
          peaks.push({
            time: Date.now() / 1000, // Current time in seconds
            frequency: freqBins[index],
            magnitude: amplitude / 255, // Normalize to 0-1
          });
        }
      }
    });

    return {
      frequencies: freqBins,
      amplitudes: frequencies.map(f => f / 255), // Normalize to 0-1
      peaks: peaks.slice(0, 20), // Limit to top 20 peaks
    };
  }

  cleanup() {
    if (this.audioContext && this.audioContext.state !== 'closed') {
      this.audioContext.close();
    }
  }
}

export class AudioRecorder {
  private mediaRecorder: MediaRecorder | null = null;
  private audioChunks: Blob[] = [];
  private stream: MediaStream | null = null;

  async startRecording(): Promise<MediaStream> {
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          sampleRate: 44100,
        }
      });

      this.mediaRecorder = new MediaRecorder(this.stream, {
        mimeType: 'audio/webm;codecs=opus',
      });

      this.audioChunks = [];

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data);
        }
      };

      this.mediaRecorder.start(100); // Collect data every 100ms
      return this.stream;
    } catch (error) {
      throw new Error(`Failed to start recording: ${error}`);
    }
  }

  stopRecording(): Promise<Blob> {
    return new Promise((resolve, reject) => {
      if (!this.mediaRecorder) {
        reject(new Error('No active recording'));
        return;
      }

      this.mediaRecorder.onstop = () => {
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
        this.cleanup();
        resolve(audioBlob);
      };

      this.mediaRecorder.onerror = (error) => {
        this.cleanup();
        reject(error);
      };

      this.mediaRecorder.stop();
    });
  }

  cleanup() {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop());
      this.stream = null;
    }
    this.mediaRecorder = null;
    this.audioChunks = [];
  }

  isRecording(): boolean {
    return this.mediaRecorder?.state === 'recording';
  }
}

export const formatDuration = (seconds: number): string => {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
};

export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

export const getAudioFileInfo = (file: File): Promise<{
  duration: number;
  sampleRate?: number;
}> => {
  return new Promise((resolve, reject) => {
    const audio = new Audio();
    audio.preload = 'metadata';
    
    audio.onloadedmetadata = () => {
      resolve({
        duration: audio.duration,
        // Sample rate is not easily accessible from HTML5 Audio API
        // Would need Web Audio API for more detailed analysis
      });
    };
    
    audio.onerror = () => {
      reject(new Error('Failed to load audio file'));
    };
    
    audio.src = URL.createObjectURL(file);
  });
};
