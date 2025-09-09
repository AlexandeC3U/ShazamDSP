import React from 'react';
import { motion } from 'framer-motion';
import { Music, Clock, Zap, TrendingUp, Hash, Timer } from 'lucide-react';
import { RecognitionResponse } from '../types';
import { formatConfidence, formatDuration, getConfidenceColor, getConfidenceGradient } from '../utils';

interface RecognitionResultProps {
  result: RecognitionResponse;
}

const RecognitionResult: React.FC<RecognitionResultProps> = ({ result }) => {
  const { success, match, processing_time, query_info } = result;

  if (!success || !match) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="card max-w-2xl mx-auto text-center"
      >
        <div className="space-y-4">
          <div className="w-16 h-16 bg-gray-600 rounded-2xl flex items-center justify-center mx-auto">
            <Music size={32} className="text-gray-400" />
          </div>
          <div>
            <h3 className="text-xl font-semibold text-gray-300 mb-2">No Match Found</h3>
            <p className="text-gray-400">
              The audio couldn't be matched to any song in our database.
            </p>
          </div>
          
          {/* Query Stats */}
          <div className="grid grid-cols-2 gap-4 pt-4 border-t border-gray-700">
            <div className="text-center">
              <p className="text-lg font-semibold text-gray-300">
                {formatDuration(query_info.duration)}
              </p>
              <p className="text-sm text-gray-500">Duration</p>
            </div>
            <div className="text-center">
              <p className="text-lg font-semibold text-gray-300">
                {(processing_time * 1000).toFixed(0)}ms
              </p>
              <p className="text-sm text-gray-500">Processing Time</p>
            </div>
          </div>
        </div>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Main Result Card */}
      <motion.div
        className="card max-w-2xl mx-auto"
        whileHover={{ scale: 1.02 }}
        transition={{ type: "spring", stiffness: 300 }}
      >
        <div className="space-y-6">
          {/* Success Header */}
          <div className="text-center">
            <motion.div
              className={`w-20 h-20 bg-gradient-to-br ${getConfidenceGradient(match.confidence)} rounded-2xl flex items-center justify-center mx-auto mb-4`}
              animate={{ scale: [1, 1.1, 1] }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              <Music size={40} className="text-white" />
            </motion.div>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.2 }}
            >
              <h3 className="text-2xl font-bold text-white mb-1">Match Found!</h3>
              <p className="text-gray-400">Song identified successfully</p>
            </motion.div>
          </div>

          {/* Song Information */}
          <motion.div
            className="space-y-4"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
          >
            <div className="text-center space-y-2">
              <h2 className="text-3xl font-bold gradient-text">{match.title}</h2>
              <p className="text-xl text-gray-300 font-semibold">{match.artist}</p>
            </div>

            {/* Confidence Badge */}
            <div className="flex justify-center">
              <motion.div
                className={`inline-flex items-center space-x-2 px-4 py-2 rounded-full bg-gradient-to-r ${getConfidenceGradient(match.confidence)} text-white font-semibold`}
                animate={{ scale: [1, 1.05, 1] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              >
                <TrendingUp size={16} />
                <span>{formatConfidence(match.confidence)} Confidence</span>
              </motion.div>
            </div>
          </motion.div>

          {/* Statistics Grid */}
          <motion.div
            className="grid grid-cols-2 md:grid-cols-4 gap-4"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <div className="text-center space-y-2 p-3 bg-white/5 rounded-xl">
              <div className="w-8 h-8 bg-primary-500/20 rounded-lg flex items-center justify-center mx-auto">
                <Hash size={16} className="text-primary-400" />
              </div>
              <p className="text-lg font-bold text-white">{match.matches}</p>
              <p className="text-xs text-gray-400">Hash Matches</p>
            </div>

            <div className="text-center space-y-2 p-3 bg-white/5 rounded-xl">
              <div className="w-8 h-8 bg-secondary-500/20 rounded-lg flex items-center justify-center mx-auto">
                <Clock size={16} className="text-secondary-400" />
              </div>
              <p className="text-lg font-bold text-white">{match.offset.toFixed(1)}s</p>
              <p className="text-xs text-gray-400">Song Offset</p>
            </div>

            <div className="text-center space-y-2 p-3 bg-white/5 rounded-xl">
              <div className="w-8 h-8 bg-success-500/20 rounded-lg flex items-center justify-center mx-auto">
                <Zap size={16} className="text-success-400" />
              </div>
              <p className="text-lg font-bold text-white">{query_info.hash_count}</p>
              <p className="text-xs text-gray-400">Query Hashes</p>
            </div>

            <div className="text-center space-y-2 p-3 bg-white/5 rounded-xl">
              <div className="w-8 h-8 bg-yellow-500/20 rounded-lg flex items-center justify-center mx-auto">
                <Timer size={16} className="text-yellow-400" />
              </div>
              <p className="text-lg font-bold text-white">{(processing_time * 1000).toFixed(0)}ms</p>
              <p className="text-xs text-gray-400">Processing</p>
            </div>
          </motion.div>
        </div>
      </motion.div>

      {/* Technical Details */}
      <motion.div
        className="card max-w-2xl mx-auto"
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
      >
        <h4 className="text-lg font-semibold text-white mb-4 flex items-center space-x-2">
          <Zap size={20} />
          <span>Technical Details</span>
        </h4>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">Query Duration:</span>
              <span className="text-white font-semibold">
                {formatDuration(query_info.duration)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Sample Rate:</span>
              <span className="text-white font-semibold">
                {query_info.sample_rate.toLocaleString()} Hz
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">File Size:</span>
              <span className="text-white font-semibold">
                {(query_info.file_size / 1024).toFixed(1)} KB
              </span>
            </div>
          </div>
          
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">Match Ratio:</span>
              <span className="text-white font-semibold">
                {((match.matches / query_info.hash_count) * 100).toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Song ID:</span>
              <span className="text-white font-mono text-xs">
                {match.song_id.substring(0, 8)}...
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Processing Speed:</span>
              <span className="text-white font-semibold">
                {(query_info.hash_count / processing_time).toFixed(0)} hashes/s
              </span>
            </div>
          </div>
        </div>

        {/* Progress Bar for Confidence */}
        <div className="mt-4 space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-gray-400">Confidence Level</span>
            <span className={`font-semibold ${getConfidenceColor(match.confidence)}`}>
              {formatConfidence(match.confidence)}
            </span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <motion.div
              className={`h-2 rounded-full bg-gradient-to-r ${getConfidenceGradient(match.confidence)}`}
              initial={{ width: 0 }}
              animate={{ width: `${match.confidence * 100}%` }}
              transition={{ duration: 1, delay: 0.6 }}
            />
          </div>
        </div>
      </motion.div>
    </motion.div>
  );
};

export default RecognitionResult;
