import React, { useState, useEffect } from 'react';
import { Upload, X, CheckCircle, AlertCircle } from 'lucide-react';
import api from '../utils/api';

const ImageUpload = ({ onPredictionComplete }) => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [imageType, setImageType] = useState('');
  const [models, setModels] = useState([]);

  useEffect(() => {
    fetchModels();
  }, []);

  const fetchModels = async () => {
    try {
      const res = await api.get('/predict/models');
      setModels(res.data);
    } catch (err) {
      console.error("Failed to fetch models", err);
    }
  };

  const handleFile = (selectedFile) => {
    if (!selectedFile.type.startsWith('image/')) {
      setError('Please select a valid image file');
      return;
    }

    setFile(selectedFile);
    setError(null);
    setResult(null);

    const reader = new FileReader();
    reader.onload = (e) => {
      setPreview(e.target.result);
    };
    reader.readAsDataURL(selectedFile);
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleInputChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const selectedModel = models.find(m => m.modality === imageType);

  const handleSubmit = async () => {
    if (!file) {
      setError('Please select an image first');
      return;
    }

    if (!imageType) {
      setError('Please select the image type expected by the model');
      return;
    }

    if (selectedModel && selectedModel.status !== 'configured') {
      setError(`${imageType} analysis is not currently available. Please configure a compatible trained model before using this feature.`);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('modality', imageType);

      const response = await api.post('/predict', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setResult(response.data);
      onPredictionComplete(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error processing image');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setPreview(null);
    setResult(null);
    setError(null);
  };

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-lg p-8">
      <h2 className="text-2xl font-bold text-white mb-6">AI Prediction</h2>

      {!preview ? (
        <div
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors cursor-pointer ${
            dragActive
              ? 'border-secondary bg-secondary/10'
              : 'border-gray-700 hover:border-gray-600'
          }`}
        >
          <Upload size={48} className="mx-auto text-secondary mb-4" />
          <p className="text-gray-300 mb-2">Drag and drop your medical image here</p>
          <p className="text-gray-500 text-sm mb-4">or</p>
          <label className="inline-block">
            <input
              type="file"
              accept="image/*"
              onChange={handleInputChange}
              className="hidden"
            />
            <span className="bg-gradient-to-r from-primary to-secondary text-white px-6 py-2 rounded-lg cursor-pointer hover:shadow-lg transition-all">
              Browse Files
            </span>
          </label>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Image Preview */}
          <div className="relative">
            <img
              src={preview}
              alt="Preview"
              className="w-full h-96 object-contain bg-black rounded-lg"
            />
            {!result && (
              <button
                onClick={handleReset}
                className="absolute top-2 right-2 bg-red-600 hover:bg-red-700 text-white p-2 rounded-full"
              >
                <X size={20} />
              </button>
            )}
          </div>

          {/* Result Display */}
          {result ? (
            <div className="space-y-4">
              <div className="bg-gradient-to-r from-green-500/20 to-emerald-500/20 border border-green-500/50 rounded-lg p-6">
                <div className="flex items-center gap-3 mb-4">
                  <CheckCircle size={24} className="text-green-500" />
                  <h3 className="text-xl font-bold text-white">{result.modality} Analysis</h3>
                </div>

                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div>
                    <p className="text-gray-400 text-sm">AI Prediction</p>
                    <p className="text-2xl font-bold text-white mt-1">
                      {result.prediction}
                    </p>
                    <div className="flex justify-between mb-1">
                      <span className="text-gray-400">Confidence</span>
                      <span className="text-white font-semibold">
                        {(result.confidence_score * 100).toFixed(1)}%
                      </span>
                    </div>
                  </div>
                </div>

                <div className="border-t border-green-500/30 pt-4 mt-2">
                  <p className="text-gray-400 text-sm">Model: <span className="text-white">{result.model_name} {result.model_version}</span></p>
                  <p className="text-gray-400 text-sm">Modality: <span className="text-white">{result.modality}</span></p>
                </div>

                {/* Confidence Bar */}
                <div className="mt-4">
                  <div className="w-full bg-gray-800 rounded-full h-2">
                    <div
                      className="bg-gradient-to-r from-primary to-secondary h-2 rounded-full transition-all duration-500"
                      style={{ width: `${result.confidence_score}%` }}
                    ></div>
                  </div>
                </div>
              </div>

              <button
                onClick={handleReset}
                className="w-full bg-gray-800 hover:bg-gray-700 text-white px-6 py-3 rounded-lg transition-colors"
              >
                Analyze Another Image
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              <div>
                <label className="block text-gray-300 text-sm font-medium mb-2">
                  Select the image type expected by the model:
                </label>
                <select
                  value={imageType}
                  onChange={(e) => setImageType(e.target.value)}
                  className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none"
                >
                  <option value="">-- Select Modality --</option>
                  {models.map(m => (
                    <option key={m.id} value={m.modality}>
                      {m.modality} {m.status !== 'configured' ? '(Not Available)' : ''}
                    </option>
                  ))}
                </select>
              </div>
              <button
                onClick={handleSubmit}
                disabled={loading || (selectedModel && selectedModel.status !== 'configured')}
                className="w-full bg-gradient-to-r from-primary to-secondary text-white px-6 py-3 rounded-lg hover:shadow-lg transition-all disabled:opacity-50 font-semibold disabled:from-gray-700 disabled:to-gray-600 disabled:cursor-not-allowed"
              >
                {loading ? 'Analyzing...' : 'Analyze Image'}
              </button>
            </div>
          )}
        </div>
      )}

      {/* Model Information & Disclaimer */}
      {selectedModel && (
        <div className="mt-8 bg-gray-800/50 rounded-lg p-6">
          <h3 className="text-lg font-bold text-white mb-2">Model Information</h3>
          <ul className="text-gray-400 text-sm space-y-1 mb-4">
            <li><strong className="text-gray-300">Model:</strong> {selectedModel.name} {selectedModel.version}</li>
            <li><strong className="text-gray-300">Supported Input:</strong> {selectedModel.supported_input}</li>
            <li><strong className="text-gray-300">Classes:</strong> {selectedModel.classes.join(', ')}</li>
            <li><strong className="text-gray-300">Purpose:</strong> {selectedModel.purpose}</li>
            <li><strong className="text-gray-300">Status:</strong> {selectedModel.status === 'configured' ? <span className="text-green-400">Available</span> : <span className="text-red-400">Not Configured</span>}</li>
          </ul>
        </div>
      )}
      
      <div className="mt-4 bg-yellow-500/10 border border-yellow-500/30 p-4 rounded-lg flex items-start gap-3">
        <AlertCircle size={20} className="text-yellow-500 shrink-0 mt-0.5" />
        <p className="text-yellow-200/80 text-sm">
          <strong>Disclaimer:</strong> AI-assisted classification only. This AI system is intended for educational and research purposes only and is not a substitute for professional medical diagnosis. The current model is strictly validated for its specific modality. It is not validated for other medical imaging modalities.
        </p>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mt-4 bg-red-500/20 border border-red-500/50 rounded-lg p-4 flex items-center gap-3">
          <AlertCircle size={20} className="text-red-500" />
          <p className="text-red-200">{error}</p>
        </div>
      )}
    </div>
  );
};

export default ImageUpload;
