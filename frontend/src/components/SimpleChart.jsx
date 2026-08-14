import React from 'react';

const SimpleChart = ({ title, data, type = 'bar' }) => {
  const maxValue = Math.max(...data.map(d => d.value), 1);

  if (type === 'pie') {
    const total = data.reduce((sum, d) => sum + d.value, 0);
    let currentAngle = 0;

    return (
      <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold text-white mb-6">{title}</h3>
        <div className="flex items-center justify-center">
          <svg width="200" height="200" viewBox="0 0 200 200">
            {data.map((item, index) => {
              const sliceAngle = (item.value / total) * 360;
              const startAngle = currentAngle;
              const endAngle = currentAngle + sliceAngle;
              const colors = ['#0066cc', '#00d4ff', '#10b981', '#f59e0b'];
              const color = colors[index % colors.length];

              const x1 = 100 + 80 * Math.cos((startAngle * Math.PI) / 180);
              const y1 = 100 + 80 * Math.sin((startAngle * Math.PI) / 180);
              const x2 = 100 + 80 * Math.cos((endAngle * Math.PI) / 180);
              const y2 = 100 + 80 * Math.sin((endAngle * Math.PI) / 180);

              const largeArc = sliceAngle > 180 ? 1 : 0;
              const pathData = `M 100 100 L ${x1} ${y1} A 80 80 0 ${largeArc} 1 ${x2} ${y2} Z`;

              currentAngle = endAngle;

              return <path key={index} d={pathData} fill={color} stroke="#1a1a1a" strokeWidth="2" />;
            })}
          </svg>
        </div>
        <div className="mt-6 space-y-2">
          {data.map((item, index) => {
            const colors = ['bg-primary', 'bg-secondary', 'bg-green-500', 'bg-yellow-500'];
            return (
              <div key={index} className="flex items-center gap-2">
                <div className={`w-3 h-3 rounded-full ${colors[index % colors.length]}`}></div>
                <span className="text-gray-400 text-sm">
                  {item.label}: {item.value}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // Bar chart
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
      <h3 className="text-lg font-bold text-white mb-6">{title}</h3>
      <div className="space-y-4">
        {data.map((item, index) => (
          <div key={index}>
            <div className="flex justify-between mb-2">
              <span className="text-gray-400 text-sm">{item.label}</span>
              <span className="text-white font-semibold">{item.value}</span>
            </div>
            <div className="w-full bg-gray-800 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-primary to-secondary h-2 rounded-full transition-all duration-500"
                style={{ width: `${(item.value / maxValue) * 100}%` }}
              ></div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default SimpleChart;
