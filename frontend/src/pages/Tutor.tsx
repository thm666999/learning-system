import React, { useState, useRef, useEffect } from 'react';
import { MessageSquare, Send, Bot, User, Image, Loader2 } from 'lucide-react';
import { api } from '../api';
import { MarkdownRenderer } from '../components/MarkdownRenderer';

interface ChatItem {
  role: 'user' | 'assistant';
  content: string;
  image_url?: string;
}

export const Tutor: React.FC = () => {
  const [messages, setMessages] = useState<ChatItem[]>([
    { role: 'assistant', content: '你好！我是你的AI学习辅导老师。有什么学习问题可以问我，我会提供文字解答和配套插图帮助理解。' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const ask = async () => {
    if (!input.trim() || loading) return;

    const userMsg: ChatItem = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await api.tutorAsk(input);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: res.answer,
          image_url: res.image_url,
        },
      ]);
      await api.recordInteraction('tutor_ask');
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: '抱歉，请求失败，请稍后再试。' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-[#f1f5f9]">智能辅导</h1>
        <p className="text-sm text-[#94a3b8] mt-1">RAG知识库检索 + AI多模态问答辅导</p>
      </div>

      <div className="bg-[#1e293b] border border-[#334155] rounded-xl overflow-hidden">
        <div className="h-[550px] overflow-y-auto p-4 space-y-4">
          {messages.map((msg, i) => (
            <div key={i} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : ''}`}>
              {msg.role === 'assistant' && (
                <div className="w-8 h-8 rounded-full bg-[#8b5cf6]/20 flex items-center justify-center flex-shrink-0">
                  <Bot size={16} className="text-[#a78bfa]" />
                </div>
              )}
              <div className="max-w-[80%]">
                <div className={msg.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-ai'}>
                  <MarkdownRenderer content={msg.content} />
                </div>
                {msg.image_url && (
                  <div className="mt-2 rounded-lg overflow-hidden border border-[#334155]">
                    <img src={msg.image_url} alt="教学插图" className="w-full max-h-64 object-contain bg-[#0f172a]" />
                  </div>
                )}
              </div>
              {msg.role === 'user' && (
                <div className="w-8 h-8 rounded-full bg-[#3b82f6] flex items-center justify-center flex-shrink-0">
                  <User size={16} className="text-white" />
                </div>
              )}
            </div>
          ))}
          {loading && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-[#8b5cf6]/20 flex items-center justify-center flex-shrink-0">
                <Bot size={16} className="text-[#a78bfa]" />
              </div>
              <div className="chat-bubble-ai">
                <div className="flex items-center gap-2">
                  <Loader2 size={16} className="animate-spin text-[#8b5cf6]" />
                  <span className="text-sm text-[#94a3b8]">生成回答和配套插图...</span>
                </div>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        <div className="p-3 border-t border-[#334155]">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && ask()}
              placeholder="输入你的学习问题..."
              className="input-field text-sm"
              disabled={loading}
            />
            <button onClick={ask} disabled={loading || !input.trim()} className="btn-primary px-3">
              <Send size={18} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
