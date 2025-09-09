import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Search, Music, Trash2, Plus, Filter, Clock, Hash, User, Album } from 'lucide-react';
import toast from 'react-hot-toast';
import { useSongs } from '../hooks';
import { Song } from '../types';
import { formatDuration, debounce } from '../utils';
import SongUploadModal from './SongUploadModal';

const SongLibrary: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedGenre, setSelectedGenre] = useState<string>('');
  const [showUploadModal, setShowUploadModal] = useState(false);
  const [sortBy, setSortBy] = useState<'title' | 'artist' | 'created_at'>('created_at');
  
  const { data: songs, loading, error, fetchSongs, deleteSong } = useSongs();

  // Debounced search
  const debouncedSearch = debounce((query: string) => {
    fetchSongs({ query: query || undefined, indexed_only: true });
  }, 300);

  useEffect(() => {
    fetchSongs({ indexed_only: true });
  }, [fetchSongs]);

  useEffect(() => {
    debouncedSearch(searchQuery);
  }, [searchQuery, debouncedSearch]);

  const handleDeleteSong = async (songId: string, title: string) => {
    if (window.confirm(`Are you sure you want to delete "${title}"?`)) {
      try {
        await deleteSong(songId);
        toast.success('Song deleted successfully');
      } catch (error) {
        toast.error('Failed to delete song');
      }
    }
  };

  const getUniqueGenres = () => {
    if (!songs) return [];
    const genres = songs
      .map(song => song.genre)
      .filter((genre): genre is string => Boolean(genre))
      .filter((genre, index, arr) => arr.indexOf(genre) === index);
    return genres.sort();
  };

  const filteredAndSortedSongs = () => {
    if (!songs) return [];
    
    let filtered = songs;
    
    if (selectedGenre) {
      filtered = filtered.filter(song => song.genre === selectedGenre);
    }
    
    return filtered.sort((a, b) => {
      switch (sortBy) {
        case 'title':
          return a.title.localeCompare(b.title);
        case 'artist':
          return a.artist.localeCompare(b.artist);
        case 'created_at':
          return new Date(b.created_at).getTime() - new Date(a.created_at).getTime();
        default:
          return 0;
      }
    });
  };

  const genres = getUniqueGenres();
  const displayedSongs = filteredAndSortedSongs();

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col md:flex-row md:items-center md:justify-between space-y-4 md:space-y-0"
      >
        <div>
          <h2 className="text-3xl font-bold gradient-text mb-2">Song Library</h2>
          <p className="text-gray-400">
            {songs ? `${songs.length} songs indexed` : 'Loading...'}
          </p>
        </div>
        
        <motion.button
          onClick={() => setShowUploadModal(true)}
          className="btn-primary flex items-center space-x-2"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Plus size={20} />
          <span>Add Song</span>
        </motion.button>
      </motion.div>

      {/* Search and Filters */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="card space-y-4"
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Search */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
            <input
              type="text"
              placeholder="Search songs or artists..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="input-field pl-10 w-full"
            />
          </div>

          {/* Genre Filter */}
          <div className="relative">
            <Filter className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
            <select
              value={selectedGenre}
              onChange={(e) => setSelectedGenre(e.target.value)}
              className="input-field pl-10 w-full appearance-none"
            >
              <option value="">All Genres</option>
              {genres.map(genre => (
                <option key={genre} value={genre}>{genre}</option>
              ))}
            </select>
          </div>

          {/* Sort */}
          <div className="relative">
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="input-field w-full appearance-none"
            >
              <option value="created_at">Sort by Date</option>
              <option value="title">Sort by Title</option>
              <option value="artist">Sort by Artist</option>
            </select>
          </div>
        </div>
      </motion.div>

      {/* Songs Grid */}
      <AnimatePresence mode="wait">
        {loading ? (
          <motion.div
            key="loading"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="flex justify-center items-center py-12"
          >
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
              className="w-8 h-8 border-2 border-primary-500 border-t-transparent rounded-full"
            />
          </motion.div>
        ) : error ? (
          <motion.div
            key="error"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="card text-center py-12"
          >
            <p className="text-red-400 mb-2">Failed to load songs</p>
            <p className="text-gray-400 text-sm">{error}</p>
          </motion.div>
        ) : displayedSongs.length === 0 ? (
          <motion.div
            key="empty"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="card text-center py-12"
          >
            <Music size={48} className="text-gray-400 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-300 mb-2">No Songs Found</h3>
            <p className="text-gray-400 mb-4">
              {searchQuery || selectedGenre 
                ? 'Try adjusting your search or filters'
                : 'Start by adding some songs to your library'
              }
            </p>
            <motion.button
              onClick={() => setShowUploadModal(true)}
              className="btn-secondary"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              Add Your First Song
            </motion.button>
          </motion.div>
        ) : (
          <motion.div
            key="songs"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
          >
            {displayedSongs.map((song, index) => (
              <SongCard
                key={song.id}
                song={song}
                index={index}
                onDelete={() => handleDeleteSong(song.id, song.title)}
              />
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Upload Modal */}
      <SongUploadModal
        isOpen={showUploadModal}
        onClose={() => setShowUploadModal(false)}
        onSuccess={() => {
          setShowUploadModal(false);
          fetchSongs({ indexed_only: true });
        }}
      />
    </div>
  );
};

interface SongCardProps {
  song: Song;
  index: number;
  onDelete: () => void;
}

const SongCard: React.FC<SongCardProps> = ({ song, index, onDelete }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="card group hover:scale-105 transition-all duration-300"
      whileHover={{ y: -5 }}
    >
      <div className="space-y-4">
        {/* Song Header */}
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-white truncate text-lg">{song.title}</h3>
            <p className="text-gray-400 truncate">{song.artist}</p>
            {song.album && (
              <p className="text-gray-500 truncate text-sm">{song.album}</p>
            )}
          </div>
          
          <motion.button
            onClick={onDelete}
            className="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-400 transition-all duration-200 p-1"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            <Trash2 size={18} />
          </motion.button>
        </div>

        {/* Song Stats */}
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div className="flex items-center space-x-2 text-gray-400">
            <Hash size={14} />
            <span>{song.hash_count.toLocaleString()} hashes</span>
          </div>
          {song.duration && (
            <div className="flex items-center space-x-2 text-gray-400">
              <Clock size={14} />
              <span>{formatDuration(song.duration)}</span>
            </div>
          )}
        </div>

        {/* Genre and Year */}
        <div className="flex items-center justify-between text-xs">
          {song.genre && (
            <span className="px-2 py-1 bg-primary-500/20 text-primary-300 rounded-full">
              {song.genre}
            </span>
          )}
          {song.year && (
            <span className="text-gray-500">{song.year}</span>
          )}
        </div>

        {/* Status */}
        <div className="flex items-center justify-between pt-2 border-t border-gray-700">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-success-400 rounded-full" />
            <span className="text-xs text-gray-400">Indexed</span>
          </div>
          <span className="text-xs text-gray-500">
            {new Date(song.created_at).toLocaleDateString()}
          </span>
        </div>
      </div>
    </motion.div>
  );
};

export default SongLibrary;
