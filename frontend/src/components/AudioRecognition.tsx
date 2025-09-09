import React, { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDropzone } from 'react-dropzone';
import { Mic, Upload, Play, Pause, Volume2, Music, Clock, Zap } from 'lucide-react';
import toast from 'react-hot-toast';
import { useAudioRecorder, useRecognition } from '../hooks';
import { formatDuration, formatFileSize, formatConfidence, getConfidenceColor, getConfidenceGradient } from '../utils';
import AudioVisualizer from './AudioVisualizer';
import RecognitionResult from './RecognitionResult';

const AudioRecognition: React.FC = () => {
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [recognitionMode, setRecognitionMode] = useState<'record' | 'upload'>('record');
  
  const { recordingState, visualizationData, startRecording, stopRecording } = useAudioRecorder();
  const { data: recognitionResult, loading: recognizing, recognize } = useRecognition();

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      setAudioFile(file);
      toast.success(`File loaded: ${file.name}`);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'audio/*': ['.mp3', '.wav', '.flac', '.ogg', '.m4a'],
    },
    maxFiles: 1,
    maxSize: 30 * 1024 * 1024, // 30MB
  });

  const handleStartRecording = async () => {
    try {
      await startRecording();
      toast.success('Recording started');
    } catch (error) {
      toast.error('Failed to start recording');
    }
  };

  const handleStopRecording = async () => {
    try {
      const audioBlob = await stopRecording();
      if (audioBlob) {
        const file = new File([audioBlob], 'recording.webm', { type: 'audio/webm' });
        setAudioFile(file);
        toast.success('Recording completed');
      }
    } catch (error) {
      toast.error('Failed to stop recording');
    }
  };

  const handleRecognize = async () => {
    if (!audioFile) {
      toast.error('Please provide an audio file');
      return;
    }

    try {
      const result = await recognize(audioFile);
      if (result.success && result.match) {
        toast.success(`Match found: ${result.match.artist} - ${result.match.title}`);
      } else {
        toast.error('No matches found');
      }
    } catch (error) {
      toast.error('Recognition failed');
    }
  };

  return (
    <div className="space-y-8">
      {/* Mode Selection */}
      <motion.div
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="flex justify-center"
      >
        <div className="glass rounded-2xl p-2 flex space-x-2">
          <motion.button
            onClick={() => setRecognitionMode('record')}
            className={`flex items-center space-x-2 px-6 py-3 rounded-xl font-semibold transition-all duration-300 ${
              recognitionMode === 'record'
                ? 'bg-gradient-to-r from-primary-500 to-secondary-500 text-white'
                : 'text-gray-300 hover:text-white hover:bg-white/10'
            }`}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Mic size={20} />
            <span>Record</span>
          </motion.button>
          <motion.button
            onClick={() => setRecognitionMode('upload')}
            className={`flex items-center space-x-2 px-6 py-3 rounded-xl font-semibold transition-all duration-300 ${
              recognitionMode === 'upload'
                ? 'bg-gradient-to-r from-primary-500 to-secondary-500 text-white'
                : 'text-gray-300 hover:text-white hover:bg-white/10'
            }`}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Upload size={20} />
            <span>Upload</span>
          </motion.button>
        </div>
      </motion.div>

      {/* Recording Mode */}
      <AnimatePresence mode="wait">
        {recognitionMode === 'record' && (
          <motion.div
            key="record"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            className="space-y-6"
          >
            {/* Recording Control */}
            <div className="flex justify-center">
              <motion.div
                className="card max-w-md w-full text-center"
                whileHover={{ scale: 1.02 }}
              >
                <div className="space-y-6">
                  {/* Recording Button */}
                  <div className="flex justify-center">
                    <motion.button
                      onClick={recordingState.isRecording ? handleStopRecording : handleStartRecording}
                      disabled={recordingState.isProcessing}
                      className={`relative w-24 h-24 rounded-full flex items-center justify-center text-white font-bold transition-all duration-300 ${
                        recordingState.isRecording
                          ? 'bg-red-500 hover:bg-red-600 listening-animation'
                          : 'bg-gradient-to-r from-primary-500 to-secondary-500 hover:from-primary-600 hover:to-secondary-600'
                      } disabled:opacity-50 disabled:cursor-not-allowed`}
                      whileHover={{ scale: recordingState.isProcessing ? 1 : 1.1 }}
                      whileTap={{ scale: recordingState.isProcessing ? 1 : 0.95 }}
                    >
                      {recordingState.isProcessing ? (
                        <motion.div
                          animate={{ rotate: 360 }}
                          transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                        >
                          <Volume2 size={32} />
                        </motion.div>
                      ) : recordingState.isRecording ? (
                        <Pause size={32} />
                      ) : (
                        <Mic size={32} />
                      )}
                    </motion.button>
                  </div>

                  {/* Recording Status */}
                  <div className="space-y-2">
                    <p className="text-lg font-semibold">
                      {recordingState.isRecording ? 'Recording...' : 'Ready to Record'}
                    </p>
                    {recordingState.isRecording && (
                      <div className="flex items-center justify-center space-x-2 text-red-400">
                        <Clock size={16} />
                        <span className="font-mono text-lg">
                          {formatDuration(recordingState.duration)}
                        </span>
                      </div>
                    )}
                  </div>

                  {/* Audio Visualizer */}
                  {recordingState.isRecording && (
                    <AudioVisualizer data={visualizationData} />
                  )}
                </div>
              </motion.div>
            </div>
          </motion.div>
        )}

        {/* Upload Mode */}
        {recognitionMode === 'upload' && (
          <motion.div
            key="upload"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            {/* File Dropzone */}
            <motion.div
              className="relative"
              whileHover={{ scale: isDragActive ? 1.05 : 1.02 }}
            >
              <div
                {...getRootProps()}
                className={`card cursor-pointer transition-all duration-300 border-2 border-dashed ${
                  isDragActive
                    ? 'border-primary-400 bg-primary-500/10 scale-105'
                    : 'border-gray-600 hover:border-primary-500 hover:bg-white/5'
                }`}
              >
              <input {...getInputProps()} />
              <div className="text-center py-12">
                <motion.div
                  className="w-16 h-16 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-2xl flex items-center justify-center mx-auto mb-4"
                  animate={{ y: [0, -5, 0] }}
                  transition={{ duration: 2, repeat: Infinity }}
                >
                  <Upload size={32} className="text-white" />
                </motion.div>
                
                <h3 className="text-xl font-semibold mb-2">
                  {isDragActive ? 'Drop your audio file here' : 'Upload Audio File'}
                </h3>
                <p className="text-gray-400 mb-4">
                  Drag & drop or click to select an audio file
                </p>
                <p className="text-sm text-gray-500">
                  Supports MP3, WAV, FLAC, OGG (max 30MB)
                </p>
              </div>
              </div>
            </motion.div>

            {/* File Info */}
            {audioFile && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="card"
              >
                <div className="flex items-center space-x-4">
                  <div className="w-12 h-12 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-xl flex items-center justify-center">
                    <Music size={24} className="text-white" />
                  </div>
                  <div className="flex-1">
                    <h4 className="font-semibold text-white">{audioFile.name}</h4>
                    <p className="text-sm text-gray-400">
                      {formatFileSize(audioFile.size)} • {audioFile.type}
                    </p>
                  </div>
                  <motion.button
                    onClick={() => setAudioFile(null)}
                    className="text-gray-400 hover:text-red-400 transition-colors"
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                  >
                    ×
                  </motion.button>
                </div>
              </motion.div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Recognize Button */}
      {audioFile && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex justify-center"
        >
          <motion.button
            onClick={handleRecognize}
            disabled={recognizing}
            className="btn-primary btn-glow flex items-center space-x-3 text-lg px-8 py-4 disabled:opacity-50 disabled:cursor-not-allowed"
            whileHover={{ scale: recognizing ? 1 : 1.05 }}
            whileTap={{ scale: recognizing ? 1 : 0.95 }}
          >
            {recognizing ? (
              <>
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                >
                  <Zap size={24} />
                </motion.div>
                <span>Analyzing...</span>
              </>
            ) : (
              <>
                <Music size={24} />
                <span>Recognize Song</span>
              </>
            )}
          </motion.button>
        </motion.div>
      )}

      {/* Recognition Result */}
      {recognitionResult && (
        <RecognitionResult result={recognitionResult} />
      )}
    </div>
  );
};

export default AudioRecognition;
