import { useState, useCallback, useRef, useEffect } from 'react';
import { AudioRecorder, AudioProcessor } from '../utils/audio';
import { RecordingState, AudioVisualizationData } from '../types';

export const useAudioRecorder = () => {
  const [recordingState, setRecordingState] = useState<RecordingState>({
    isRecording: false,
    isProcessing: false,
    duration: 0,
  });

  const [visualizationData, setVisualizationData] = useState<AudioVisualizationData>({
    frequencies: [],
    amplitudes: [],
    peaks: [],
  });

  const recorderRef = useRef<AudioRecorder | null>(null);
  const processorRef = useRef<AudioProcessor | null>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const animationRef = useRef<number | null>(null);

  const startRecording = useCallback(async () => {
    try {
      setRecordingState(prev => ({ ...prev, isProcessing: true, error: undefined }));

      // Initialize recorder and processor
      recorderRef.current = new AudioRecorder();
      processorRef.current = new AudioProcessor();

      // Start recording
      const stream = await recorderRef.current.startRecording();
      
      // Setup audio analysis
      await processorRef.current.setupAnalyzer(stream);

      // Start duration timer
      const startTime = Date.now();
      intervalRef.current = setInterval(() => {
        const duration = (Date.now() - startTime) / 1000;
        setRecordingState(prev => ({ ...prev, duration }));
      }, 100);

      // Start visualization updates
      const updateVisualization = () => {
        if (processorRef.current) {
          const data = processorRef.current.getVisualizationData();
          setVisualizationData(data);
        }
        animationRef.current = requestAnimationFrame(updateVisualization);
      };
      updateVisualization();

      setRecordingState(prev => ({
        ...prev,
        isRecording: true,
        isProcessing: false,
      }));
    } catch (error) {
      console.error('Failed to start recording:', error);
      setRecordingState(prev => ({
        ...prev,
        isRecording: false,
        isProcessing: false,
        error: error instanceof Error ? error.message : 'Failed to start recording',
      }));
    }
  }, []);

  const stopRecording = useCallback(async (): Promise<Blob | null> => {
    try {
      setRecordingState(prev => ({ ...prev, isProcessing: true }));

      // Stop timers and animation
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
        animationRef.current = null;
      }

      // Stop recording
      let audioBlob: Blob | null = null;
      if (recorderRef.current) {
        audioBlob = await recorderRef.current.stopRecording();
      }

      // Cleanup
      processorRef.current?.cleanup();
      recorderRef.current = null;
      processorRef.current = null;

      setRecordingState({
        isRecording: false,
        isProcessing: false,
        audioBlob: audioBlob || undefined,
        duration: 0,
      });

      // Clear visualization
      setVisualizationData({
        frequencies: [],
        amplitudes: [],
        peaks: [],
      });

      return audioBlob;
    } catch (error) {
      console.error('Failed to stop recording:', error);
      setRecordingState(prev => ({
        ...prev,
        isRecording: false,
        isProcessing: false,
        error: error instanceof Error ? error.message : 'Failed to stop recording',
      }));
      return null;
    }
  }, []);

  const cleanup = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }
    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }
    processorRef.current?.cleanup();
    recorderRef.current?.cleanup();
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return cleanup;
  }, [cleanup]);

  return {
    recordingState,
    visualizationData,
    startRecording,
    stopRecording,
    cleanup,
  };
};
