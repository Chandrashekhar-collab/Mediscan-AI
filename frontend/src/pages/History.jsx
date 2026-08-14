import React, { useState, useEffect } from 'react';
import { Download, FileText, Filter, Search } from 'lucide-react';
import Header from '../components/Header';
import Toast from '../components/Toast';
import api from '../utils/api';
import { generatePDF, exportAsCSV } from '../utils/pdfExport';
import { useAuth } from '../hooks/useAuth';

const History = () => {
  const [predictions, setPredictions] = useState([]);
  const [filteredPredictions, setFilteredPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [toast, setToast] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');
  const [sortBy, setSortBy] = useState('date');
  const { user } = useAuth();

  useEffect(() => {
    fetchHistory();
  }, []);

  useEffect(() => {
    filterAndSort();
  }, [predictions, searchTerm, filterType, sortBy]);

  const fetchHistory = async () => {
    try {
      setLoading(true);
      const response = await api.get('/history');
      setPredictions(response.data);
    } catch (error) {
      setToast({
        message: 'Failed to load history',
        type: 'error',
      });
    } finally {
      setLoading(false);
    }
  };

  const filterAndSort = () => {
    let filtered = [...predictions];

    // Filter by type (modality)
    if (filterType !== 'all') {
      filtered = filtered.filter(p => p.modality === filterType);
    }

    // Search
    if (searchTerm) {
      filtered = filtered.filter(p =>
        p.filename.toLowerCase().includes(searchTerm.toLowerCase()) || 
        p.prediction.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    // Sort
    if (sortBy === 'date') {
      filtered.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
    } else if (sortBy === 'confidence') {
      filtered.sort((a, b) => b.confidence_score - a.confidence_score);
    }

    setFilteredPredictions(filtered);
  };

  const handleExportPDF = () => {
    if (filteredPredictions.length === 0) {
      setToast({ message: 'No predictions to export', type: 'warning' });
      return;
    }
    generatePDF(filteredPredictions, user?.email);
    setToast({ message: 'Report exported as image', type: 'success' });
  };

  const handleExportCSV = () => {
    if (filteredPredictions.length === 0) {
      setToast({ message: 'No predictions to export', type: 'warning' });
      return;
    }
    exportAsCSV(filteredPredictions, user?.email);
    setToast({ message: 'Data exported as CSV', type: 'success' });
  };

  const uniqueModalities = Array.from(new Set(predictions.map(p => p.modality).filter(Boolean)));

  return (
    <div className="min-h-screen bg-dark">
      <Header />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Page Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white">Prediction History</h1>
          <p className="text-gray-400 mt-2">View and manage all your AI predictions across different modalities</p>
        </div>

        {/* Controls */}
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 mb-8">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
            {/* Search */}
            <div className="relative">
              <Search size={18} className="absolute left-3 top-3 text-gray-500" />
              <input
                type="text"
                placeholder="Search filename or result..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg pl-10 pr-4 py-2 text-white placeholder-gray-500 focus:outline-none focus:border-secondary"
              />
            </div>

            {/* Filter by Modality */}
            <div className="flex items-center gap-2">
              <Filter size={18} className="text-gray-500" />
              <select
                value={filterType}
                onChange={(e) => setFilterType(e.target.value)}
                className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-secondary"
              >
                <option value="all">All Modalities</option>
                {uniqueModalities.map((mod, idx) => (
                  <option key={idx} value={mod}>{mod}</option>
                ))}
              </select>
            </div>

            {/* Sort By */}
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-secondary"
            >
              <option value="date">Sort by Date (Newest)</option>
              <option value="confidence">Sort by Confidence</option>
            </select>

            {/* Export Button */}
            <div className="flex gap-2">
              <button
                onClick={handleExportPDF}
                className="flex-1 flex items-center justify-center gap-2 bg-primary hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors"
              >
                <FileText size={18} />
                <span className="hidden sm:inline">Report</span>
              </button>
              <button
                onClick={handleExportCSV}
                className="flex-1 flex items-center justify-center gap-2 bg-secondary hover:bg-cyan-600 text-white px-4 py-2 rounded-lg transition-colors"
              >
                <Download size={18} />
                <span className="hidden sm:inline">CSV</span>
              </button>
            </div>
          </div>

          {/* Results Count */}
          <p className="text-gray-400 text-sm">
            Showing {filteredPredictions.length} of {predictions.length} predictions
          </p>
        </div>

        {/* Table */}
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin-slow">
              <div className="w-12 h-12 border-4 border-secondary border-t-primary rounded-full"></div>
            </div>
          </div>
        ) : filteredPredictions.length > 0 ? (
          <div className="bg-gray-900 border border-gray-800 rounded-lg overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-800 border-b border-gray-700">
                    <th className="text-left py-4 px-6 text-gray-300 font-semibold">
                      Modality
                    </th>
                    <th className="text-left py-4 px-6 text-gray-300 font-semibold">
                      Filename
                    </th>
                    <th className="text-left py-4 px-6 text-gray-300 font-semibold">
                      Prediction
                    </th>
                    <th className="text-left py-4 px-6 text-gray-300 font-semibold">
                      Confidence
                    </th>
                    <th className="text-left py-4 px-6 text-gray-300 font-semibold">
                      Model
                    </th>
                    <th className="text-left py-4 px-6 text-gray-300 font-semibold">
                      Date
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {filteredPredictions.map((pred, idx) => (
                    <tr
                      key={idx}
                      className="border-b border-gray-800 hover:bg-gray-800/50 transition-colors"
                    >
                      <td className="py-4 px-6 text-white font-medium">
                        {pred.modality || 'Chest X-ray'}
                      </td>
                      <td className="py-4 px-6 text-white truncate max-w-xs">
                        {pred.filename}
                      </td>
                      <td className="py-4 px-6">
                        <span
                          className={`inline-block px-3 py-1 rounded-full text-xs font-semibold ${
                            pred.prediction.toLowerCase().includes('normal')
                              ? 'bg-green-500/20 text-green-400'
                              : 'bg-red-500/20 text-red-400'
                          }`}
                        >
                          {pred.prediction}
                        </span>
                      </td>
                      <td className="py-4 px-6">
                        <div className="flex items-center gap-2">
                          <div className="w-16 bg-gray-800 rounded-full h-2">
                            <div
                              className="bg-gradient-to-r from-primary to-secondary h-2 rounded-full"
                              style={{ width: `${pred.confidence_score * 100}%` }}
                            ></div>
                          </div>
                          <span className="text-white font-semibold min-w-12">
                            {(pred.confidence_score * 100).toFixed(1)}%
                          </span>
                        </div>
                      </td>
                      <td className="py-4 px-6 text-gray-400 text-xs">
                        {pred.model_name || 'Unknown'} {pred.model_version || ''}
                      </td>
                      <td className="py-4 px-6 text-gray-400">
                        {new Date(pred.created_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : (
          <div className="bg-gray-900 border border-gray-800 rounded-lg p-12 text-center">
            <p className="text-gray-400 text-lg">No predictions found</p>
            <p className="text-gray-500 text-sm mt-2">
              {searchTerm || filterType !== 'all'
                ? 'Try adjusting your filters'
                : 'Start by uploading an image on the dashboard'}
            </p>
          </div>
        )}
      </main>

      {/* Toast Notification */}
      {toast && (
        <div className="fixed bottom-4 right-4">
          <Toast
            message={toast.message}
            type={toast.type}
            onClose={() => setToast(null)}
          />
        </div>
      )}
    </div>
  );
};

export default History;
