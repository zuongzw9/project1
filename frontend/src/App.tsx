import React, { useState } from 'react';
import { Wiki } from './pages/Wiki';
import { LiveArchive } from './pages/LiveArchive';
import { FanAnalytics } from './pages/FanAnalytics';
import { AdminDashboard } from './pages/AdminDashboard';
import { DanmakuPlayer } from './components/DanmakuPlayer';
import { NotiWidget } from './components/NotiWidget';
import { useSupabaseAuth } from './hooks/useSupabaseAuth';
import { useAppStore } from './store/useAppStore';
import { Heart, Sparkles, BookOpen, Video, Activity, ShieldCheck } from 'lucide-react';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'wiki' | 'live' | 'analytics' | 'admin'>('wiki');
  const { user, loading } = useSupabaseAuth();
  const { isVip, pushedMemberIds } = useAppStore();

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 flex flex-col font-sans">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900/80 backdrop-blur sticky top-0 z-50 px-6 py-3.5 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <span className="text-2xl animate-bounce">🌸</span>
          <div>
            <span className="font-bold text-lg text-transparent bg-clip-text bg-gradient-to-r from-pink-400 via-rose-400 to-sky-400">
              SNH48 OSINT & Fan Hub
            </span>
            <span className="hidden sm:inline-block ml-2 text-[10px] font-mono text-gray-500 bg-gray-800 px-2 py-0.5 rounded-full border border-gray-700">
              v1.0.0 Enterprise
            </span>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex items-center space-x-1.5 bg-gray-950 p-1.5 rounded-xl border border-gray-800">
          <button
            onClick={() => setActiveTab('wiki')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
              activeTab === 'wiki' ? 'bg-pink-600 text-white shadow-md shadow-pink-600/30' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>Idol Wiki</span>
          </button>

          <button
            onClick={() => setActiveTab('live')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
              activeTab === 'live' ? 'bg-pink-600 text-white shadow-md shadow-pink-600/30' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            <Video className="w-3.5 h-3.5" />
            <span>Live Archive</span>
          </button>

          <button
            onClick={() => setActiveTab('analytics')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
              activeTab === 'analytics' ? 'bg-sky-600 text-white shadow-md shadow-sky-600/30' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            <Activity className="w-3.5 h-3.5" />
            <span>Fan OSINT</span>
          </button>

          <button
            onClick={() => setActiveTab('admin')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
              activeTab === 'admin' ? 'bg-purple-600 text-white shadow-md shadow-purple-600/30' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Admin Vault</span>
          </button>
        </nav>

        {/* User Status and Push indicator */}
        <div className="flex items-center space-x-3">
          {/* VIP badge */}
          {isVip && (
            <span className="hidden sm:inline-flex items-center gap-1 text-[11px] font-bold text-amber-400 bg-amber-500/10 border border-amber-500/30 px-2 py-0.5 rounded-full">
              👑 VIP
            </span>
          )}

          {/* Oshi Push count */}
          <div className="hidden md:flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-pink-500/10 border border-pink-500/30 text-pink-400 text-xs font-medium">
            <Heart className="w-3.5 h-3.5 fill-current" />
            <span>Đang Push: {pushedMemberIds.length} Idol</span>
          </div>

          {/* Auth Button */}
          {loading ? (
            <span className="text-xs text-gray-500 font-mono">Đang kiểm tra...</span>
          ) : user ? (
            <div className="flex items-center space-x-2">
              <span className="text-xs text-emerald-400 font-mono">● Online</span>
              <span className="text-xs text-gray-300 max-w-[120px] truncate">{user.email}</span>
            </div>
          ) : (
            <button className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-medium rounded-lg transition-colors shadow-sm flex items-center gap-1.5">
              <span>Đăng Nhập Google</span>
            </button>
          )}
        </div>
      </header>

      {/* Main Container */}
      <main className="max-w-7xl mx-auto p-6 w-full grid grid-cols-1 lg:grid-cols-4 gap-6 flex-1">
        <div className="lg:col-span-3 space-y-6">
          {activeTab === 'wiki' && <Wiki />}

          {activeTab === 'live' && (
            <div className="space-y-6">
              <DanmakuPlayer />
              <LiveArchive />
            </div>
          )}

          {activeTab === 'analytics' && <FanAnalytics />}

          {activeTab === 'admin' && <AdminDashboard />}
        </div>

        {/* Sidebar */}
        <aside className="space-y-5">
          <NotiWidget />

          <div className="bg-gray-900 border border-gray-800 rounded-2xl p-4 space-y-3">
            <h4 className="text-xs font-bold text-gray-300 uppercase tracking-wider flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-amber-400" />
              <span>Hạ Tầng Polyglot</span>
            </h4>
            <div className="space-y-2 text-xs text-gray-400">
              <div className="flex items-center justify-between p-2 rounded-lg bg-gray-950 border border-gray-800/80">
                <span>🍃 MongoDB</span>
                <span className="text-emerald-400 font-mono text-[11px]">Chat & Gifts</span>
              </div>
              <div className="flex items-center justify-between p-2 rounded-lg bg-gray-950 border border-gray-800/80">
                <span>⚡ Supabase</span>
                <span className="text-emerald-400 font-mono text-[11px]">RLS & Wiki</span>
              </div>
              <div className="flex items-center justify-between p-2 rounded-lg bg-gray-950 border border-gray-800/80">
                <span>🔴 Redis</span>
                <span className="text-emerald-400 font-mono text-[11px]">Pub/Sub Stream</span>
              </div>
              <div className="flex items-center justify-between p-2 rounded-lg bg-gray-950 border border-gray-800/80">
                <span>🤖 Whisper + NLP</span>
                <span className="text-emerald-400 font-mono text-[11px]">Dịch VIP</span>
              </div>
            </div>
          </div>
        </aside>
      </main>
    </div>
  );
};

export default App;
