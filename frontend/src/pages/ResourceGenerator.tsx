import React, { useState } from 'react';
import { Sparkles, FileText, Brain, ListChecks, BookOpen, Code, Loader2, CheckCircle } from 'lucide-react';
import { api } from '../api';
import { ResourceCard } from '../components/ResourceCard';

const resourceTypes = [
  { id: 'document', label: '课程文档', icon: <FileText size={16} />, color: '#3b82f6' },
  { id: 'quiz', label: '练习题', icon: <ListChecks size={16} />, color: '#f59e0b' },
  { id: 'mindmap', label: '思维导图', icon: <Brain size={16} />, color: '#8b5cf6' },
  { id: 'reading', label: '拓展阅读', icon: <BookOpen size={16} />, color: '#22c55e' },
  { id: 'multimodal', label: '实操案例', icon: <Code size={16} />, color: '#ec4899' },
];

export const ResourceGenerator: React.FC = () => {
  const [subject, setSubject] = useState('');
  const [selectedTypes, setSelectedTypes] = useState(resourceTypes.map((t) => t.id));
  const [generating, setGenerating] = useState(false);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [resources, setResources] = useState<any[]>([]);
  const [error, setError] = useState('');

  const toggleType = (id: string) => {
    setSelectedTypes((prev) =>
      prev.includes(id) ? prev.filter((t) => t !== id) : [...prev, id]
    );
  };

  const generate = async () => {
    if (!subject.trim()) return;
    setGenerating(true);
    setError('');
    setResources([]);
    setProgress(0);

    try {
      const res = await api.generateResources(subject, selectedTypes);
      setTaskId(res.task_id);

      const poll = setInterval(async () => {
        try {
          const status = await api.getTaskStatus(res.task_id);
          setProgress(status.progress);

          if (status.status === 'completed') {
            clearInterval(poll);
            setResources(status.resources);
            setGenerating(false);
            await api.recordInteraction('generate', 0, 0, 0);
          } else if (status.status === 'failed') {
            clearInterval(poll);
            setError('生成失败，请重试');
            setGenerating(false);
          }
        } catch {
          clearInterval(poll);
          setGenerating(false);
        }
      }, 2000);
    } catch (err) {
      setError('请求失败，请检查后端是否运行');
      setGenerating(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-[#f1f5f9]">资源生成</h1>
        <p className="text-sm text-[#94a3b8] mt-1">多智能体协同生成个性化学习资源</p>
      </div>

      <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-5 mb-6">
        <div className="mb-4">
          <label className="text-sm font-medium text-[#e2e8f0] mb-1.5 block">课程内容 / 知识点</label>
          <input
            type="text"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="例如：Python基础、机器学习、数据结构..."
            className="input-field text-sm"
            disabled={generating}
          />
        </div>

        <div className="mb-4">
          <label className="text-sm font-medium text-[#e2e8f0] mb-2 block">选择资源类型</label>
          <div className="flex flex-wrap gap-2">
            {resourceTypes.map((t) => (
              <button
                key={t.id}
                onClick={() => toggleType(t.id)}
                className={`chip cursor-pointer transition-all ${
                  selectedTypes.includes(t.id) ? 'chip-active' : ''
                }`}
                style={selectedTypes.includes(t.id) ? { borderColor: t.color, color: t.color } : {}}
                disabled={generating}
              >
                {t.icon}
                {t.label}
              </button>
            ))}
          </div>
        </div>

        <button onClick={generate} disabled={generating || !subject.trim() || selectedTypes.length === 0} className="btn-primary flex items-center gap-2">
          <Sparkles size={18} />
          {generating ? '生成中...' : '开始生成'}
        </button>

        {generating && (
          <div className="mt-4">
            <div className="flex items-center gap-2 mb-2">
              <Loader2 size={16} className="animate-spin text-[#3b82f6]" />
              <span className="text-sm text-[#94a3b8]">
                智能体协同生成中... {progress}%
              </span>
            </div>
            <div className="progress-bar">
              <div className="progress-bar-fill" style={{ width: `${progress}%` }} />
            </div>
            <div className="mt-2 flex gap-4 text-xs text-[#64748b]">
              <span>1. 需求分析</span>
              <span>2. 内容生成</span>
              <span>3. 质量检查</span>
            </div>
          </div>
        )}

        {error && (
          <div className="mt-3 text-sm text-[#ef4444]">{error}</div>
        )}
      </div>

      {resources.length > 0 && (
        <div>
          <div className="flex items-center gap-2 mb-4">
            <CheckCircle size={18} className="text-[#22c55e]" />
            <h2 className="text-lg font-semibold text-[#f1f5f9]">生成完成（{resources.length}项资源）</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {resources.map((r, i) => (
              <ResourceCard key={i} resource={r} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
