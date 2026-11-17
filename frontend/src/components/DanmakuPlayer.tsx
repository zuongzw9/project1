import React from 'react';

interface DanmakuPlayerProps {
  videoUrl?: string;
}

export const DanmakuPlayer: React.FC<DanmakuPlayerProps> = ({ videoUrl }) => {
  return (
    <div className="relative w-full aspect-video bg-black rounded-lg overflow-hidden flex items-center justify-center text-white">
      {videoUrl ? (
        <video src={videoUrl} controls className="w-full h-full" />
      ) : (
        <div className="text-gray-400">Danmaku Player Placeholder</div>
      )}
    </div>
  );
};

