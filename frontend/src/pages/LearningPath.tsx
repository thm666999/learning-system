import React, { useState, useEffect } from 'react';
import { Route, Clock, FileText, Brain, ListChecks, BookOpen, Code, ArrowRight, Target } from 'lucide-react';
import { api } from '../api';
import { ResourceCard } from '../components/ResourceCard';
import { MarkdownRenderer } from '../components/MarkdownRenderer';

const typeIcons: Record<string, React.ReactNode> = {
  document: <FileText size={16} />,
  quiz: <ListChecks size={16} />,
  mindmap: <Brain size={16} />,
  reading: <BookOpen size={16} />,
  multimodal: <Code size={16} />,
};

export const LearningPath: React.FC = () => {
  const [currentPath, setCurrentPath] = useState<any>(null);
  const [subject, setSubject] = useState('');
  const [loading, setLoading] = useState(false);
  const [resources, setResources] = useState<any[]>([]);

  useEffect(() => {
    api.getPath().then((res) => {
      if (res.steps?.length > 0) {
        setCurrentPath(res);
        setSubject(res.subject || '');
      }
    });
    api.getResources().then((res) => setResources(res.resources || []));
  }, []);

  const planPath = async () => {
    if (!subject.trim()) return;
    setLoading(true);
    try {
      const res = await api.planPath(subject);
      setCurrentPath(res);
      await api.recordInteraction('plan_path');
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  const getResourceForStep = (stepType: string, stepTitle: string) => {
    return resources.find(
      (r) => r.type === stepType && (r.subject?.includes(subject) || r.title?.includes(stepTitle.slice(0, 6)))
    );
  };

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-[#f1f5f9]">学习路径规划</h1>
        <p className="text-sm text-[#94a3b8] mt-1">基于画像和资源库生成的个性化学习路径</p>
      </div>

      <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5 mb-6">
        <div className="flex gap-3 items-end">
          <div className="flex-1">
            <label className="text-sm font-medium text-[#e2e8f0] mb-1.5 block">学习主题</label>
            <input
              type="text"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              placeholder="输入学习主题..."
              className="input-field text-sm"
            />
          </div>
          <button onClick={planPath} disabled={loading || !subject.trim()} className="btn-primary flex items-center gap-2 h-[38px]">
            <Target size={18} />
            {loading ? '规划中...' : '规划路径'}
          </button>
        </div>
      </div>

      {currentPath?.steps && currentPath.steps.length > 0 ? (
        <div className="space-y-6">
          <div className="relative">
            <div className="absolute left-[19px] top-6 bottom-6 w-0.5 bg-[#334155]" />
            <div className="space-y-6">
              {currentPath.steps.map((step: any, i: number) => {
                const matchedResource = getResourceForStep(step.type, step.title);
                return (
                  <div key={i} className="relative flex gap-4">
                    <div className="flex flex-col items-center">
                      <div className="w-10 h-10 rounded-full bg-[#3b82f6]/10 border-2 border-[#3b82f6]/30 flex items-center justify-center flex-shrink-0">
                        <span className="text-xs font-bold text-[#60a5fa]">{step.step}</span>
                      </div>
                    </div>
                    <div className="flex-1 bg-[#1e293b] border border-[#334155] rounded-xl p-4">
                      <div className="flex items-center gap-2 mb-2">
                        <span style={{ color: step.type === 'document' ? '#3b82f6' : step.type === 'quiz' ? '#f59e0b' : step.type === 'mindmap' ? '#8b5cf6' : step.type === 'reading' ? '#22c55e' : '#ec4899' }}>
                          {typeIcons[step.type] || <FileText size={16} />}
                        </span>
                        <h3 className="font-medium text-sm text-[#f1f5f9]">{step.title}</h3>
                      </div>
                      <p className="text-xs text-[#94a3b8] mb-2">{step.description}</p>
                      <div className="flex items-center gap-2">
                        <Clock size={12} className="text-[#64748b]" />
                        <span className="text-xs text-[#64748b]">{step.duration_min}分钟</span>
                      </div>

                      {matchedResource && (
                        <div className="mt-3">
                          <ResourceCard resource={matchedResource} />
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-4">
            <div className="flex items-center gap-2 text-sm text-[#94a3b8]">
              <Clock size={16} />
              <span>
                总时长：{currentPath.steps.reduce((sum: number, s: any) => sum + (s.duration_min || 0), 0)}分钟
              </span>
              <span className="text-[#334155]">|</span>
              <span>
                {currentPath.steps.length}个步骤
              </span>
            </div>
          </div>
        </div>
      ) : (
        <div className="text-center py-16 text-[#64748b]">
          <Route size={48} className="mx-auto mb-3 opacity-30" />
          <p>还没有学习路径，输入主题开始规划</p>
        </div>
      )}
    </div>
  );
};
