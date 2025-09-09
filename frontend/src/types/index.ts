export interface Song {
  id: string;
  title: string;
  artist: string;
  album?: string;
  genre?: string;
  year?: number;
  duration?: number;
  file_path?: string;
  file_size?: number;
  sample_rate?: number;
  bit_rate?: number;
  hash_count: number;
  created_at: string;
  updated_at: string;
  indexed: boolean;
  notes?: string;
}

export interface RecognitionMatch {
  song_id: string;
  title: string;
  artist: string;
  confidence: number;
  offset: number;
  matches: number;
}

export interface RecognitionResponse {
  success: boolean;
  match?: RecognitionMatch;
  processing_time: number;
  query_info: {
    duration: number;
    sample_rate: number;
    hash_count: number;
    file_size: number;
  };
}

export interface IndexingResponse {
  success: boolean;
  song_id: string;
  message: string;
  hash_count: number;
  processing_time: number;
}

export interface SystemStats {
  index_stats: {
    total_hashes: number;
    total_songs: number;
    memory_used_bytes: number;
    memory_used_mb: number;
  };
  database_stats: {
    total_songs: number;
    indexed_songs: number;
    total_hashes: number;
    top_artists: [string, number][];
  };
  system_ready: boolean;
}

export interface AudioVisualizationData {
  frequencies: number[];
  amplitudes: number[];
  peaks: Array<{
    time: number;
    frequency: number;
    magnitude: number;
  }>;
}

export interface RecordingState {
  isRecording: boolean;
  isProcessing: boolean;
  audioBlob?: Blob;
  duration: number;
  error?: string;
}

export interface UploadProgress {
  loaded: number;
  total: number;
  percentage: number;
}
