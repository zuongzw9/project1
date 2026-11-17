import React, { useState } from 'react';
import { Wiki } from './pages/Wiki';
import { LiveArchive } from './pages/LiveArchive';
import { FanAnalytics } from './pages/FanAnalytics';
import { AdminDashboard } from './pages/AdminDashboard';
import { DanmakuPlayer } from './components/DanmakuPlayer';
import { NotiWidget } from './components/NotiWidget';
import { useSupabaseAuth } from './hooks/useSupabaseAuth';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'wiki' | 'live' | 'analytics' | 'admin'>('wiki');
  const { user, loading } = useSupabaseAuth();

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-950/70 backdrop-blur sticky top-0 z-50 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <span className="text-2xl">🌸</span>
          <span className="font-bold text-lg text-transparent bg-clip-text bg-gradient-to-r from-pink-400 to-sky-400">
            SNH48 OSINT & Fan Hub
          </span>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex space-x-2">
          {(['wiki', 'live', 'analytics', 'admin'] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition-colors ${
                activeTab === tab
                  ? 'bg-pink-600 text-white'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800'
              }`}
            >
              {tab === 'wiki' && 'Idol Wiki'}
              {tab === 'live' && 'Live Archive'}
              {tab === 'analytics' && 'Fan Analytics'}
              {tab === 'admin' && 'Admin Portal'}
            </button>
          ))}
        </nav>

        {/* Auth Section */}
        <div className="flex items-center space-x-4">
          {loading ? (
            <span className="text-xs text-gray-500">Checking auth...</span>
          ) : user ? (
            <div className="flex items-center space-x-2">
              <span className="text-xs text-green-400 font-mono">Logged In</span>
              <span className="text-xs text-gray-300">{user.email}</span>
            </div>
          ) : (
            <button className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs rounded-lg transition-colors font-medium">
              Login via Google
            </button>
          )}
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto p-6 grid grid-cols-1 lg:grid-cols-4 gap-6">
        <div className="lg:col-span-3 space-y-6">
          {activeTab === 'wiki' && <Wiki />}
          {activeTab === 'live' && (
            <div className="space-y-4">
              <LiveArchive />
              <DanmakuPlayer />
            </div>
          )}
          {activeTab === 'analytics' && <FanAnalytics />}
          {activeTab === 'admin' && <AdminDashboard />}
        </div>

        {/* Sidebar */}
        <aside className="space-y-6">
          <NotiWidget />
          <div className="bg-gray-800/50 border border-gray-700/50 rounded-xl p-4">
            <h4 className="text-sm font-semibold mb-2 text-gray-300">Hạ Tầng Dữ Liệu</h4>
            <ul className="text-xs space-y-2 text-gray-400">
              <li>🟢 MongoDB: Chat & Footprints</li>
              <li>🟢 Supabase: Auth & Wiki Catalog</li>
              <li>🟢 Redis: Pub/Sub & Broker</li>
              <li>🟢 Celery: Live Ripper & Ingestion</li>
            </ul>
          </div>
        </aside>
      </main>
    </div>
  );
};

export default App;

