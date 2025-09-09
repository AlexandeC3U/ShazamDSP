import React from 'react';
import { motion } from 'framer-motion';
import { AudioVisualizationData } from '../types';

interface AudioVisualizerProps {
  data: AudioVisualizationData;
  className?: string;
}

const AudioVisualizer: React.FC<AudioVisualizerProps> = ({ data, className = '' }) => {
  // Create waveform bars from amplitude data
  const createWaveformBars = () => {
    const barCount = 32;
    const amplitudes = data.amplitudes.length > 0 ? data.amplitudes : new Array(barCount).fill(0);
    
    // Sample amplitudes to get the desired number of bars
    const step = Math.max(1, Math.floor(amplitudes.length / barCount));
    const bars = [];
    
    for (let i = 0; i < barCount; i++) {
      const index = Math.min(i * step, amplitudes.length - 1);
      const amplitude = amplitudes[index] || 0;
      bars.push(amplitude);
    }
    
    return bars;
  };

  // Create frequency spectrum visualization
  const createSpectrumBars = () => {
    const barCount = 64;
    const frequencies = data.frequencies.length > 0 ? data.frequencies : new Array(barCount).fill(0);
    const amplitudes = data.amplitudes.length > 0 ? data.amplitudes : new Array(barCount).fill(0);
    
    const bars = [];
    const step = Math.max(1, Math.floor(frequencies.length / barCount));
    
    for (let i = 0; i < barCount; i++) {
      const index = Math.min(i * step, frequencies.length - 1);
      const frequency = frequencies[index] || 0;
      const amplitude = amplitudes[index] || 0;
      
      bars.push({
        frequency,
        amplitude,
        height: Math.max(0.1, amplitude * 100), // Convert to percentage
      });
    }
    
    return bars;
  };

  const waveformBars = createWaveformBars();
  const spectrumBars = createSpectrumBars();

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Waveform Visualization */}
      <div className="space-y-2">
        <h4 className="text-sm font-semibold text-gray-300 text-center">Waveform</h4>
        <div className="flex items-center justify-center h-16 space-x-1">
          {waveformBars.map((amplitude, index) => (
            <motion.div
              key={`waveform-${index}`}
              className="waveform-bar w-1 min-h-[4px] rounded-full"
              style={{
                height: `${Math.max(10, amplitude * 100)}%`,
              }}
              animate={{
                height: `${Math.max(10, amplitude * 100)}%`,
                opacity: [0.6, 1, 0.6],
              }}
              transition={{
                height: { duration: 0.1 },
                opacity: { duration: 1, repeat: Infinity },
              }}
            />
          ))}
        </div>
      </div>

      {/* Frequency Spectrum */}
      <div className="space-y-2">
        <h4 className="text-sm font-semibold text-gray-300 text-center">Frequency Spectrum</h4>
        <div className="flex items-end justify-center h-20 space-x-0.5">
          {spectrumBars.map((bar, index) => (
            <motion.div
              key={`spectrum-${index}`}
              className="bg-gradient-to-t from-primary-600 to-secondary-400 rounded-sm"
              style={{
                width: '2px',
                height: `${bar.height}%`,
              }}
              animate={{
                height: `${bar.height}%`,
                opacity: bar.amplitude > 0.1 ? 1 : 0.3,
              }}
              transition={{
                height: { duration: 0.15 },
                opacity: { duration: 0.2 },
              }}
            />
          ))}
        </div>
      </div>

      {/* Peak Indicators */}
      {data.peaks.length > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-semibold text-gray-300 text-center">
            Detected Peaks ({data.peaks.length})
          </h4>
          <div className="relative h-12 bg-dark-800/50 rounded-lg overflow-hidden">
            {data.peaks.slice(0, 10).map((peak, index) => (
              <motion.div
                key={`peak-${index}`}
                className="constellation-dot"
                style={{
                  left: `${(peak.frequency / 8000) * 100}%`, // Normalize to 8kHz
                  top: `${50 - peak.magnitude * 30}%`, // Center vertically with magnitude
                }}
                initial={{ scale: 0, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0, opacity: 0 }}
                transition={{ delay: index * 0.1 }}
              />
            ))}
          </div>
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 text-center">
        <div className="space-y-1">
          <p className="text-2xl font-bold gradient-text">
            {data.amplitudes.filter(a => a > 0.1).length}
          </p>
          <p className="text-xs text-gray-400">Active Bins</p>
        </div>
        <div className="space-y-1">
          <p className="text-2xl font-bold gradient-text">
            {data.peaks.length}
          </p>
          <p className="text-xs text-gray-400">Peaks</p>
        </div>
        <div className="space-y-1">
          <p className="text-2xl font-bold gradient-text">
            {Math.round(Math.max(...data.amplitudes) * 100)}%
          </p>
          <p className="text-xs text-gray-400">Max Level</p>
        </div>
      </div>
    </div>
  );
};

export default AudioVisualizer;
