import React from 'react';
import { Heart, Users } from 'lucide-react';
import { IdolMember, useAppStore } from '../store/useAppStore';

interface MemberCardProps {
  member: IdolMember;
}

export const MemberCard: React.FC<MemberCardProps> = ({ member }) => {
  const { isPushed, togglePushMember } = useAppStore();
  const pushed = isPushed(member.pocket48_member_id);

  return (
    <div className="bg-gray-800/80 border border-gray-700/60 hover:border-pink-500/50 rounded-2xl p-4 transition-all duration-300 hover:shadow-lg hover:shadow-pink-500/5 flex flex-col justify-between group">
      <div>
        {/* Top: Team and Push button */}
        <div className="flex items-center justify-between mb-3">
          <span
            className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full text-white"
            style={{ backgroundColor: member.team_color || '#ae1987' }}
          >
            {member.team}
          </span>

          <button
            onClick={() => togglePushMember(member.pocket48_member_id)}
            title={pushed ? 'Đang ủng hộ (Click để hủy)' : 'Bấm để Push Idol'}
            className={`p-1.5 rounded-full transition-all ${
              pushed
                ? 'bg-pink-500 text-white shadow-md shadow-pink-500/30'
                : 'bg-gray-700/60 text-gray-400 hover:text-pink-400 hover:bg-gray-700'
            }`}
          >
            <Heart className={`w-3.5 h-3.5 ${pushed ? 'fill-current' : ''}`} />
          </button>
        </div>

        {/* Avatar */}
        <div className="relative w-20 h-20 mx-auto mb-3">
          <div className="w-full h-full rounded-full overflow-hidden border-2 border-gray-700 group-hover:border-pink-400 transition-colors bg-gray-900">
            <img
              src={member.avatar_url || 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=250&q=80'}
              alt={member.name_cn}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform"
            />
          </div>
          {pushed && (
            <span className="absolute bottom-0 right-0 bg-pink-500 text-[10px] text-white font-bold px-1.5 py-0.2 rounded-full border border-gray-900">
              Oshi
            </span>
          )}
        </div>

        {/* Names */}
        <div className="text-center">
          <h3 className="font-bold text-white text-base tracking-wide">{member.name_cn}</h3>
          <p className="text-xs text-pink-400 font-medium">{member.name_vi}</p>
          <p className="text-[11px] text-gray-500 font-mono mt-0.5">{member.romaji}</p>
        </div>

        {/* Units & Roommates (Knowledge Graph) */}
        {(member.units?.length || member.roommates?.length) ? (
          <div className="mt-3 pt-3 border-t border-gray-700/50 text-[11px] text-gray-400 space-y-1">
            {member.roommates && (
              <div className="flex items-center gap-1 text-gray-400">
                <Users className="w-3 h-3 text-sky-400" />
                <span>Cùng phòng: <strong className="text-gray-200">{member.roommates.join(', ')}</strong></span>
              </div>
            )}
            {member.units && (
              <div className="text-[10px] text-gray-400 truncate">
                Unit: <span className="text-pink-300">{member.units.join(' • ')}</span>
              </div>
            )}
          </div>
        ) : null}
      </div>

      {/* Footer status */}
      <div className="mt-4 pt-2 flex items-center justify-between text-[11px] text-gray-500 border-t border-gray-700/30">
        <span>Group: {member.group}</span>
        <span className="capitalize text-emerald-400 font-medium flex items-center gap-1">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
          {member.status}
        </span>
      </div>
    </div>
  );
};
