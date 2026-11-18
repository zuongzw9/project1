import React from 'react';
import { Bell, Radar, Footprints, Video } from 'lucide-react';

const RECENT_ALERTS = [
  {
    id: '1',
    type: 'live',
    title: 'Idol phát sóng trực tiếp',
    desc: '宋昕冉 (Tống Hân Nhiễm) vừa bật Live stream! Đang thu video .m3u8.',
    time: '2 phút trước',
    icon: Video,
    color: 'text-pink-400 bg-pink-500/10 border-pink-500/20'
  },
  {
    id: '2',
    type: 'mention',
    title: 'Radar nhắc tên chéo',
    desc: 'Túi phòng Tôn Nhuế vừa nhắc tên "Nhiễm Nhiễm".',
    time: '8 phút trước',
    icon: Radar,
    color: 'text-sky-400 bg-sky-500/10 border-sky-500/20'
  },
  {
    id: '3',
    type: 'footprint',
    title: 'Dấu chân idol ghé phòng',
    desc: 'Tôn Nhuế (孙芮) vừa bước vào phòng chat của Tống Hân Nhiễm.',
    time: '15 phút trước',
    icon: Footprints,
    color: 'text-amber-400 bg-amber-500/10 border-amber-500/20'
  }
];

export const NotiWidget: React.FC = () => {
  return (
    <div className="bg-gray-850/90 border border-gray-800 rounded-2xl p-4 space-y-3">
      <div className="flex items-center justify-between">
        <h4 className="font-semibold text-xs text-gray-200 flex items-center gap-1.5">
          <Bell className="w-3.5 h-3.5 text-pink-400" />
          <span>Thông Báo Tình Báo 24/7</span>
        </h4>
        <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
      </div>

      <div className="space-y-2">
        {RECENT_ALERTS.map((alert) => {
          const Icon = alert.icon;
          return (
            <div
              key={alert.id}
              className="p-2.5 rounded-xl bg-gray-900 border border-gray-800 hover:border-gray-700 transition-colors"
            >
              <div className="flex items-center justify-between mb-1">
                <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded border flex items-center gap-1 ${alert.color}`}>
                  <Icon className="w-3 h-3" />
                  {alert.title}
                </span>
                <span className="text-[10px] text-gray-500 font-mono">{alert.time}</span>
              </div>
              <p className="text-xs text-gray-300 leading-snug">{alert.desc}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
};
