import React, { useState, useRef, useEffect } from 'react';
import { Play, Pause, Globe, Sparkles, Lock, MessageSquare } from 'lucide-react';
import { useAppStore } from '../store/useAppStore';

export interface DanmakuComment {
  id: string;
  timeSec: number; // Video second where comment appears
  sender: string;
  textOriginal: string;
  textTranslated?: string;
  isGift?: boolean;
  color?: string;
}

const SAMPLE_DANMAKU: DanmakuComment[] = [
  { id: '1', timeSec: 1, sender: 'FanSNH_01', textOriginal: '冉冉晚上好呀！', textTranslated: 'Chào buổi tối Nhiễm Nhiễm nha!' },
  { id: '2', timeSec: 2, sender: 'TopPhuBa', textOriginal: '送了 66 个鸡腿！', textTranslated: 'Đã tặng 66 cái đùi gà!', isGift: true, color: '#f39800' },
  { id: '3', timeSec: 4, sender: 'XiaoYu', textOriginal: '今天舞台表现太棒了！', textTranslated: 'Sân khấu hôm nay đỉnh quá em ơi!' },
  { id: '4', timeSec: 6, sender: 'SunRuiFan', textOriginal: '隔壁三哥也下播了来看你', textTranslated: 'Bên kia Tam Ca cũng vừa tắt live qua xem em nè' },
  { id: '5', timeSec: 8, sender: 'IdolFan', textOriginal: '辛苦了，早点休息别感冒了', textTranslated: 'Vất vả rồi, nghỉ ngơi sớm đừng để bị cảm nhé', color: '#00e8c6' },
  { id: '6', timeSec: 10, sender: 'BilibiliVip', textOriginal: '冉冉唱歌最好听了~', textTranslated: 'Nhiễm Nhiễm hát hay nhất luôn~' },
];

