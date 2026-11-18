import React, { useState } from 'react';
import { TrendingUp, Award, Radar, Activity, HeartPulse, Sparkles } from 'lucide-react';
import { useAppStore } from '../store/useAppStore';

const SAMPLE_CCV_DATA = [
  { min: 1, ccv: 1200, time: '21:01' },
  { min: 10, ccv: 2450, time: '21:10' },
  { min: 20, ccv: 3890, time: '21:20' },
  { min: 30, ccv: 5600, time: '21:30' }, // Peak spike
  { min: 40, ccv: 4900, time: '21:40' },
  { min: 50, ccv: 4200, time: '21:50' },
  { min: 60, ccv: 3950, time: '22:00' },
];

const SAMPLE_LEADERBOARD = [
  { rank: 1, name: 'PhuBa_Shanghai', legs: 1280, coins: 12800, badge: '🥇 Phú Bà Kim Cương' },
  { rank: 2, name: 'OshiXinran_VN', legs: 890, coins: 8900, badge: '🥈 Đại Gia Fan Cứng' },
  { rank: 3, name: 'TieuKhaAi_99', legs: 640, coins: 6400, badge: '🥉 Phú Ông Bạch Kim' },
  { rank: 4, name: 'SNH48_Guard', legs: 420, coins: 4200, badge: 'Hộ Vệ Đoàn' },
  { rank: 5, name: 'RanRanMySun', legs: 310, coins: 3100, badge: 'Fan Trung Kiên' },
];

const SAMPLE_MENTIONS = [
  {
    time: '21:35:12',
    target: '宋昕冉 (Tống Hân Nhiễm)',
    alias: 'Nhiễm Nhiễm',
    sourceRoom: '孙芮 (Tôn Nhuế)',
    user: 'Fan_TamCa',
    snippet: 'Nhiễm Nhiễm vừa gửi ảnh túi phòng kìa Tam Ca ơi!'
  },
  {
    time: '20:15:00',
    target: '许佳琪 (Hứa Giai Kỳ)',
    alias: 'Kiki',
    sourceRoom: '戴萌 (Đới Manh)',
    user: '7Senses_Stan',
    snippet: 'Hôm qua Kiki và Đới Manh có tập unit chung không?'
  }
];

