import React from 'react';
import {
  AlertCircle,
  Flame,
  Eye,
  Zap,
  Activity,
  Clock,
  LayersIcon,
  AlertTriangle,
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

/**
 * Status Indicator Component
 * Shows fire detection status with animations
 */
export const StatusIndicator = ({ fireDetected, confidence }) => {
  return (
    <motion.div
      className="flex items-center gap-4"
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="relative">
        {fireDetected ? (
          <>
            {/* Outer glow circles */}
            <motion.div
              className="absolute inset-0 rounded-full bg-fire-red opacity-20"
              animate={{ scale: [1, 1.5, 1] }}
              transition={{ duration: 1.5, repeat: Infinity }}
            />
            <motion.div
              className="absolute inset-0 rounded-full bg-fire-red opacity-10"
              animate={{ scale: [1, 2, 1] }}
              transition={{ duration: 2, repeat: Infinity }}
            />

            {/* Main indicator */}
            <motion.div
              className="w-6 h-6 rounded-full bg-fire-red shadow-fire-glow-intense animate-blink-fire"
              animate={{ scale: [1, 1.2, 1] }}
              transition={{ duration: 0.5, repeat: Infinity }}
            />
          </>
        ) : (
          <motion.div
            className="w-6 h-6 rounded-full bg-green-500 shadow-lg"
            animate={{ opacity: [0.8, 1, 0.8] }}
            transition={{ duration: 2, repeat: Infinity }}
          />
        )}
      </div>

      <div>
        <p className="text-sm font-semibold text-gray-300">
          {fireDetected ? '🔥 FIRE ALERT' : '✅ Safe'}
        </p>
        <p className="text-xs text-gray-500">
          Confidence: {(confidence * 100).toFixed(1)}%
        </p>
      </div>
    </motion.div>
  );
};

/**
 * Live Video Feed Component
 */
export const VideoFeed = ({ videoSource, loading = false }) => {
  return (
    <motion.div
      className="relative w-full h-96 bg-black rounded-lg overflow-hidden border-2 border-fire-red shadow-fire-glow-lg"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ delay: 0.2, duration: 0.5 }}
    >
      {/* Glow effect overlay */}
      <div className="absolute inset-0 pointer-events-none border-2 border-fire-red rounded-lg shadow-inner" />

      {loading ? (
        <div className="w-full h-full flex items-center justify-center">
          <motion.div
            className="w-12 h-12 border-4 border-fire-red border-t-transparent rounded-full"
            animate={{ rotate: 360 }}
            transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
          />
        </div>
      ) : (
        <img
          src={videoSource}
          alt="Live Fire Detection Feed"
          className="w-full h-full object-cover"
          onLoad={() => console.log('Video feed loaded')}
        />
      )}

      {/* Corner indicators */}
      <motion.div
        className="absolute top-2 right-2 w-3 h-3 rounded-full bg-fire-red"
        animate={{ opacity: [1, 0.5, 1] }}
        transition={{ duration: 1, repeat: Infinity }}
      />
    </motion.div>
  );
};

/**
 * Alert Panel Component
 * Displays recent fire detection alerts
 */
