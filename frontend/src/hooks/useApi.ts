import { useState, useCallback } from 'react';
import { apiService } from '../utils/api';
import { RecognitionResponse, IndexingResponse, Song, SystemStats } from '../types';

interface ApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

export const useRecognition = () => {
  const [state, setState] = useState<ApiState<RecognitionResponse>>({
    data: null,
    loading: false,
    error: null,
  });

  const recognize = useCallback(async (audioFile: File) => {
    setState({ data: null, loading: true, error: null });
    
    try {
      const response = await apiService.recognizeAudio(audioFile);
      setState({ data: response, loading: false, error: null });
      return response;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Recognition failed';
      setState({ data: null, loading: false, error: errorMessage });
      throw error;
    }
  }, []);

  return { ...state, recognize };
};

export const useIndexing = () => {
  const [state, setState] = useState<ApiState<IndexingResponse>>({
    data: null,
    loading: false,
    error: null,
  });

  const indexSong = useCallback(async (
    audioFile: File,
    metadata: {
      title: string;
      artist: string;
      album?: string;
      genre?: string;
      year?: number;
    }
  ) => {
    setState({ data: null, loading: true, error: null });
    
    try {
      const response = await apiService.indexSong(audioFile, metadata);
      setState({ data: response, loading: false, error: null });
      return response;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Indexing failed';
      setState({ data: null, loading: false, error: errorMessage });
      throw error;
    }
  }, []);

  return { ...state, indexSong };
};

export const useSongs = () => {
  const [state, setState] = useState<ApiState<Song[]>>({
    data: null,
    loading: false,
    error: null,
  });

  const fetchSongs = useCallback(async (params?: {
    query?: string;
    artist?: string;
    album?: string;
    genre?: string;
    indexed_only?: boolean;
    limit?: number;
    offset?: number;
  }) => {
    setState(prev => ({ ...prev, loading: true, error: null }));
    
    try {
      const songs = await apiService.getSongs(params);
      setState({ data: songs, loading: false, error: null });
      return songs;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to fetch songs';
      setState(prev => ({ ...prev, loading: false, error: errorMessage }));
      throw error;
    }
  }, []);

  const deleteSong = useCallback(async (songId: string) => {
    try {
      await apiService.deleteSong(songId);
      // Remove the deleted song from the current data
      setState(prev => ({
        ...prev,
        data: prev.data ? prev.data.filter(song => song.id !== songId) : null,
      }));
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to delete song';
      setState(prev => ({ ...prev, error: errorMessage }));
      throw error;
    }
  }, []);

  return { ...state, fetchSongs, deleteSong };
};

export const useStats = () => {
  const [state, setState] = useState<ApiState<SystemStats>>({
    data: null,
    loading: false,
    error: null,
  });

  const fetchStats = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true, error: null }));
    
    try {
      const stats = await apiService.getStats();
      setState({ data: stats, loading: false, error: null });
      return stats;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to fetch statistics';
      setState(prev => ({ ...prev, loading: false, error: errorMessage }));
      throw error;
    }
  }, []);

  return { ...state, fetchStats };
};

export const useHealthCheck = () => {
  const [state, setState] = useState<ApiState<{ status: string; system_ready: boolean }>>({
    data: null,
    loading: false,
    error: null,
  });

  const checkHealth = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true, error: null }));
    
    try {
      const health = await apiService.healthCheck();
      setState({ data: health, loading: false, error: null });
      return health;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Health check failed';
      setState({ data: null, loading: false, error: errorMessage });
      throw error;
    }
  }, []);

  return { ...state, checkHealth };
};
