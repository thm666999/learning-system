import React, { useState, useEffect } from 'react';
import { Compass, TrendingUp, Clock, Route } from 'lucide-react';
import { api } from '../api';
import { ResourceCard } from '../components/ResourceCard';
import { MarkdownRenderer } from '../components/MarkdownRenderer';

export const Recommendations: React.FC = () => {
  const [data, setData] = useState<{ learning_path: any; resources: any[]; profile: any } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getRecommendations().then((res) => {
      setData(res);
      setLoading(false);
    });
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="spinner" />
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-[#f1f5f9]">今日推荐</h1>
        <p className="text-sm text-[#94a3b8] mt-1">基于你的学习画像推送的个性化学习资源</p>
      </div>

      {data?.profile && (
        <div className="bg-gradient-to-r from-[#3b82f6]/5 to-[#8b5cf6]/5 border border-[#3b82f6]/20 rounded-xl p-4 mb-6">
          <div className="flex items-start gap-3">
            <TrendingUp size={20} className="text-[#60a5fa] mt-0.5" />
            <div>
              <p className="text-sm font-medium text-[#e2e8f0] mb-2">基于你的画像推荐</p>
              <div className="flex flex-wrap gap-2">
                {Object.entries(data.profile).slice(0, 3).map(([key, val]) => (
                  <span key={key} className="chip text-[10px]">
                    {key}: {(val as string).slice(0, 20)}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {data?.learning_path?.steps && data.learning_path.steps.length > 0 && (
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-3">
            <Route size={18} className="text-[#8b5cf6]" />
            <h2 className="text-lg font-semibold text-[#f1f5f9]">推荐学习路径</h2>
          </div>
          <div className="flex gap-3 overflow-x-auto pb-2">
            {data.learning_path.steps.map((step: any, i: number) => (
              <div key={i} className="flex items-center gap-2 flex-shrink-0">
                <div className="bg-[#1e293b] border border-[#334155] rounded-lg px-3 py-2 min-w-[120px]">
                  <p className="text-xs font-medium text-[#e2e8f0]">{step.title}</p>
                  <div className="flex items-center gap-1 mt-1">
                    <Clock size={10} className="text-[#64748b]" />
                    <span className="text-[10px] text-[#64748b]">{step.duration_min}min</span>
                  </div>
                </div>
                {i < data.learning_path.steps.length - 1 && (
                  <span className="text-[#334155]">→</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {data?.resources && data.resources.length > 0 && (
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Compass size={18} className="text-[#22c55e]" />
            <h2 className="text-lg font-semibold text-[#f1f5f9]">推荐资源（{data.resources.length}项）</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.resources.map((r) => (
              <ResourceCard key={r.id} resource={r} />
            ))}
          </div>
        </div>
      )}

      {(!data?.resources || data.resources.length === 0) && (
        <div className="text-center py-16 text-[#64748b]">
          <Compass size={48} className="mx-auto mb-3 opacity-30" />
          <p>暂无推荐资源，请先在"资源生成"页面生成资源</p>
        </div>
      )}
    </div>
  );
};