export const AlertPanel = ({
  alerts = [],
  onClear,
  onGenerateReport,
  report,
  reportLoading = false,
}) => {
  return (
    <motion.div
      className="bg-gradient-fire-subtle border border-fire-red border-opacity-30 rounded-lg p-4 h-80 overflow-y-auto backdrop-blur-md"
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: 0.3, duration: 0.5 }}
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-bold text-fire-red flex items-center gap-2">
          <AlertTriangle size={20} />
          Alert History
        </h3>
        <div className="flex items-center gap-2">
          {onGenerateReport && (
            <motion.button
              onClick={onGenerateReport}
              className="px-3 py-1 text-xs bg-fire-yellow bg-opacity-20 text-fire-yellow rounded hover:bg-opacity-30 transition"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              {reportLoading ? 'Generating...' : 'Report'}
            </motion.button>
          )}

          {alerts.length > 0 && (
            <motion.button
              onClick={onClear}
              className="px-3 py-1 text-xs bg-fire-red bg-opacity-20 text-fire-red rounded hover:bg-opacity-30 transition"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              Clear
            </motion.button>
          )}
        </div>
      </div>

      <div className="space-y-2">
        <AnimatePresence>
          {alerts.length === 0 ? (
            <motion.p
              className="text-gray-500 text-sm text-center py-8"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
            >
              No alerts yet
            </motion.p>
          ) : (
            alerts.slice(-10).map((alert, idx, list) => (
              <motion.div
                key={idx}
                className="bg-fire-red bg-opacity-10 border-l-2 border-fire-red p-2 rounded text-xs text-gray-200"
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 10 }}
                transition={{ duration: 0.3 }}
              >
                <div className="flex justify-between items-start">
                  <span className="font-semibold text-fire-red">
                    🔥 Fire Detected
                  </span>
                  <span className="text-gray-500 text-xs">
                    {new Date(alert.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                <p className="text-gray-400 mt-1">
                  Confidence: {(alert.confidence * 100).toFixed(1)}%
                </p>
                <p className="text-gray-500">
                  Detections: {alert.detections_count}
                </p>
                {idx > 0 && (
                  <p className="text-gray-500">
                    Gap: {(
                      (new Date(alert.timestamp) - new Date(list[idx - 1].timestamp)) /
                      1000
                    ).toFixed(1)}s
                  </p>
                )}
              </motion.div>
            ))
          )}
        </AnimatePresence>
      </div>

      {report && (
        <div className="mt-4 p-3 rounded border border-fire-yellow border-opacity-40 bg-black bg-opacity-40 text-xs text-gray-300 space-y-1">
          <p className="text-fire-yellow font-semibold">Alert Report (Timing)</p>
          <p>Total Alerts: {report.total_alerts}</p>
          <p>
            Duration: {(report.monitoring_duration_seconds || 0).toFixed(1)}s
          </p>
          <p>
            Avg Interval: {(report.average_interval_seconds || 0).toFixed(2)}s
          </p>
          <p>
            Alerts/Min: {(report.alerts_per_minute || 0).toFixed(2)}
          </p>
          <p>
            Avg Confidence: {((report.average_confidence || 0) * 100).toFixed(1)}%
          </p>
          {Array.isArray(report.timeline) && report.timeline.length > 0 && (
            <p className="text-gray-500 pt-1">
              Last Alert: {new Date(report.timeline[report.timeline.length - 1].timestamp).toLocaleTimeString()}
            </p>
          )}
        </div>
      )}
    </motion.div>
  );
};

/**
 * System Stats Component
 * Displays real-time system statistics
 */
export const SystemStats = ({ stats }) => {
  const statItems = [
    {
      label: 'Frames Processed',
      value: stats?.frames_processed || 0,
      icon: Activity,
      color: 'text-fire-orange',
    },
    {
      label: 'Confidence',
      value: `${((stats?.confidence || 0) * 100).toFixed(1)}%`,
      icon: Zap,
      color: 'text-fire-yellow',
    },
    {
      label: 'Detection Rate',
      value: `${((stats?.detection_rate || 0) * 100).toFixed(1)}%`,
      icon: Flame,
      color: 'text-fire-red',
    },
    {
      label: 'Active Connections',
      value: stats?.active_connections || 0,
      icon: Eye,
      color: 'text-blue-400',
    },
    {
      label: 'Total Alerts',
      value: stats?.total_alerts || 0,
      icon: AlertCircle,
      color: 'text-fire-red',
    },
  ];

  return (
    <div className="grid grid-cols-2 gap-4">
      {statItems.map((stat, idx) => {
        const Icon = stat.icon;
        return (
          <motion.div
            key={idx}
            className="bg-gradient-fire-subtle border border-fire-red border-opacity-20 rounded-lg p-4 backdrop-blur-md"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 * idx, duration: 0.4 }}
            whileHover={{ 
              borderColor: 'rgba(255, 46, 46, 0.5)',
              boxShadow: '0 0 20px rgba(255, 46, 46, 0.3)'
            }}
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs text-gray-500 mb-1">{stat.label}</p>
                <p className={`text-2xl font-bold ${stat.color}`}>
                  {stat.value}
                </p>
              </div>
              <Icon className={`${stat.color} opacity-50`} size={24} />
            </div>
          </motion.div>
        );
      })}
    </div>
  );
};

/**
 * Control Panel Component
 */
