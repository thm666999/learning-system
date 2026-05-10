import React, { useState, useRef, useEffect } from 'react';
import { Send, User, Bot, CheckCircle, Loader2 } from 'lucide-react';
import { api } from '../api';
import { MarkdownRenderer } from '../components/MarkdownRenderer';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

const WELCOME_MSG = "你好！我是你的学习画像构建助手 🎯\n\n为了更好地了解你的学习情况，我想先问你几个问题：\n\n**你目前主要想学习什么领域或课程的知识？**";

export const Home: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: WELCOME_MSG },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [profile, setProfile] = useState<Record<string, string> | null>(null);
  const [showProfile, setShowProfile] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api.getProfile().then((res) => {
      if (res.profile && Object.keys(res.profile).length > 0) {
        setProfile(res.profile);
        setShowProfile(true);
      }
    });
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMsg: Message = { role: 'user', content: input };
    const updated = [...messages, userMsg];
    setMessages(updated);
    setInput('');
    setLoading(true);

    try {
      const history = updated.map((m) => ({ role: m.role, content: m.content }));
      const res = await api.chatBuildProfile(input, history);

      const assistantMsg: Message = { role: 'assistant', content: res.reply };
      setMessages([...updated, assistantMsg]);

      if (res.profile) {
        setProfile(res.profile);
        setShowProfile(true);
      }

      if (res.profile_updated) {
        setTimeout(() => {
          setMessages((prev) => [
            ...prev,
            { role: 'assistant', content: '✅ 已根据最新学习行为更新您的画像' },
          ]);
        }, 500);
      }
    } catch (err) {
      setMessages([...updated, { role: 'assistant', content: '抱歉，发生了错误，请稍后再试。' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-[#f1f5f9]">学习画像构建</h1>
        <p className="text-sm text-[#94a3b8] mt-1">通过对话了解你的学习情况，构建6维学习画像</p>
      </div>

      <div className="flex gap-6">
        <div className="flex-1">
          <div className="bg-[#1e293b] border border-[#334155] rounded-xl overflow-hidden">
            <div className="h-[500px] overflow-y-auto p-4 space-y-4">
              {messages.map((msg, i) => (
                <div key={i} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : ''}`}>
                  {msg.role === 'assistant' && (
                    <div className="w-8 h-8 rounded-full bg-[#3b82f6]/20 flex items-center justify-center flex-shrink-0">
                      <Bot size={16} className="text-[#60a5fa]" />
                    </div>
                  )}
                  <div className={msg.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-ai'}>
                    {msg.content.includes('✅') ? (
                      <div className="flex items-center gap-2 text-[#22c55e] text-sm">
                        <CheckCircle size={16} />
                        <span>{msg.content.replace('✅ ', '')}</span>
                      </div>
                    ) : (
                      <MarkdownRenderer content={msg.content} />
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
                  <div className="w-8 h-8 rounded-full bg-[#3b82f6]/20 flex items-center justify-center flex-shrink-0">
                    <Bot size={16} className="text-[#60a5fa]" />
                  </div>
                  <div className="chat-bubble-ai">
                    <div className="flex items-center gap-2">
                      <Loader2 size={16} className="animate-spin text-[#3b82f6]" />
                      <span className="text-sm text-[#94a3b8]">思考中...</span>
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
                  onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                  placeholder="输入你的回答..."
                  className="input-field text-sm"
                  disabled={loading}
                />
                <button onClick={sendMessage} disabled={loading || !input.trim()} className="btn-primary px-3">
                  <Send size={18} />
                </button>
              </div>
            </div>
          </div>
        </div>

        {showProfile && profile && (
          <div className="w-72 flex-shrink-0">
            <div className="bg-[#1e293b] border border-[#334155] rounded-xl p-4 sticky top-0">
              <h3 className="text-sm font-semibold text-[#f1f5f9] mb-3">🎯 你的学习画像</h3>
              <div className="space-y-2.5">
                {Object.entries(profile).map(([key, value]) => (
                  <div key={key}>
                    <p className="text-[10px] font-medium text-[#64748b] uppercase tracking-wider">{key}</p>
                    <p className="text-xs text-[#cbd5e1] mt-0.5">{value as string}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
