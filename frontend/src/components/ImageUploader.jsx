import React, { useState, useRef, useEffect } from 'react';
import { Upload, Camera, X, Flame, CheckCircle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';

/**
 * Image Uploader Component
 * Allows users to upload images or capture from webcam for fire detection
 */
export const ImageUploader = () => {
  const [selectedImage, setSelectedImage] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [detectionResult, setDetectionResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [cameraActive, setCameraActive] = useState(false);
  const [imageSource, setImageSource] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);
  
  const fileInputRef = useRef(null);
  const videoRef = useRef(null);
  const canvasRef = useRef(null);

  useEffect(() => {
    const fetchModelInfo = async () => {
      try {
        const res = await axios.get('http://localhost:8000/model-info');
        setModelInfo(res.data);
      } catch (err) {
        console.error('Failed to fetch model info:', err);
      }
    };

    fetchModelInfo();
  }, []);

  // Start webcam
  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'user' },
      });
      videoRef.current.srcObject = stream;
      setCameraActive(true);
      setError(null);
    } catch (err) {
      setError('Failed to access camera: ' + err.message);
      setCameraActive(false);
    }
  };

  // Stop webcam
  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      videoRef.current.srcObject.getTracks().forEach((track) => track.stop());
    }
    setCameraActive(false);
  };

  // Capture webcam snapshot
  const captureSnapshot = async () => {
    try {
      const context = canvasRef.current.getContext('2d');
      const video = videoRef.current;
      
      canvasRef.current.width = video.videoWidth;
      canvasRef.current.height = video.videoHeight;
      context.drawImage(video, 0, 0);
      
      const imageData = canvasRef.current.toDataURL('image/jpeg');
      setSelectedImage(imageData);
      setSelectedFile(null);
      setImageSource('webcam');
      stopCamera();
    } catch (err) {
      setError('Failed to capture snapshot: ' + err.message);
    }
  };

  // Handle file upload
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (event) => {
        setSelectedImage(event.target.result);
        setSelectedFile(file);
        setImageSource('upload');
        setDetectionResult(null);
        setError(null);
      };
      reader.readAsDataURL(file);
    }
  };

  // Detect fire in image
  const detectFire = async () => {
    if (!selectedImage) {
      setError('No image selected');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const endpoint = imageSource === 'upload' ? '/upload-image' : '/detect-image';
      
      if (imageSource === 'upload') {
        if (!selectedFile) {
          throw new Error('Please select an image file again');
        }

        // For file upload, send original file to backend
        const formData = new FormData();
        formData.append('file', selectedFile, selectedFile.name || `capture_${Date.now()}.jpg`);
        
        const result = await axios.post(`http://localhost:8000${endpoint}`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
        setDetectionResult(result.data);
      } else {
        // For webcam, use base64
        const result = await axios.post(
          `http://localhost:8000${endpoint}`,
          {
            image: selectedImage,
            source: 'webcam',
          }
        );
        setDetectionResult(result.data);
      }
    } catch (err) {
      setError(
        'Detection failed: ' + 
        (err.response?.data?.detail || err.message)
      );
    } finally {
      setLoading(false);
    }
  };

  // Clear results
  const clearResults = () => {
    setSelectedImage(null);
    setDetectionResult(null);
    setError(null);
    setImageSource(null);
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <motion.div
      className="bg-gradient-fire-subtle border border-fire-red border-opacity-30 rounded-lg p-6 backdrop-blur-md w-full"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <h2 className="text-2xl font-bold text-fire-red mb-6 flex items-center gap-2">
        <Flame size={24} />
        Fire Detection Analysis
      </h2>

      {modelInfo && (
        <div
          className={`mb-4 p-3 rounded-lg border text-sm ${
            modelInfo.ready_for_fire_detection
              ? 'bg-green-500 bg-opacity-15 border-green-500 text-green-300'
              : 'bg-yellow-500 bg-opacity-15 border-yellow-500 text-yellow-300'
          }`}
        >
          <p className="font-semibold">
            Model: {modelInfo.ready_for_fire_detection ? 'Ready' : 'Needs training'}
          </p>
          <p className="opacity-90">{modelInfo.message}</p>
          <p className="opacity-80 text-xs mt-1">
            Active model: {modelInfo.model_name}
          </p>
        </div>
      )}

      {!selectedImage ? (
        <div className="space-y-4">
          {/* Upload Section */}
          <div className="flex flex-col gap-4">
            <motion.button
              onClick={() => fileInputRef.current?.click()}
              className="w-full px-4 py-3 bg-fire-red bg-opacity-20 hover:bg-opacity-30 border-2 border-dashed border-fire-red rounded-lg transition flex items-center justify-center gap-2 text-fire-red font-semibold"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              <Upload size={20} />
              Upload Image
            </motion.button>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              className="hidden"
            />

            <div className="text-center text-gray-400 text-sm">or</div>

            {/* Webcam Section */}
            {!cameraActive ? (
              <motion.button
                onClick={startCamera}
                className="w-full px-4 py-3 bg-blue-600 bg-opacity-20 hover:bg-opacity-30 border-2 border-dashed border-blue-400 rounded-lg transition flex items-center justify-center gap-2 text-blue-400 font-semibold"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <Camera size={20} />
                Use Webcam
              </motion.button>
            ) : (
              <div className="space-y-3">
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  className="w-full rounded-lg bg-black aspect-video"
                />
                <div className="flex gap-2">
                  <motion.button
                    onClick={captureSnapshot}
                    className="flex-1 px-4 py-2 bg-green-600 hover:bg-green-700 rounded-lg transition text-white font-semibold"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    📸 Capture
                  </motion.button>
                  <motion.button
                    onClick={stopCamera}
                    className="flex-1 px-4 py-2 bg-gray-600 hover:bg-gray-700 rounded-lg transition text-white font-semibold"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    Cancel
                  </motion.button>
                </div>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Selected Image Preview */}
          <div className="space-y-3">
            <p className="text-sm text-gray-400">
              Source: {imageSource === 'webcam' ? '📷 Webcam' : '📁 Upload'}
            </p>
            <motion.img
              src={selectedImage}
              alt="Selected"
              className="w-full rounded-lg border border-fire-red"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
            />
          </div>

          {/* Detection Result */}
          <AnimatePresence>
            {detectionResult && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="space-y-4"
              >
                {/* Fire Status */}
                <div
                  className={`p-4 rounded-lg border-2 ${
                    detectionResult.fire_detected
                      ? 'border-fire-red bg-fire-red bg-opacity-10'
                      : 'border-green-500 bg-green-500 bg-opacity-10'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    {detectionResult.fire_detected ? (
                      <>
                        <Flame className="text-fire-red animate-pulse" size={24} />
                        <div>
                          <p className="font-bold text-fire-red">🔥 FIRE DETECTED</p>
                          <p className="text-sm text-gray-300">
                            Confidence: {(detectionResult.confidence * 100).toFixed(1)}%
                          </p>
                          <p className="text-xs text-gray-400">
                            Detection Rate: {detectionResult.fire_detected ? 'High' : 'Low'}
                          </p>
                        </div>
                      </>
                    ) : (
                      <>
                        <CheckCircle className="text-green-500" size={24} />
                        <div>
                          <p className="font-bold text-green-400">✅ No Fire</p>
                          <p className="text-sm text-gray-300">
                            Confidence: {(detectionResult.confidence * 100).toFixed(1)}%
                          </p>
                        </div>
                      </>
                    )}
                  </div>
                </div>

                {/* Detections List */}
                {detectionResult.detections?.length > 0 && (
                  <div className="bg-gray-800 bg-opacity-50 rounded-lg p-4">
                    <p className="font-semibold text-gray-200 mb-3">
                      Detections ({detectionResult.detections.length})
                    </p>
                    <div className="space-y-2">
                      {detectionResult.detections.map((det, idx) => (
                        <div
                          key={idx}
                          className="flex items-center gap-3 text-sm bg-gray-700 bg-opacity-30 p-2 rounded"
                        >
                          <span
                            className={`px-2 py-1 rounded font-semibold ${
                              det.class.toLowerCase() === 'fire'
                                ? 'bg-fire-red text-white'
                                : 'bg-fire-orange text-white'
                            }`}
                          >
                            {det.class}
                          </span>
                          <span className="text-gray-300">
                            {(det.confidence * 100).toFixed(1)}% confidence
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Annotated Image */}
                {detectionResult.annotated_image && (
                  <div className="space-y-2">
                    <p className="text-sm text-gray-400">Analysis Result</p>
                    <motion.img
                      src={`data:image/jpeg;base64,${detectionResult.annotated_image}`}
                      alt="Annotated detection"
                      className="w-full rounded-lg border border-fire-red"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                    />
                  </div>
                )}
              </motion.div>
            )}
          </AnimatePresence>

          {/* Action Buttons */}
          <div className="flex gap-3">
            <motion.button
              onClick={detectFire}
              disabled={loading}
              className="flex-1 px-4 py-3 bg-fire-red hover:bg-fire-red-dark disabled:opacity-50 rounded-lg transition text-white font-semibold flex items-center justify-center gap-2"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              {loading ? (
                <>
                  <motion.div
                    className="w-4 h-4 border-2 border-white border-t-transparent rounded-full"
                    animate={{ rotate: 360 }}
                    transition={{ duration: 1, repeat: Infinity }}
                  />
                  Analyzing...
                </>
              ) : (
                <>
                  <Flame size={18} />
                  Detect Fire
                </>
              )}
            </motion.button>
            <motion.button
              onClick={clearResults}
              className="flex-1 px-4 py-3 bg-gray-600 hover:bg-gray-700 rounded-lg transition text-white font-semibold"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              Clear
            </motion.button>
          </div>
        </div>
      )}

      {/* Error Message */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="mt-4 p-3 bg-red-500 bg-opacity-20 border border-red-500 rounded-lg text-red-400 text-sm flex items-start gap-2"
          >
            <X size={16} className="mt-0.5 flex-shrink-0" />
            <span>{error}</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Hidden canvas for webcam capture */}
      <canvas ref={canvasRef} className="hidden" />
    </motion.div>
  );
};