export const ControlPanel = ({
  isStreaming,
  onStartStream,
  onStopStream,
  cameraSource = 'webcam',
  onChangeCameraSource,
}) => {
  return (
    <motion.div
      className="bg-gradient-fire-subtle border border-fire-red border-opacity-30 rounded-lg p-4 backdrop-blur-md"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.4, duration: 0.5 }}
    >
      <h3 className="text-lg font-bold text-fire-red mb-4 flex items-center gap-2">
        <LayersIcon size={20} />
        Controls
      </h3>

      <div className="space-y-3">
        {/* Stream Control */}
        <div className="flex gap-2">
          <motion.button
            onClick={onStartStream}
            disabled={isStreaming}
            className={`flex-1 py-2 rounded font-semibold transition ${
              isStreaming
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : 'bg-fire-red text-white hover:bg-opacity-80'
            }`}
            whileHover={!isStreaming ? { scale: 1.05 } : {}}
            whileTap={!isStreaming ? { scale: 0.95 } : {}}
          >
            Start Stream
          </motion.button>

          <motion.button
            onClick={onStopStream}
            disabled={!isStreaming}
            className={`flex-1 py-2 rounded font-semibold transition ${
              !isStreaming
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : 'bg-fire-red bg-opacity-50 text-white hover:bg-opacity-70'
            }`}
            whileHover={isStreaming ? { scale: 1.05 } : {}}
            whileTap={isStreaming ? { scale: 0.95 } : {}}
          >
            Stop Stream
          </motion.button>
        </div>

        {/* Camera Source Selection */}
        <div>
          <label className="block text-sm text-gray-400 mb-2">
            Camera Source
          </label>
          <select
            value={cameraSource}
            onChange={(e) => onChangeCameraSource(e.target.value)}
            className="w-full bg-black border border-fire-red border-opacity-30 rounded px-3 py-2 text-white text-sm focus:outline-none focus:border-fire-red focus:border-opacity-100 transition"
          >
            <option value="webcam">Webcam (0)</option>
            <option value="webcam1">Webcam (1)</option>
            <option value="webcam2">Webcam (2)</option>
          </select>
        </div>

        {/* Stream Status */}
        <motion.div
          className="p-3 bg-black bg-opacity-50 rounded border border-fire-red border-opacity-20"
          animate={{
            borderColor: isStreaming
              ? 'rgba(255, 46, 46, 0.6)'
              : 'rgba(255, 46, 46, 0.2)',
          }}
          transition={{ duration: 0.5 }}
        >
          <div className="flex items-center gap-2">
            <motion.div
              className={`w-2 h-2 rounded-full ${
                isStreaming ? 'bg-fire-red' : 'bg-gray-600'
              }`}
              animate={isStreaming ? { opacity: [1, 0.5, 1] } : {}}
              transition={{ duration: 1, repeat: Infinity }}
            />
            <span className="text-sm text-gray-300">
              {isStreaming ? 'Live Streaming' : 'Streaming Stopped'}
            </span>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
};

/**
 * Header Component
 */
export const Header = () => {
  return (
    <motion.header
      className="border-b border-fire-red border-opacity-30 py-4 backdrop-blur-md"
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="max-w-7xl mx-auto px-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <motion.div
            className="text-3xl"
            animate={{ rotate: [0, 5, -5, 0] }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            🔥
          </motion.div>
          <div>
            <h1 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-fire-red to-fire-orange animate-flicker">
              AGNIVIEW AI
            </h1>
            <p className="text-xs text-gray-500">
              Forest Fire Detection System
            </p>
          </div>
        </div>

        <motion.div
          className="text-right"
          animate={{ opacity: [0.7, 1, 0.7] }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <p className="text-xs text-fire-red font-semibold">
            REAL-TIME MONITORING
          </p>
          <p className="text-xs text-gray-500">
            {new Date().toLocaleTimeString()}
          </p>
        </motion.div>
      </div>
    </motion.header>
  );
};

/**
 * Footer Component
 */
export const Footer = () => {
  return (
    <motion.footer
      className="border-t border-fire-red border-opacity-30 py-4 backdrop-blur-md text-center"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ delay: 0.6, duration: 0.5 }}
    >
      <p className="text-xs text-gray-500">
        © 2024 Agniview AI - Advanced Fire Detection | Powered by YOLOv8
      </p>
    </motion.footer>
  );
};