export const DanmakuPlayer: React.FC = () => {
  const { selectedLive, isVip } = useAppStore();
  const videoRef = useRef<HTMLVideoElement>(null);

  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(60);
  const [danmakuEnabled, setDanmakuEnabled] = useState(true);
  const [showTranslated, setShowTranslated] = useState(false);
  const [activeDanmaku, setActiveDanmaku] = useState<(DanmakuComment & { top: number; key: string })[]>([]);

  // Toggle Play / Pause
  const togglePlay = () => {
    if (!videoRef.current) return;
    if (isPlaying) {
      videoRef.current.pause();
      setIsPlaying(false);
    } else {
      videoRef.current.play().catch(() => {});
      setIsPlaying(true);
    }
  };

  // Video time update handler
  const handleTimeUpdate = () => {
    if (!videoRef.current) return;
    const sec = Math.floor(videoRef.current.currentTime);
    setCurrentTime(sec);

    if (danmakuEnabled) {
      // Find comments for current timestamp
      const matching = SAMPLE_DANMAKU.filter((d) => d.timeSec === sec);
      if (matching.length > 0) {
        const newDanmaku = matching.map((m, idx) => ({
          ...m,
          top: 15 + ((m.timeSec * 25 + idx * 30) % 200),
          key: `${m.id}-${Date.now()}`
        }));
        setActiveDanmaku((prev) => [...prev.slice(-15), ...newDanmaku]);
      }
    }
  };

  const handleLoadedMetadata = () => {
    if (videoRef.current) {
      setDuration(Math.floor(videoRef.current.duration) || 60);
    }
  };

  // Clean expired danmaku
  useEffect(() => {
    const timer = setInterval(() => {
      setActiveDanmaku((prev) => prev.slice(-10));
    }, 6000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="bg-gray-950 rounded-2xl overflow-hidden border border-gray-800 shadow-2xl flex flex-col">
      {/* Title Bar */}
      <div className="p-4 bg-gray-900/80 border-b border-gray-800 flex items-center justify-between">
        <div>
          <h3 className="font-semibold text-white text-base flex items-center gap-2">
            <span>{selectedLive?.title || 'Live Stream Player'}</span>
            <span className="text-xs px-2 py-0.5 rounded-full bg-pink-500/20 text-pink-400 border border-pink-500/30">
              VOD Danmaku Sync
            </span>
          </h3>
          <p className="text-xs text-gray-400 mt-0.5">Idol: {selectedLive?.member}</p>
        </div>

        {/* VIP Badge indicator */}
        <div className="flex items-center gap-2">
          {isVip ? (
            <span className="px-2.5 py-1 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs font-semibold flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5" /> VIP Member
            </span>
          ) : (
            <span className="px-2.5 py-1 rounded-lg bg-gray-800 text-gray-400 text-xs flex items-center gap-1">
              Standard Fan
            </span>
          )}
        </div>
      </div>

      {/* Screen Container */}
      <div className="relative aspect-video bg-black flex items-center justify-center overflow-hidden group">
        <video
          ref={videoRef}
          src={selectedLive?.videoUrl || 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4'}
          className="w-full h-full object-contain"
          onTimeUpdate={handleTimeUpdate}
          onLoadedMetadata={handleLoadedMetadata}
          onClick={togglePlay}
          playsInline
        />

        {/* Floating Danmaku Layer */}
        {danmakuEnabled && (
          <div className="absolute inset-0 pointer-events-none overflow-hidden">
            {activeDanmaku.map((item) => {
              const textToShow = showTranslated && item.textTranslated && isVip ? item.textTranslated : item.textOriginal;
              return (
                <div
                  key={item.key}
                  className="absolute whitespace-nowrap font-bold text-sm md:text-base drop-shadow-[0_2px_4px_rgba(0,0,0,0.9)] animate-danmaku select-none px-3 py-0.5 rounded-full bg-black/30 backdrop-blur-sm"
                  style={{
                    top: `${item.top}px`,
                    right: '-100%',
                    color: item.color || '#ffffff',
                    animation: 'danmaku-run 7s linear forwards'
                  }}
                >
                  <span className="text-xs text-gray-300 mr-1.5 opacity-80">{item.sender}:</span>
                  <span>{textToShow}</span>
                  {showTranslated && isVip && item.textTranslated && (
                    <span className="ml-1 text-[10px] text-pink-300 bg-pink-900/60 px-1.5 py-0.5 rounded">Dịch AI</span>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {/* Overlay Play button when paused */}
        {!isPlaying && (
          <button
            onClick={togglePlay}
            className="absolute p-4 rounded-full bg-pink-600/90 text-white shadow-lg hover:scale-110 transition-transform"
          >
            <Play className="w-8 h-8 fill-current" />
          </button>
        )}
      </div>

      {/* Bottom Controls Bar */}
      <div className="p-4 bg-gray-900 border-t border-gray-800 flex flex-wrap items-center justify-between gap-4">
        {/* Left: Play/Pause and Time */}
        <div className="flex items-center space-x-3">
          <button
            onClick={togglePlay}
            className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-white transition-colors"
          >
            {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4 fill-current" />}
          </button>

          <span className="text-xs text-gray-300 font-mono">
            {Math.floor(currentTime / 60)}:{String(currentTime % 60).padStart(2, '0')} / {Math.floor(duration / 60)}:{String(duration % 60).padStart(2, '0')}
          </span>
        </div>

        {/* Right: Danmaku & VIP Translation Toggles */}
        <div className="flex items-center space-x-3">
          {/* Toggle Danmaku */}
          <button
            onClick={() => setDanmakuEnabled(!danmakuEnabled)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-colors ${
              danmakuEnabled ? 'bg-pink-600 text-white' : 'bg-gray-800 text-gray-400 hover:text-gray-200'
            }`}
          >
            <MessageSquare className="w-3.5 h-3.5" />
            <span>Đạn mạc: {danmakuEnabled ? 'BẬT' : 'TẮT'}</span>
          </button>

          {/* Toggle VIP Translation */}
          {isVip ? (
            <button
              onClick={() => setShowTranslated(!showTranslated)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all ${
                showTranslated
                  ? 'bg-gradient-to-r from-amber-500 to-pink-500 text-white shadow-md'
                  : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
              }`}
            >
              <Globe className="w-3.5 h-3.5" />
              <span>{showTranslated ? '🇻🇳 Đạn mạc: Dịch Tiếng Việt' : '🇨🇳 Đạn mạc: Tiếng Trung Gốc'}</span>
            </button>
          ) : (
            <div className="px-3 py-1.5 rounded-lg text-xs font-medium bg-gray-800/60 text-gray-500 border border-gray-700/50 flex items-center gap-1.5 cursor-not-allowed">
              <Lock className="w-3 h-3 text-amber-500/80" />
              <span>Dịch tiếng Việt (Khóa VIP)</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
