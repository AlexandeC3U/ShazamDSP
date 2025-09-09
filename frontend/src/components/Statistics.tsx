import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Database, Hash, Music, TrendingUp, Server, Clock, Users, Zap } from 'lucide-react';
import { useStats } from '../hooks';

const Statistics: React.FC = () => {
  const { data: stats, loading, error, fetchStats } = useStats();

  useEffect(() => {
    fetchStats();
  }, [fetchStats]);

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
          className="w-8 h-8 border-2 border-primary-500 border-t-transparent rounded-full"
        />
      </div>
    );
  }

  if (error || !stats) {
    return (
      <div className="card text-center py-12">
        <p className="text-red-400 mb-2">Failed to load statistics</p>
        <p className="text-gray-400 text-sm">{error}</p>
        <motion.button
          onClick={fetchStats}
          className="btn-secondary mt-4"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          Retry
        </motion.button>
      </div>
    );
  }

  const { index_stats, database_stats, system_ready } = stats;

  // Prepare chart data
  const topArtistsData = database_stats.top_artists.slice(0, 10).map(([artist, count]) => ({
    artist: artist.length > 15 ? artist.substring(0, 15) + '...' : artist,
    songs: count,
  }));

  const systemHealthData = [
    { name: 'Ready', value: system_ready ? 1 : 0, color: '#22c55e' },
    { name: 'Not Ready', value: system_ready ? 0 : 1, color: '#ef4444' },
  ];

  const memoryData = [
    { name: 'Used', value: index_stats.memory_used_mb, color: '#3b82f6' },
    { name: 'Available', value: Math.max(0, 1024 - index_stats.memory_used_mb), color: '#6b7280' },
  ];

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center"
      >
        <h2 className="text-3xl font-bold gradient-text mb-2">System Statistics</h2>
        <p className="text-gray-400">Real-time insights into your music recognition system</p>
      </motion.div>

      {/* Key Metrics */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
      >
        <MetricCard
          icon={Music}
          title="Total Songs"
          value={database_stats.total_songs.toLocaleString()}
          subtitle={`${database_stats.indexed_songs} indexed`}
          color="from-primary-500 to-primary-600"
          delay={0}
        />
        
        <MetricCard
          icon={Hash}
          title="Total Hashes"
          value={database_stats.total_hashes.toLocaleString()}
          subtitle={`${index_stats.total_hashes.toLocaleString()} in index`}
          color="from-secondary-500 to-secondary-600"
          delay={0.1}
        />
        
        <MetricCard
          icon={Database}
          title="Memory Usage"
          value={`${index_stats.memory_used_mb.toFixed(1)} MB`}
          subtitle="Redis memory"
          color="from-blue-500 to-blue-600"
          delay={0.2}
        />
        
        <MetricCard
          icon={Server}
          title="System Status"
          value={system_ready ? "Ready" : "Not Ready"}
          subtitle="Recognition system"
          color={system_ready ? "from-success-500 to-success-600" : "from-red-500 to-red-600"}
          delay={0.3}
        />
      </motion.div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Top Artists Chart */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2 }}
          className="card"
        >
          <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
            <TrendingUp size={20} />
            <span>Top Artists</span>
          </h3>
          
          {topArtistsData.length > 0 ? (
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={topArtistsData} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis 
                    dataKey="artist" 
                    stroke="#9ca3af"
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis stroke="#9ca3af" />
                  <Tooltip 
                    contentStyle={{
                      backgroundColor: 'rgba(15, 23, 42, 0.9)',
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      borderRadius: '8px',
                      color: 'white',
                    }}
                  />
                  <Bar 
                    dataKey="songs" 
                    fill="url(#artistGradient)"
                    radius={[4, 4, 0, 0]}
                  />
                  <defs>
                    <linearGradient id="artistGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#3b82f6" />
                      <stop offset="100%" stopColor="#d946ef" />
                    </linearGradient>
                  </defs>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-80 flex items-center justify-center text-gray-400">
              <p>No data available</p>
            </div>
          )}
        </motion.div>

        {/* System Health and Memory */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
          className="space-y-8"
        >
          {/* System Health */}
          <div className="card">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
              <Zap size={20} />
              <span>System Health</span>
            </h3>
            
            <div className="h-40">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={systemHealthData}
                    cx="50%"
                    cy="50%"
                    innerRadius={40}
                    outerRadius={60}
                    dataKey="value"
                  >
                    {systemHealthData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
            
            <div className="text-center">
              <p className={`text-lg font-semibold ${system_ready ? 'text-success-400' : 'text-red-400'}`}>
                {system_ready ? '✓ System Operational' : '⚠ System Issues'}
              </p>
            </div>
          </div>

          {/* Memory Usage */}
          <div className="card">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
              <Database size={20} />
              <span>Memory Usage</span>
            </h3>
            
            <div className="h-40">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={memoryData}
                    cx="50%"
                    cy="50%"
                    innerRadius={40}
                    outerRadius={60}
                    dataKey="value"
                  >
                    {memoryData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip 
                    formatter={(value) => [`${Number(value).toFixed(1)} MB`, '']}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            
            <div className="text-center">
              <p className="text-lg font-semibold text-primary-400">
                {index_stats.memory_used_mb.toFixed(1)} MB Used
              </p>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Detailed Stats */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="card"
      >
        <h3 className="text-xl font-semibold text-white mb-6 flex items-center space-x-2">
          <Database size={20} />
          <span>Detailed Statistics</span>
        </h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatItem
            label="Total Songs"
            value={database_stats.total_songs.toLocaleString()}
            icon={Music}
          />
          <StatItem
            label="Indexed Songs"
            value={database_stats.indexed_songs.toLocaleString()}
            icon={Hash}
          />
          <StatItem
            label="Hash Index Size"
            value={index_stats.total_hashes.toLocaleString()}
            icon={Database}
          />
          <StatItem
            label="Memory Used"
            value={`${index_stats.memory_used_mb.toFixed(2)} MB`}
            icon={Server}
          />
        </div>

        {/* Additional Metrics */}
        <div className="mt-6 pt-6 border-t border-gray-700">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-sm">
            <div>
              <p className="text-gray-400 mb-2">Index Efficiency</p>
              <p className="text-white font-semibold">
                {database_stats.total_songs > 0 
                  ? (database_stats.total_hashes / database_stats.total_songs).toFixed(0)
                  : '0'
                } hashes/song
              </p>
            </div>
            
            <div>
              <p className="text-gray-400 mb-2">Indexing Progress</p>
              <div className="flex items-center space-x-2">
                <div className="flex-1 bg-gray-700 rounded-full h-2">
                  <div 
                    className="h-2 bg-gradient-to-r from-primary-500 to-secondary-500 rounded-full transition-all duration-500"
                    style={{ 
                      width: `${database_stats.total_songs > 0 
                        ? (database_stats.indexed_songs / database_stats.total_songs) * 100 
                        : 0}%` 
                    }}
                  />
                </div>
                <span className="text-white font-semibold">
                  {database_stats.total_songs > 0 
                    ? Math.round((database_stats.indexed_songs / database_stats.total_songs) * 100)
                    : 0}%
                </span>
              </div>
            </div>
            
            <div>
              <p className="text-gray-400 mb-2">System Status</p>
              <div className="flex items-center space-x-2">
                <div className={`w-2 h-2 rounded-full ${system_ready ? 'bg-success-400' : 'bg-red-400'}`} />
                <span className="text-white font-semibold">
                  {system_ready ? 'Operational' : 'Issues Detected'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

interface MetricCardProps {
  icon: React.ElementType;
  title: string;
  value: string;
  subtitle: string;
  color: string;
  delay: number;
}

const MetricCard: React.FC<MetricCardProps> = ({ icon: Icon, title, value, subtitle, color, delay }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay }}
      className="card group hover:scale-105 transition-all duration-300"
      whileHover={{ y: -5 }}
    >
      <div className="flex items-center space-x-4">
        <div className={`w-12 h-12 bg-gradient-to-br ${color} rounded-xl flex items-center justify-center`}>
          <Icon size={24} className="text-white" />
        </div>
        <div className="flex-1">
          <p className="text-gray-400 text-sm font-medium">{title}</p>
          <p className="text-2xl font-bold text-white">{value}</p>
          <p className="text-gray-500 text-xs">{subtitle}</p>
        </div>
      </div>
    </motion.div>
  );
};

interface StatItemProps {
  label: string;
  value: string;
  icon: React.ElementType;
}

const StatItem: React.FC<StatItemProps> = ({ label, value, icon: Icon }) => {
  return (
    <div className="flex items-center space-x-3">
      <div className="w-8 h-8 bg-primary-500/20 rounded-lg flex items-center justify-center">
        <Icon size={16} className="text-primary-400" />
      </div>
      <div>
        <p className="text-gray-400 text-sm">{label}</p>
        <p className="text-white font-semibold">{value}</p>
      </div>
    </div>
  );
};

export default Statistics;
