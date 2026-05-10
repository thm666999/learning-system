import React, { useState } from 'react';
import { FileText, Brain, ListChecks, BookOpen, Code, Maximize2, Minimize2 } from 'lucide-react';
import { MarkdownRenderer } from './MarkdownRenderer';

interface Resource {
  id: number;
  type: string;
  title: string;
  content: any;
  subject?: string;
  created_at?: string;
}

interface Props {
  resource: Resource;
}

const typeConfig: Record<string, { icon: React.ReactNode; color: string }> = {
  document: { icon: <FileText size={18} />, color: '#3b82f6' },
  quiz: { icon: <ListChecks size={18} />, color: '#f59e0b' },
  mindmap: { icon: <Brain size={18} />, color: '#8b5cf6' },
  reading: { icon: <BookOpen size={18} />, color: '#22c55e' },
  multimodal: { icon: <Code size={18} />, color: '#ec4899' },
};

const typeLabels: Record<string, string> = {
  document: '课程文档',
  quiz: '练习题',
  mindmap: '思维导图',
  reading: '拓展阅读',
  multimodal: '实操案例',
};

export const ResourceCard: React.FC<Props> = ({ resource }) => {
  const [expanded, setExpanded] = useState(false);
  const config = typeConfig[resource.type] || { icon: <FileText size={18} />, color: '#94a3b8' };

  const renderContent = () => {
    const content = resource.content?.content || resource.content || '';

    if (resource.type === 'quiz') {
      const questions = Array.isArray(content) ? content : [];
      return (
        <div className="space-y-4">
          {questions.map((q: any, i: number) => (
            <div key={i} className="p-3 rounded-lg bg-[#0f172a] border border-[#334155]">
              <div className="flex items-center gap-2 mb-2">
                <span className="chip">{q.type}</span>
                <span className="chip" style={{ color: q.difficulty === '困难' ? '#ef4444' : q.difficulty === '中等' ? '#f59e0b' : '#22c55e' }}>
                  {q.difficulty}
                </span>
              </div>
              <p className="text-sm mb-2 text-[#e2e8f0]">{q.question}</p>
              {q.options && (
                <div className="space-y-1 mb-2">
                  {q.options.map((opt: string, j: number) => (
                    <p key={j} className="text-xs text-[#94a3b8]">{opt}</p>
                  ))}
                </div>
              )}
              {expanded && (
                <div className="mt-2 pt-2 border-t border-[#334155]">
                  <p className="text-xs text-[#22c55e] mb-1">答案：{Array.isArray(q.answer) ? q.answer.join(', ') : q.answer}</p>
                  <p className="text-xs text-[#94a3b8]">解析：{q.analysis}</p>
                </div>
              )}
            </div>
          ))}
        </div>
      );
    }

    if (typeof content === 'string') {
      return <MarkdownRenderer content={content} />;
    }

    return <MarkdownRenderer content={JSON.stringify(content, null, 2)} />;
  };

  return (
    <div className="card overflow-hidden">
      <div
        className="flex items-center justify-between p-4 cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-center gap-3">
          <div style={{ color: config.color }}>{config.icon}</div>
          <div>
            <h3 className="font-medium text-sm text-[#f1f5f9]">{resource.title}</h3>
            <span className="text-xs text-[#94a3b8]">{typeLabels[resource.type] || resource.type}</span>
          </div>
        </div>
        <button className="text-[#64748b] hover:text-[#94a3b8] transition-colors">
          {expanded ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
        </button>
      </div>
      {expanded && (
        <div className="px-4 pb-4 border-t border-[#334155] pt-3 max-h-[500px] overflow-y-auto">
          {renderContent()}
        </div>
      )}
    </div>
  );
};
