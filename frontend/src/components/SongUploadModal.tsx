import React, { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDropzone } from 'react-dropzone';
import { X, Upload, Music, Zap, CheckCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import { useIndexing } from '../hooks';
import { formatFileSize } from '../utils';

interface SongUploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

const SongUploadModal: React.FC<SongUploadModalProps> = ({ isOpen, onClose, onSuccess }) => {
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [metadata, setMetadata] = useState({
    title: '',
    artist: '',
    album: '',
    genre: '',
    year: '',
  });

  const { data: indexingResult, loading: indexing, indexSong } = useIndexing();

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      setAudioFile(file);
      // Try to extract metadata from filename
      const filename = file.name.replace(/\.[^/.]+$/, ''); // Remove extension
      if (filename.includes(' - ')) {
        const [artist, title] = filename.split(' - ', 2);
        setMetadata(prev => ({
          ...prev,
          artist: artist.trim(),
          title: title.trim(),
        }));
      } else {
        setMetadata(prev => ({
          ...prev,
          title: filename,
        }));
      }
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

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!audioFile) {
      toast.error('Please select an audio file');
      return;
    }

    if (!metadata.title || !metadata.artist) {
      toast.error('Please provide title and artist');
      return;
    }

    try {
      const result = await indexSong(audioFile, {
        title: metadata.title,
        artist: metadata.artist,
        album: metadata.album || undefined,
        genre: metadata.genre || undefined,
        year: metadata.year ? parseInt(metadata.year) : undefined,
      });

      if (result.success) {
        toast.success(`Successfully indexed: ${metadata.artist} - ${metadata.title}`);
        onSuccess();
        resetForm();
      }
    } catch (error) {
      toast.error('Failed to index song');
    }
  };

  const resetForm = () => {
    setAudioFile(null);
    setMetadata({
      title: '',
      artist: '',
      album: '',
      genre: '',
      year: '',
    });
  };

  const handleClose = () => {
    if (!indexing) {
      resetForm();
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50"
        onClick={handleClose}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="glass-dark rounded-2xl p-6 w-full max-w-2xl max-h-[90vh] overflow-y-auto"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-xl flex items-center justify-center">
                <Upload size={20} className="text-white" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-white">Add New Song</h2>
                <p className="text-gray-400 text-sm">Upload and index a song</p>
              </div>
            </div>
            
            <motion.button
              onClick={handleClose}
              disabled={indexing}
              className="text-gray-400 hover:text-white transition-colors disabled:opacity-50"
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
            >
              <X size={24} />
            </motion.button>
          </div>

          {/* Success State */}
          {indexingResult?.success && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-center py-8 space-y-4"
            >
              <motion.div
                className="w-16 h-16 bg-success-500 rounded-2xl flex items-center justify-center mx-auto"
                animate={{ scale: [1, 1.1, 1] }}
                transition={{ duration: 2, repeat: Infinity }}
              >
                <CheckCircle size={32} className="text-white" />
              </motion.div>
              <div>
                <h3 className="text-xl font-semibold text-white mb-2">Song Indexed Successfully!</h3>
                <p className="text-gray-400 mb-4">{indexingResult.message}</p>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div className="text-center">
                    <p className="text-2xl font-bold gradient-text">{indexingResult.hash_count}</p>
                    <p className="text-gray-400">Hashes Generated</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold gradient-text">
                      {(indexingResult.processing_time * 1000).toFixed(0)}ms
                    </p>
                    <p className="text-gray-400">Processing Time</p>
                  </div>
                </div>
              </div>
              <motion.button
                onClick={handleClose}
                className="btn-primary"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                Done
              </motion.button>
            </motion.div>
          )}

          {/* Upload Form */}
          {!indexingResult?.success && (
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* File Upload */}
              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-3">
                  Audio File
                </label>
                
                {!audioFile ? (
                  <motion.div
                    className="relative"
                    whileHover={{ scale: 1.02 }}
                  >
                    <div
                      {...getRootProps()}
                      className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300 ${
                        isDragActive
                          ? 'border-primary-400 bg-primary-500/10'
                          : 'border-gray-600 hover:border-primary-500 hover:bg-white/5'
                      }`}
                    >
                    <input {...getInputProps()} />
                    <motion.div
                      className="w-12 h-12 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-xl flex items-center justify-center mx-auto mb-4"
                      animate={{ y: [0, -5, 0] }}
                      transition={{ duration: 2, repeat: Infinity }}
                    >
                      <Upload size={24} className="text-white" />
                    </motion.div>
                    <p className="text-white font-semibold mb-2">
                      {isDragActive ? 'Drop your file here' : 'Upload Audio File'}
                    </p>
                    <p className="text-gray-400 text-sm">
                      MP3, WAV, FLAC, OGG (max 30MB)
                    </p>
                    </div>
                  </motion.div>
                ) : (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="flex items-center space-x-4 p-4 bg-white/5 rounded-xl"
                  >
                    <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-lg flex items-center justify-center">
                      <Music size={20} className="text-white" />
                    </div>
                    <div className="flex-1">
                      <p className="font-semibold text-white">{audioFile.name}</p>
                      <p className="text-sm text-gray-400">
                        {formatFileSize(audioFile.size)} • {audioFile.type}
                      </p>
                    </div>
                    <motion.button
                      type="button"
                      onClick={() => setAudioFile(null)}
                      className="text-gray-400 hover:text-red-400 transition-colors"
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.9 }}
                    >
                      <X size={20} />
                    </motion.button>
                  </motion.div>
                )}
              </div>

              {/* Metadata Fields */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-300 mb-2">
                    Title *
                  </label>
                  <input
                    type="text"
                    value={metadata.title}
                    onChange={(e) => setMetadata(prev => ({ ...prev, title: e.target.value }))}
                    className="input-field w-full"
                    placeholder="Song title"
                    required
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-semibold text-gray-300 mb-2">
                    Artist *
                  </label>
                  <input
                    type="text"
                    value={metadata.artist}
                    onChange={(e) => setMetadata(prev => ({ ...prev, artist: e.target.value }))}
                    className="input-field w-full"
                    placeholder="Artist name"
                    required
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-semibold text-gray-300 mb-2">
                    Album
                  </label>
                  <input
                    type="text"
                    value={metadata.album}
                    onChange={(e) => setMetadata(prev => ({ ...prev, album: e.target.value }))}
                    className="input-field w-full"
                    placeholder="Album name"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-semibold text-gray-300 mb-2">
                    Genre
                  </label>
                  <input
                    type="text"
                    value={metadata.genre}
                    onChange={(e) => setMetadata(prev => ({ ...prev, genre: e.target.value }))}
                    className="input-field w-full"
                    placeholder="Genre"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-semibold text-gray-300 mb-2">
                    Year
                  </label>
                  <input
                    type="number"
                    value={metadata.year}
                    onChange={(e) => setMetadata(prev => ({ ...prev, year: e.target.value }))}
                    className="input-field w-full"
                    placeholder="Release year"
                    min="1900"
                    max={new Date().getFullYear()}
                  />
                </div>
              </div>

              {/* Actions */}
              <div className="flex space-x-4 pt-4">
                <motion.button
                  type="button"
                  onClick={handleClose}
                  disabled={indexing}
                  className="btn-secondary flex-1 disabled:opacity-50"
                  whileHover={{ scale: indexing ? 1 : 1.05 }}
                  whileTap={{ scale: indexing ? 1 : 0.95 }}
                >
                  Cancel
                </motion.button>
                
                <motion.button
                  type="submit"
                  disabled={!audioFile || !metadata.title || !metadata.artist || indexing}
                  className="btn-primary flex-1 flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
                  whileHover={{ scale: indexing ? 1 : 1.05 }}
                  whileTap={{ scale: indexing ? 1 : 0.95 }}
                >
                  {indexing ? (
                    <>
                      <motion.div
                        animate={{ rotate: 360 }}
                        transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                      >
                        <Zap size={20} />
                      </motion.div>
                      <span>Indexing...</span>
                    </>
                  ) : (
                    <>
                      <Upload size={20} />
                      <span>Index Song</span>
                    </>
                  )}
                </motion.button>
              </div>
            </form>
          )}
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
};

export default SongUploadModal;
