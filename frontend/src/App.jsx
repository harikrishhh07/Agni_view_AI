import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Header,
  Footer,
  VideoFeed,
  StatusIndicator,
  AlertPanel,
  SystemStats,
  ControlPanel,
} from './components/Dashboard';
import { ImageUploader } from './components/ImageUploader';
import { useWebSocket } from './hooks/useWebSocket';
import { useVideoStream } from './hooks/useVideoStream';
import { playAlarmSound } from './utils/audio';
import { getAlertReport } from './utils/api';
import './styles/global.css';

/**
 * Main Application Component
 */
export default function App() {
  const API_BASE_URL = 'http://localhost:8000';
  const WS_URL = 'ws://localhost:8000/ws';

  // State management
  const [stats, setStats] = useState({
    fire_detected: false,
    confidence: 0,
    detection_rate: 0,
    frames_processed: 0,
    active_connections: 0,
    total_alerts: 0,
  });
  const [alerts, setAlerts] = useState([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [cameraSource, setCameraSource] = useState('webcam');
  const [loading, setLoading] = useState(false);
  const [streamError, setStreamError] = useState('');
  const [alertReport, setAlertReport] = useState(null);
  const [reportLoading, setReportLoading] = useState(false);

  // Hooks
  const ws = useWebSocket(WS_URL);
  const videoStreamUrl = `${API_BASE_URL}/video`;

  // Reference for alarm sound
  const alarmRef = useRef(null);

  // Handle WebSocket messages
  useEffect(() => {
    if (!ws) return;

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);

      if (message.type === 'status') {
        setStats((prev) => ({ ...prev, ...message }));
        if (message.stream_error) {
          setStreamError(message.stream_error);
          setIsStreaming(false);
          setLoading(false);
        }
      } else if (message.type === 'fire_alert') {
        setAlerts((prev) => [...prev, message.data]);
        // Play alarm sound
        playAlarmSound();
      } else if (message.type === 'alerts') {
        setAlerts(message.data);
      } else if (message.type === 'stream_started') {
        setStreamError('');
        setIsStreaming(true);
        setLoading(false);
      } else if (message.type === 'stream_stopped') {
        setIsStreaming(false);
        setLoading(false);
      } else if (message.type === 'stream_error') {
        setStreamError(message.message || 'Failed to start webcam stream');
        setIsStreaming(false);
        setLoading(false);
      } else if (message.type === 'connected') {
        console.log('Connected to server:', message.message);
        requestStats();
      }
    };
  }, [ws]);

  // Request stats periodically
  useEffect(() => {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;

    const interval = setInterval(() => {
      ws.send(
        JSON.stringify({
          action: 'get_status',
        })
      );
    }, 1000);

    return () => clearInterval(interval);
  }, [ws]);

  // Request stats
  const requestStats = () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(
        JSON.stringify({
          action: 'get_status',
        })
      );
      ws.send(
        JSON.stringify({
          action: 'get_alerts',
          limit: 10,
        })
      );
    }
  };

  // Start stream
  const handleStartStream = () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      setLoading(true);
      setStreamError('');
      ws.send(
        JSON.stringify({
          action: 'start_stream',
          camera_source: cameraSource,
        })
      );
    }
  };

  // Stop stream
  const handleStopStream = () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      setIsStreaming(false);
      setLoading(false);
      ws.send(
        JSON.stringify({
          action: 'stop_stream',
        })
      );
    }
  };

  // Clear alerts
  const handleClearAlerts = () => {
    setAlerts([]);
    setAlertReport(null);
    if (ws && ws.readyState === WebSocket.OPEN) {
      fetch(`${API_BASE_URL}/alerts/clear`, {
        method: 'POST',
      }).catch(console.error);
    }
  };

  const handleGenerateAlertReport = async () => {
    setReportLoading(true);
    try {
      const report = await getAlertReport();
      setAlertReport(report);
    } catch (error) {
      console.error('Failed to generate alert report', error);
    } finally {
      setReportLoading(false);
    }
  };

  // Change camera source
  const handleChangeCameraSource = (source) => {
    setCameraSource(source);
    console.log('Camera source changed to:', source);
  };

  // Fallback REST polling keeps key dashboard stats accurate even if WebSocket
  // status messages are delayed.
  useEffect(() => {
    const pollStatus = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/status`);
        if (!response.ok) return;
        const payload = await response.json();
        setStats((prev) => ({ ...prev, ...payload }));

        if (payload.stream_error) {
          setStreamError(payload.stream_error);
          setIsStreaming(false);
          setLoading(false);
        }
      } catch (error) {
        // Keep dashboard usable during transient network failures.
      }
    };

    pollStatus();
    const interval = setInterval(pollStatus, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-fire flex flex-col text-white">
      {/* Header */}
      <Header />

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
          {/* Status Row */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5 }}
            className="space-y-3"
          >
            <StatusIndicator
              fireDetected={stats.fire_detected}
              confidence={stats.confidence}
            />

            {streamError && (
              <div className="px-4 py-3 rounded-lg border border-red-500 bg-red-500 bg-opacity-15 text-red-300 text-sm">
                Webcam Error: {streamError}
              </div>
            )}
          </motion.div>

          {/* Main Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Video Feed Section */}
            <motion.div
              className="lg:col-span-2 space-y-4"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1, duration: 0.5 }}
            >
              <h2 className="text-xl font-bold text-fire-red flex items-center gap-2">
                📹 Live Video Feed
              </h2>
              <VideoFeed
                videoSource={isStreaming ? videoStreamUrl : null}
                loading={loading}
              />

              {/* Control Panel */}
              <ControlPanel
                isStreaming={isStreaming}
                onStartStream={handleStartStream}
                onStopStream={handleStopStream}
                cameraSource={cameraSource}
                onChangeCameraSource={handleChangeCameraSource}
              />
            </motion.div>

            {/* Right Sidebar */}
            <motion.div
              className="space-y-4"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2, duration: 0.5 }}
            >
              {/* Alert Panel */}
              <div>
                <h2 className="text-xl font-bold text-fire-red mb-4">
                  🚨 Alert History
                </h2>
                <AlertPanel
                  alerts={alerts}
                  onClear={handleClearAlerts}
                  onGenerateReport={handleGenerateAlertReport}
                  report={alertReport}
                  reportLoading={reportLoading}
                />
              </div>
            </motion.div>
          </div>

          {/* Stats Grid */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.5 }}
          >
            <h2 className="text-xl font-bold text-fire-red mb-4 flex items-center gap-2">
              📊 System Statistics
            </h2>
            <SystemStats stats={stats} />
          </motion.div>

          {/* Image Uploader Section */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.35, duration: 0.5 }}
          >
            <ImageUploader />
          </motion.div>

          {/* Info Section */}
          <motion.div
            className="bg-gradient-fire-subtle border border-fire-red border-opacity-20 rounded-lg p-6 backdrop-blur-md"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4, duration: 0.5 }}
          >
            <h3 className="text-lg font-bold text-fire-yellow mb-3">
              ℹ️ System Information
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-300">
              <div>
                <p className="text-fire-red font-semibold mb-2">
                  🤖 AI Model
                </p>
                <p className="text-gray-400">
                  YOLOv8 (Nano) - Real-time Fire Detection
                </p>
              </div>
              <div>
                <p className="text-fire-red font-semibold mb-2">
                  ⚡ Performance
                </p>
                <p className="text-gray-400">
                  ~30 FPS on CPU, optimized for edge devices
                </p>
              </div>
              <div>
                <p className="text-fire-red font-semibold mb-2">
                  🔍 Detection Classes
                </p>
                <p className="text-gray-400">Fire, Smoke</p>
              </div>
              <div>
                <p className="text-fire-red font-semibold mb-2">
                  🌍 Coverage
                </p>
                <p className="text-gray-400">
                  Real-time forest fire detection and alerting
                </p>
              </div>
            </div>
          </motion.div>
        </div>
      </main>

      {/* Footer */}
      <Footer />

      {/* Audio element for alarm */}
      <audio ref={alarmRef} />
    </div>
  );
}
