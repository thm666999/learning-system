import React from 'react';
import { NavLink } from 'react-router-dom';
import { User, Sparkles, Route, Compass, MessageSquare, BarChart3 } from 'lucide-react';

const navItems = [
  { to: '/', icon: <User size={18} />, label: '画像构建' },
  { to: '/generate', icon: <Sparkles size={18} />, label: '资源生成' },
  { to: '/path', icon: <Route size={18} />, label: '学习路径' },
  { to: '/recommend', icon: <Compass size={18} />, label: '推荐' },
  { to: '/tutor', icon: <MessageSquare size={18} />, label: '辅导' },
  { to: '/evaluate', icon: <BarChart3 size={18} />, label: '评估' },
];

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return (
    <div className="flex h-screen bg-[#0f172a]">
      <nav className="w-56 bg-[#1e293b] border-r border-[#334155] flex flex-col flex-shrink-0">
        <div className="p-5 border-b border-[#334155]">
          <h1 className="text-lg font-bold text-[#f1f5f9] tracking-tight">LearnPath AI</h1>
          <p className="text-xs text-[#64748b] mt-1">个性化学习系统</p>
        </div>
        <div className="flex-1 p-3 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all ${
                  isActive
                    ? 'bg-[#3b82f6]/10 text-[#60a5fa] border border-[#3b82f6]/20'
                    : 'text-[#94a3b8] hover:bg-[#0f172a]/50 hover:text-[#e2e8f0]'
                }`
              }
            >
              {item.icon}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </div>
        <div className="p-4 border-t border-[#334155]">
          <p className="text-[10px] text-[#475569]">v1.0.0 • 演示模式</p>
        </div>
      </nav>
      <main className="flex-1 overflow-y-auto p-6 bg-[#0f172a]">
        {children}
      </main>
    </div>
  );
};
