import React from 'react';

interface MemberCardProps {
  name: string;
  team: string;
  avatarUrl?: string;
}

export const MemberCard: React.FC<MemberCardProps> = ({ name, team, avatarUrl }) => {
  return (
    <div className="border border-gray-200 dark:border-gray-700 rounded-xl p-4 shadow-sm bg-white dark:bg-gray-800">
      <div className="w-16 h-16 rounded-full bg-gray-200 overflow-hidden mb-3 mx-auto">
        {avatarUrl && <img src={avatarUrl} alt={name} className="w-full h-full object-cover" />}
      </div>
      <h3 className="font-semibold text-center text-lg">{name}</h3>
      <p className="text-sm text-center text-gray-500">{team}</p>
    </div>
  );
};

