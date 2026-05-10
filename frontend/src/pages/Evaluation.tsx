import React, { useState, useEffect } from 'react';
import { BarChart3, TrendingUp, AlertTriangle, Lightbulb, RefreshCw } from 'lucide-react';
import { api } from '../api';

export const Evaluation: React.FC = () => {
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const fetchReport = () => {
    setLoading(true);
    api.getEvaluation().then((res) => {
      setReport(res.report);
      setLoading(false);
    }).catch(() => setLoading(false));
  };

  useEffect(() => {
    fetchReport();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="spinner" />
      </div>
    );
  }

  if (!report) {
    return (
      <div className="text-center py-16 text-[#64748b]">
        <BarChart3 size={48} className="mx-auto mb-3 opacity-30" />
        <p>暂无评估数据</p>
        <button onClick={fetchReport} className="btn-primary mt-4">刷新</button>
      </div>
    );
  }

  const dimensions = report.dimensions || {};
  const maxScore = 100;
  const radarData = Object.entries(dimensions);

  return (
    <div className="max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-[#f1f5f9]">学习效果评估</h1>
          <p className="text-sm text-[#94a3b8] mt-1">基于行为数据的多维度学习分析报告</p>
        </div>
        <button onClick={fetchReport} className="btn-secondary flex items-center gap-2 text-sm">
          <RefreshCw size={16} />
          刷新
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5 text-center">
          <p className="text-xs text-[#64748b] uppercase tracking-wider mb-1">综合评分</p>
          <p className="text-4xl font-bold text-[#60a5fa]">{report.overall_score}</p>
          <p className="text-xs text-[#94a3b8] mt-1">/ 100</p>
        </div>
        <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5">
          <p className="text-xs text-[#64748b] uppercase tracking-wider mb-1">优势</p>
          {(report.strengths || []).map((s: string, i: number) => (
            <p key={i} className="text-sm text-[#22c55e] flex items-center gap-1 mt-1">
              <TrendingUp size={14} />
              {s}
            </p>
          ))}
        </div>
        <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5">
          <p className="text-xs text-[#64748b] uppercase tracking-wider mb-1">待改进</p>
          {(report.weaknesses || []).map((w: string, i: number) => (
            <p key={i} className="text-sm text-[#f59e0b] flex items-center gap-1 mt-1">
              <AlertTriangle size={14} />
              {w}
            </p>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5">
          <h3 className="text-sm font-semibold text-[#f1f5f9] mb-4">多维度能力评估</h3>
          <div className="space-y-3">
            {radarData.map(([key, val]) => (
              <div key={key}>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-[#94a3b8]">{key}</span>
                  <span className="text-[#e2e8f0] font-medium">{val as number}</span>
                </div>
                <div className="progress-bar">
                  <div
                    className="progress-bar-fill"
                    style={{ width: `${(val as number) / maxScore * 100}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5">
          <h3 className="text-sm font-semibold text-[#f1f5f9] mb-4">雷达图</h3>
          <div className="flex items-center justify-center h-64">
            <svg viewBox="0 0 300 300" className="w-full max-w-[260px]">
              <polygon
                points="150,30 255,110 220,225 80,225 45,110"
                fill="none"
                stroke="#334155"
                strokeWidth="1"
              />
              <polygon
                points="150,65 227,125 200,207 100,207 73,125"
                fill="none"
                stroke="#334155"
                strokeWidth="1"
              />
              <polygon
                points="150,100 200,140 180,190 120,190 100,140"
                fill="none"
                stroke="#334155"
                strokeWidth="1"
              />
              {(() => {
                const n = radarData.length;
                if (n === 0) return null;
                const points = radarData.map(([_, val], i) => {
                  const angle = (Math.PI * 2 * i) / n - Math.PI / 2;
                  const r = ((val as number) / maxScore) * 100;
                  const x = 150 + r * Math.cos(angle);
                  const y = 150 + r * Math.sin(angle);
                  return `${x},${y}`;
                });
                return (
                  <polygon
                    points={points.join(' ')}
                    fill="rgba(59, 130, 246, 0.15)"
                    stroke="#3b82f6"
                    strokeWidth="2"
                  />
                );
              })()}
              {radarData.map(([key, val], i) => {
                const angle = (Math.PI * 2 * i) / radarData.length - Math.PI / 2;
                const r = 100;
                const x = 150 + r * Math.cos(angle);
                const y = 150 + r * Math.sin(angle);
                const labelR = 115;
                const lx = 150 + labelR * Math.cos(angle);
                const ly = 150 + labelR * Math.sin(angle);
                return (
                  <g key={key}>
                    <line x1="150" y1="150" x2={x} y2={y} stroke="#334155" strokeWidth="1" />
                    <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fill="#94a3b8" fontSize="10">
                      {key}
                    </text>
                  </g>
                );
              })}
              <circle cx="150" cy="150" r="3" fill="#3b82f6" />
            </svg>
          </div>
        </div>
      </div>

      <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5">
        <div className="flex items-center gap-2 mb-3">
          <Lightbulb size={18} className="text-[#f59e0b]" />
          <h3 className="text-sm font-semibold text-[#f1f5f9]">学习建议</h3>
        </div>
        <div className="space-y-2">
          {(report.suggestions || []).map((s: string, i: number) => (
            <p key={i} className="text-sm text-[#cbd5e1] flex items-start gap-2">
              <span className="text-[#f59e0b] mt-0.5">•</span>
              {s}
            </p>
          ))}
        </div>
        {report.progress && (
          <div className="mt-3 pt-3 border-t border-[#334155]">
            <p className="text-xs text-[#22c55e]">{report.progress}</p>
          </div>
        )}
      </div>
    </div>
  );
};
