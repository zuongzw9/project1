import React, { useState } from 'react';
import { Video, ShieldAlert, CheckCircle, Play, Sparkles, Filter } from 'lucide-react';
import { useAppStore } from '../store/useAppStore';

interface LiveSession {
  id: string;
  pocket48LiveId: string;
  memberId: number;
  memberName: string;
  title: string;
  startTime: string;
  durationMin: number;
  isDeletedOnPocket: boolean;
  isVipOnly: boolean;
  videoUrl: string;
}

const SAMPLE_LIVES: LiveSession[] = [
  {
    id: 'live_01',
    pocket48LiveId: 'live_677838_991',
    memberId: 677838,
    memberName: '宋昕冉 (Tống Hân Nhiễm)',
    title: 'Buổi tối cùng Nhiễm Nhiễm 🌸 (Đồng bộ Đạn mạc & Dịch VIP)',
    startTime: '2026-11-17 21:00',
    durationMin: 95,
    isDeletedOnPocket: false,
    isVipOnly: false,
    videoUrl: 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4'
  },
  {
    id: 'live_02',
    pocket48LiveId: 'live_63556_882',
    memberId: 63556,
    memberName: '孙芮 (Tôn Nhuế)',
    title: 'Trò chuyện đêm muộn [LƯU TRỮ MẬT - LIVE ĐÃ BỊ XÓA SAU KHI TẮT]',
    startTime: '2026-11-16 23:30',
    durationMin: 45,
    isDeletedOnPocket: true,
    isVipOnly: true,
    videoUrl: 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4'
  },
  {
    id: 'live_03',
    pocket48LiveId: 'live_63557_773',
    memberId: 63557,
    memberName: '许佳琪 (Hứa Giai Kỳ)',
    title: 'Tập vũ đạo sân khấu kịch bản mới',
    startTime: '2026-11-15 19:40',
    durationMin: 120,
    isDeletedOnPocket: false,
    isVipOnly: false,
    videoUrl: 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4'
  }
];

export const LiveArchive: React.FC = () => {
  const { isVip, pushedMemberIds, setSelectedLive } = useAppStore();
  const [filterMode, setFilterMode] = useState<'all' | 'pushed' | 'deleted_only'>('all');

  const filteredLives = SAMPLE_LIVES.filter((live) => {
    if (filterMode === 'pushed') {
      return pushedMemberIds.includes(live.memberId);
    }
    if (filterMode === 'deleted_only') {
      return live.isDeletedOnPocket;
    }
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Header and Filter */}
      <div className="bg-gray-900/90 border border-gray-800 rounded-2xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Video className="w-5 h-5 text-pink-500" />
            <span>Kho Lưu Trữ Livestream & VOD (Pocket48 Archive)</span>
          </h2>
          <p className="text-xs text-gray-400 mt-1">
            Bảo tồn toàn bộ livestream của idol ngay cả khi bị xóa sau khi phát sóng nhờ cỗ máy FFmpeg Live Ripper.
          </p>
        </div>

        {/* Filter Controls */}
        <div className="flex items-center space-x-2">
          <Filter className="w-4 h-4 text-gray-400" />
          <button
            onClick={() => setFilterMode('all')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              filterMode === 'all' ? 'bg-pink-600 text-white' : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
            }`}
          >
            Tất cả
          </button>
          <button
            onClick={() => setFilterMode('pushed')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              filterMode === 'pushed' ? 'bg-pink-600 text-white' : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
            }`}
          >
            Idol Đang Push ({pushedMemberIds.length})
          </button>
          <button
            onClick={() => setFilterMode('deleted_only')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              filterMode === 'deleted_only' ? 'bg-amber-600 text-white' : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
            }`}
          >
            Chỉ Live Đã Bị Xóa
          </button>
        </div>
      </div>

      {/* Lives List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredLives.map((live) => {
          const isLocked = live.isVipOnly && !isVip;

          return (
            <div
              key={live.id}
              className={`bg-gray-900 border rounded-2xl p-4 flex flex-col justify-between transition-all ${
                live.isDeletedOnPocket ? 'border-amber-500/40 hover:border-amber-400' : 'border-gray-800 hover:border-pink-500/50'
              }`}
            >
              <div>
                {/* Badges */}
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-medium text-pink-400">{live.memberName}</span>
                  {live.isDeletedOnPocket ? (
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 flex items-center gap-1">
                      <ShieldAlert className="w-3 h-3" /> Đã xóa trên Pocket
                    </span>
                  ) : (
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1">
                      <CheckCircle className="w-3 h-3" /> Còn VOD
                    </span>
                  )}
                </div>

                <h3 className="font-semibold text-white text-sm line-clamp-2 mb-2">{live.title}</h3>

                <div className="text-[11px] text-gray-400 space-y-1 mb-4">
                  <div>Phát sóng: {live.startTime}</div>
                  <div>Thời lượng: {live.durationMin} phút</div>
                </div>
              </div>

              {/* Action Button */}
              {isLocked ? (
                <button
                  disabled
                  className="w-full py-2 bg-gray-800/80 text-gray-500 rounded-xl text-xs font-semibold flex items-center justify-center gap-1.5 cursor-not-allowed border border-gray-700/50"
                >
                  <Sparkles className="w-3.5 h-3.5 text-amber-500" />
                  <span>Yêu cầu quyền VIP để xem</span>
                </button>
              ) : (
                <button
                  onClick={() =>
                    setSelectedLive({
                      liveId: live.pocket48LiveId,
                      title: live.title,
                      member: live.memberName,
                      videoUrl: live.videoUrl,
                      isVipOnly: live.isVipOnly
                    })
                  }
                  className="w-full py-2 bg-pink-600 hover:bg-pink-500 text-white rounded-xl text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors shadow-md shadow-pink-600/20"
                >
                  <Play className="w-3.5 h-3.5 fill-current" />
                  <span>Mở Trình Phát Đạn Mạc</span>
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default LiveArchive;
