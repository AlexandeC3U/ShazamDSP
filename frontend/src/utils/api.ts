import axios from 'axios';
import { RecognitionResponse, IndexingResponse, Song, SystemStats } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for audio processing
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export const apiService = {
  // Recognition
  async recognizeAudio(audioFile: File): Promise<RecognitionResponse> {
    const formData = new FormData();
    formData.append('file', audioFile);

    const response = await api.post<RecognitionResponse>('/recognize', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return response.data;
  },

  // Indexing
  async indexSong(
    audioFile: File,
    metadata: {
      title: string;
      artist: string;
      album?: string;
      genre?: string;
      year?: number;
    }
  ): Promise<IndexingResponse> {
    const formData = new FormData();
    formData.append('file', audioFile);
    formData.append('title', metadata.title);
    formData.append('artist', metadata.artist);
    
    if (metadata.album) formData.append('album', metadata.album);
    if (metadata.genre) formData.append('genre', metadata.genre);
    if (metadata.year) formData.append('year', metadata.year.toString());

    const response = await api.post<IndexingResponse>('/index', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return response.data;
  },

  // Song management
  async getSongs(params?: {
    query?: string;
    artist?: string;
    album?: string;
    genre?: string;
    indexed_only?: boolean;
    limit?: number;
    offset?: number;
  }): Promise<Song[]> {
    const response = await api.get<Song[]>('/songs', { params });
    return response.data;
  },

  async getSong(songId: string): Promise<Song> {
    const response = await api.get<Song>(`/songs/${songId}`);
    return response.data;
  },

  async deleteSong(songId: string): Promise<{ success: boolean; message: string }> {
    const response = await api.delete(`/songs/${songId}`);
    return response.data;
  },

  // Statistics
  async getStats(): Promise<SystemStats> {
    const response = await api.get<SystemStats>('/stats');
    return response.data;
  },

  // Health check
  async healthCheck(): Promise<{ status: string; system_ready: boolean }> {
    const response = await api.get('/health');
    return response.data;
  },

  // Admin operations
  async optimizeIndex(): Promise<{ success: boolean; message: string }> {
    const response = await api.post('/admin/optimize');
    return response.data;
  },

  async clearIndex(): Promise<{ success: boolean; message: string }> {
    const response = await api.post('/admin/clear');
    return response.data;
  },
};

export default api;
