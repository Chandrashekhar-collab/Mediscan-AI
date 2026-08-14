import React, { useState, useEffect } from 'react';
import { Activity, Heart, TrendingUp, Zap, Server } from 'lucide-react';
import Header from '../components/Header';
import StatCard from '../components/StatCard';
import ImageUpload from '../components/ImageUpload';
import SimpleChart from '../components/SimpleChart';
import Toast from '../components/Toast';
import api from '../utils/api';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      setLoading(true);
      const response = await api.get('/history/stats');
      setStats(response.data);
    } catch (error) {
      setToast({
        message: 'Failed to load statistics',
        type: 'error',
      });
    } finally {
      setLoading(false);
    }
  };

  const handlePredictionComplete = () => {
    fetchStats();
    setToast({
      message: 'Prediction saved successfully!',
      type: 'success',
    });
  };

  // Helper for pie chart data
  const getPieData = () => {
    if (!stats || !stats.modality_stats) return [];
    const dataMap = {};
    Object.values(stats.modality_stats).forEach(mStats => {
      Object.entries(mStats.predictions || {}).forEach(([pred, count]) => {
        dataMap[pred] = (dataMap[pred] || 0) + count;
      });
    });
    return Object.entries(dataMap).map(([label, value]) => ({ label, value }));
  };

  return (
    <div className="min-h-screen bg-dark">
      <Header />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Page Title */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white">Dashboard</h1>
          <p className="text-gray-400 mt-2">Multi-Modal Medical Imaging Analysis</p>
        </div>

        {/* Statistics Cards */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <StatCard
              title="Total Scans"
              value={stats.total_scans}
              icon={Activity}
              color="primary"
            />
            {Object.entries(stats.modality_stats || {}).map(([modality, mStats], mIdx) => (
              <React.Fragment key={mIdx}>
                {Object.entries(mStats.predictions || {}).map(([pred, count], pIdx) => (
                  <StatCard
                    key={`${mIdx}-${pIdx}`}
                    title={`${modality} - ${pred}`}
                    value={count}
                    icon={pred.toLowerCase().includes('normal') ? TrendingUp : Heart}
                    color={pred.toLowerCase().includes('normal') ? "green" : "red"}
                  />
                ))}
              </React.Fragment>
            ))}
            <StatCard
              title="Avg Confidence"
              value={`${stats.average_confidence}%`}
              icon={Zap}
              color="secondary"
            />
          </div>
        )}

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Image Upload Section */}
          <div className="lg:col-span-2">
            <ImageUpload onPredictionComplete={handlePredictionComplete} />
          </div>

          {/* Analytics Section */}
          <div className="space-y-6">
            {stats && (
              <>
                <SimpleChart
                  title="Case Distribution"
                  type="pie"
                  data={getPieData()}
                />

                <SimpleChart
                  title="Recent Activity"
                  type="bar"
                  data={stats.recent_activity.slice(0, 3).map((item, idx) => ({
                    label: `Scan ${idx + 1}`,
                    value: Math.round(item.confidence_score),
                  }))}
                />
              </>
            )}
          </div>
        </div>

        {/* Recent Predictions */}
        {stats && stats.recent_activity.length > 0 && (
          <div className="mt-8 bg-gray-900 border border-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-bold text-white mb-4">
              AI Analysis Disclaimer
            </h2>
            <div className="bg-orange-500/10 border border-orange-500/20 rounded-lg p-4 mb-8">
              <p className="text-orange-400 font-semibold mb-2">
                ⚠️ For Educational & Research Use Only
              </p>
              <p className="text-gray-300 text-sm">
                MediScan AI is a technical demonstration. These models have passed technical smoke tests (model loaded) but are <strong>not clinically validated</strong>. Any predictions or confidence scores generated are strictly for research and must never substitute professional medical diagnosis.
              </p>
            </div>
            
            <h2 className="text-xl font-bold text-white mb-4">Recent Predictions</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-800">
                    <th className="text-left py-3 px-4 text-gray-400 font-medium">
                      Modality
                    </th>
                    <th className="text-left py-3 px-4 text-gray-400 font-medium">
                      Filename
                    </th>
                    <th className="text-left py-3 px-4 text-gray-400 font-medium">
                      Prediction
                    </th>
                    <th className="text-left py-3 px-4 text-gray-400 font-medium">
                      Confidence
                    </th>
                    <th className="text-left py-3 px-4 text-gray-400 font-medium">
                      Model
                    </th>
                    <th className="text-left py-3 px-4 text-gray-400 font-medium">
                      Date
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {stats.recent_activity.map((item, idx) => (
                    <tr key={idx} className="border-b border-gray-800 hover:bg-gray-800/50">
                      <td className="py-3 px-4 text-white font-medium">{item.modality}</td>
                      <td className="py-3 px-4 text-white truncate max-w-[150px]">{item.filename}</td>
                      <td className="py-3 px-4">
                        <span
                          className={`px-3 py-1 rounded-full text-xs font-semibold ${
                            item.prediction.toLowerCase().includes('normal')
                              ? 'bg-green-500/20 text-green-400'
                              : 'bg-red-500/20 text-red-400'
                          }`}
                        >
                          {item.prediction}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-white">{item.confidence_score}%</td>
                      <td className="py-3 px-4 text-gray-400 text-xs">
                        {item.model_name} {item.model_version}
                      </td>
                      <td className="py-3 px-4 text-gray-400">
                        {new Date(item.created_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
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

export default Dashboard;
