import React from 'react';
import { motion } from 'framer-motion';
import { Heart, Code, Music, Github, ExternalLink } from 'lucide-react';

const Footer: React.FC = () => {
  return (
    <motion.footer
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ delay: 1 }}
      className="relative z-20 py-8 mt-16"
    >
      <div className="container mx-auto px-4">
        {/* Divider */}
        <motion.div
          initial={{ scaleX: 0 }}
          animate={{ scaleX: 1 }}
          transition={{ delay: 1.2, duration: 0.8 }}
          className="h-px bg-gradient-to-r from-transparent via-primary-500/30 to-transparent mb-8"
        />

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Brand Section */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 1.3 }}
            className="space-y-4"
          >
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-lg flex items-center justify-center">
                <Music className="w-4 h-4 text-white" />
              </div>
              <h3 className="text-lg font-bold gradient-text">Shazam Clone</h3>
            </div>
            <p className="text-gray-400 text-sm">
              Advanced music recognition system built with modern web technologies 
              and state-of-the-art audio fingerprinting algorithms.
            </p>
          </motion.div>

          {/* Technology Stack */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 1.4 }}
            className="space-y-4"
          >
            <h4 className="text-md font-semibold text-white flex items-center space-x-2">
              <Code size={16} />
              <span>Technology Stack</span>
            </h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-400">Frontend:</span>
                <span className="text-white">React + TypeScript</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Backend:</span>
                <span className="text-white">Python + FastAPI</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Database:</span>
                <span className="text-white">Redis + PostgreSQL</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">DSP:</span>
                <span className="text-white">NumPy + SciPy</span>
              </div>
            </div>
          </motion.div>

          {/* Links & Info */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 1.5 }}
            className="space-y-4"
          >
            <h4 className="text-md font-semibold text-white">Links</h4>
            <div className="space-y-2">
              <motion.a
                href="https://github.com"
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center space-x-2 text-gray-400 hover:text-primary-400 transition-colors text-sm"
                whileHover={{ x: 5 }}
              >
                <Github size={16} />
                <span>Source Code</span>
                <ExternalLink size={12} />
              </motion.a>
              
              <motion.a
                href="/docs"
                className="flex items-center space-x-2 text-gray-400 hover:text-primary-400 transition-colors text-sm"
                whileHover={{ x: 5 }}
              >
                <Code size={16} />
                <span>API Documentation</span>
              </motion.a>
              
              <div className="pt-2">
                <p className="text-xs text-gray-500">
                  Built with audio fingerprinting based on<br />
                  spectral peak analysis and constellation mapping
                </p>
              </div>
            </div>
          </motion.div>
        </div>

        {/* Bottom Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.6 }}
          className="mt-8 pt-6 border-t border-gray-800 flex flex-col md:flex-row items-center justify-between space-y-4 md:space-y-0"
        >
          <div className="flex items-center space-x-2 text-sm text-gray-400">
            <span>Made with</span>
            <motion.div
              animate={{ scale: [1, 1.2, 1] }}
              transition={{ duration: 1.5, repeat: Infinity }}
            >
              <Heart size={14} className="text-red-400" fill="currentColor" />
            </motion.div>
            <span>for music lovers</span>
          </div>

          <div className="flex items-center space-x-6 text-xs text-gray-500">
            <span>© 2024 Shazam Clone</span>
            <span>•</span>
            <span>Educational Project</span>
            <span>•</span>
            <motion.div
              className="flex items-center space-x-1"
              whileHover={{ scale: 1.05 }}
            >
              <div className="w-2 h-2 bg-success-400 rounded-full animate-pulse" />
              <span>System Online</span>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </motion.footer>
  );
};

export default Footer;