export const FanAnalytics: React.FC = () => {
  const { isVip } = useAppStore();
  const [selectedTab, setSelectedTab] = useState<'ccv' | 'gifts' | 'mentions' | 'health'>('ccv');

  const maxCcv = Math.max(...SAMPLE_CCV_DATA.map((d) => d.ccv));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Activity className="w-5 h-5 text-sky-400" />
            <span>Trung Tâm Tình Báo Fandom & Phân Tích Dữ Liệu Lớn (OSINT)</span>
            {isVip && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-400 border border-amber-500/30 flex items-center gap-1 font-semibold">
                <Sparkles className="w-3 h-3" /> VIP Analytics
              </span>
            )}
          </h2>
          <p className="text-xs text-gray-400 mt-1">
            Biểu đồ lượng người xem đồng thời (CCV), thống kê Đùi gà, radar nhắc tên chéo và theo dõi sức khỏe idol.
          </p>
        </div>

        {/* Navigation Tabs */}
        <div className="flex items-center space-x-1.5 bg-gray-950 p-1.5 rounded-xl border border-gray-800">
          <button
            onClick={() => setSelectedTab('ccv')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              selectedTab === 'ccv' ? 'bg-sky-600 text-white' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            Biểu đồ CCV
          </button>
          <button
            onClick={() => setSelectedTab('gifts')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              selectedTab === 'gifts' ? 'bg-amber-600 text-white' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            Top Đùi Gà
          </button>
          <button
            onClick={() => setSelectedTab('mentions')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              selectedTab === 'mentions' ? 'bg-pink-600 text-white' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            Radar Nhắc Tên
          </button>
          <button
            onClick={() => setSelectedTab('health')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              selectedTab === 'health' ? 'bg-emerald-600 text-white' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            Cảnh Báo Sức Khỏe
          </button>
        </div>
      </div>

      {/* 1. CCV Chart View */}
      {selectedTab === 'ccv' && (
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-semibold text-white text-base flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-sky-400" />
                <span>Biến Động Người Xem Đồng Thời (Concurrent Viewers Timeline)</span>
              </h3>
              <p className="text-xs text-gray-400">Ghi nhận lượng xem trung bình từng block 10 phút</p>
            </div>
            <div className="text-right">
              <span className="text-2xl font-bold text-sky-400">5,600</span>
              <p className="text-[11px] text-gray-500">Đỉnh CCV cao nhất</p>
            </div>
          </div>

          {/* Custom SVG Line Chart */}
          <div className="bg-gray-950/80 rounded-xl p-4 border border-gray-800/80">
            <div className="h-64 flex items-end justify-between gap-4 pt-8 px-4">
              {SAMPLE_CCV_DATA.map((d, index) => {
                const heightPercent = (d.ccv / maxCcv) * 85;
                const isPeak = d.ccv === maxCcv;

                return (
                  <div key={index} className="flex-1 flex flex-col items-center gap-2 group">
                    <span className="text-[11px] font-mono text-gray-400 group-hover:text-sky-300 transition-colors">
                      {d.ccv}
                    </span>
                    <div className="w-full max-w-[40px] bg-gray-800 rounded-t-lg relative flex items-end overflow-hidden h-44">
                      <div
                        style={{ height: `${heightPercent}%` }}
                        className={`w-full rounded-t-lg transition-all duration-500 ${
                          isPeak
                            ? 'bg-gradient-to-t from-sky-600 to-pink-500 shadow-lg shadow-pink-500/30'
                            : 'bg-gradient-to-t from-sky-900 to-sky-500 group-hover:from-sky-800 group-hover:to-sky-400'
                        }`}
                      />
                    </div>
                    <span className="text-[11px] font-medium text-gray-400 mt-1">{d.time}</span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* 2. Gift & Chicken Leg Leaderboard View */}
      {selectedTab === 'gifts' && (
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-white text-base flex items-center gap-2">
              <Award className="w-5 h-5 text-amber-400" />
              <span>Bảng Xếp Hạng Đùi Gà (Top Phú Bà & Phú Ông Tháng Này)</span>
            </h3>
            <span className="text-xs text-amber-400 font-medium bg-amber-500/10 px-3 py-1 rounded-lg border border-amber-500/20">
              Đơn vị: Đùi Gà Pocket48
            </span>
          </div>

          <div className="divide-y divide-gray-800 border border-gray-800 rounded-xl overflow-hidden bg-gray-950">
            {SAMPLE_LEADERBOARD.map((donor) => (
              <div key={donor.rank} className="p-4 flex items-center justify-between hover:bg-gray-900/50 transition-colors">
                <div className="flex items-center gap-3">
                  <span className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold ${
                    donor.rank === 1 ? 'bg-amber-500/20 text-amber-400 border border-amber-500/40' :
                    donor.rank === 2 ? 'bg-gray-400/20 text-gray-300 border border-gray-400/40' :
                    donor.rank === 3 ? 'bg-orange-500/20 text-orange-400 border border-orange-500/40' :
                    'bg-gray-800 text-gray-500'
                  }`}>
                    {donor.rank}
                  </span>
                  <div>
                    <h4 className="text-sm font-semibold text-white">{donor.name}</h4>
                    <span className="text-[11px] text-pink-400">{donor.badge}</span>
                  </div>
                </div>

                <div className="text-right">
                  <div className="text-sm font-bold text-amber-400">{donor.legs.toLocaleString()} 🍗</div>
                  <div className="text-[11px] text-gray-500 font-mono">{donor.coins.toLocaleString()} xu</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 3. Mention Radar Stream */}
      {selectedTab === 'mentions' && (
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 space-y-4">
          <h3 className="font-semibold text-white text-base flex items-center gap-2">
            <Radar className="w-5 h-5 text-pink-400" />
            <span>Luồng Tình Báo: Nhắc Tên Chéo Giữa Các Phòng Chat</span>
          </h3>

          <div className="space-y-3">
            {SAMPLE_MENTIONS.map((item, idx) => (
              <div key={idx} className="bg-gray-950 border border-gray-800 p-4 rounded-xl flex items-start justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-gray-400">{item.time}</span>
                    <span className="text-xs px-2 py-0.5 rounded bg-pink-500/10 text-pink-400 border border-pink-500/30">
                      Khớp: {item.alias}
                    </span>
                    <span className="text-xs text-gray-300">tại phòng <strong>{item.sourceRoom}</strong></span>
                  </div>
                  <p className="text-sm text-gray-100 italic">"{item.snippet}"</p>
                  <p className="text-[11px] text-gray-500">Người gửi: {item.user} ➜ Idol mục tiêu: <span className="text-pink-300 font-semibold">{item.target}</span></p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 4. Health Context Alert */}
      {selectedTab === 'health' && (
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 space-y-4">
          <h3 className="font-semibold text-white text-base flex items-center gap-2">
            <HeartPulse className="w-5 h-5 text-emerald-400" />
            <span>Theo Dõi Bối Cảnh Sức Khỏe Thành Viên (Health & Wellness)</span>
          </h3>

          <div className="p-4 rounded-xl bg-emerald-950/30 border border-emerald-800/40 flex items-start gap-3">
            <Sparkles className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <h4 className="font-semibold text-sm text-emerald-300">宋昕冉 (Tống Hân Nhiễm)</h4>
              <p className="text-xs text-emerald-400/90 mt-1">
                Trạng thái: <strong>Cần nghỉ ngơi</strong> (Ghi nhận than phiền đau họng & sốt nhẹ trong chatroom ngày hôm qua).
              </p>
              <p className="text-[11px] text-gray-400 mt-2">
                Hệ thống tự động nhắc nhở fan cổ vũ nhẹ nhàng và không spam yêu cầu idol hát thêm bài trong buổi biểu diễn sắp tới.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default FanAnalytics;
