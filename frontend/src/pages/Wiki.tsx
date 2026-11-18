import React, { useState, useMemo } from 'react';
import { Search, Filter, Sparkles, BookOpen } from 'lucide-react';
import { MemberCard } from '../components/MemberCard';
import { IdolMember } from '../store/useAppStore';

const SAMPLE_MEMBERS: IdolMember[] = [
  {
    id: 1,
    pocket48_member_id: 677838,
    name_cn: '宋昕冉',
    name_vi: 'Tống Hân Nhiễm',
    romaji: 'Song Xinran',
    group: 'SNH48',
    team: 'Team X',
    team_color: '#b2cb00',
    avatar_url: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=300&q=80',
    status: 'active',
    roommates: ['Tôn Nhuế'],
    units: ['Khúc Hát Hoa Cúc', 'Giai Điệu Đêm']
  },
  {
    id: 2,
    pocket48_member_id: 63556,
    name_cn: '孙芮',
    name_vi: 'Tôn Nhuế',
    romaji: 'Sun Rui',
    group: 'SNH48',
    team: 'Team SII',
    team_color: '#009fe8',
    avatar_url: 'https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&w=300&q=80',
    status: 'active',
    roommates: ['Tống Hân Nhiễm'],
    units: ['Monster', 'Lá Bài Đen']
  },
  {
    id: 3,
    pocket48_member_id: 63557,
    name_cn: '许佳琪',
    name_vi: 'Hứa Giai Kỳ',
    romaji: 'Xu Jiaqi',
    group: 'SNH48',
    team: 'Team SII',
    team_color: '#009fe8',
    avatar_url: 'https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&w=300&q=80',
    status: 'active',
    units: ['7SENSES', 'Spy']
  },
  {
    id: 4,
    pocket48_member_id: 63558,
    name_cn: '戴萌',
    name_vi: 'Đới Manh',
    romaji: 'Dai Meng',
    group: 'SNH48',
    team: 'Team SII',
    team_color: '#009fe8',
    avatar_url: 'https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?auto=format&fit=crop&w=300&q=80',
    status: 'active',
    units: ['7SENSES', 'Bạch Dạ']
  },
  {
    id: 5,
    pocket48_member_id: 63559,
    name_cn: '莫寒',
    name_vi: 'Mạc Hàn',
    romaji: 'Mo Han',
    group: 'SNH48',
    team: 'Team SII',
    team_color: '#009fe8',
    avatar_url: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=300&q=80',
    status: 'active',
    units: ['Blue Rose']
  },
  {
    id: 6,
    pocket48_member_id: 63560,
    name_cn: '段艺璇',
    name_vi: 'Đoàn Nghệ Tuyền',
    romaji: 'Duan Yixuan',
    group: 'SNH48',
    team: 'Team NII',
    team_color: '#ae1987',
    avatar_url: 'https://images.unsplash.com/photo-1529626455594-4ff0802cfb7e?auto=format&fit=crop&w=300&q=80',
    status: 'active',
    units: ['Ánh Sáng Đầu Tiên']
  }
];

export const Wiki: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedGroup, setSelectedGroup] = useState<string>('ALL');
  const [selectedTeam, setSelectedTeam] = useState<string>('ALL');

  const filteredMembers = useMemo(() => {
    return SAMPLE_MEMBERS.filter((m) => {
      const matchGroup = selectedGroup === 'ALL' || m.group === selectedGroup;
      const matchTeam = selectedTeam === 'ALL' || m.team === selectedTeam;
      const q = searchQuery.toLowerCase();
      const matchSearch =
        !q ||
        m.name_cn.toLowerCase().includes(q) ||
        m.name_vi.toLowerCase().includes(q) ||
        m.romaji.toLowerCase().includes(q);
      return matchGroup && matchTeam && matchSearch;
    });
  }, [searchQuery, selectedGroup, selectedTeam]);

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-gray-900 via-gray-800 to-gray-900 border border-gray-800 rounded-2xl p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-pink-500" />
            <span>Bách Khoa Toàn Thư SNH48 Group (Idol Wiki)</span>
          </h1>
          <p className="text-sm text-gray-400 mt-1">
            Tra cứu hồ sơ thành viên, sơ đồ quan hệ (Knowledge Graph), unit biểu diễn và bạn cùng phòng.
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs text-pink-400 bg-pink-500/10 px-3 py-1.5 rounded-lg border border-pink-500/20">
          <Sparkles className="w-4 h-4" />
          <span>Tổng số: {SAMPLE_MEMBERS.length} Idol trong dữ liệu</span>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-gray-900/90 border border-gray-800 rounded-2xl p-4 space-y-4">
        <div className="flex flex-col md:flex-row gap-3">
          {/* Search Input */}
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3.5 top-3 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Tìm kiếm theo Tên tiếng Trung, Hán Việt, Romaji (VD: 宋昕冉, Nhiễm Nhiễm, Song Xinran)..."
              className="w-full bg-gray-950 border border-gray-700/80 rounded-xl pl-10 pr-4 py-2 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-pink-500"
            />
          </div>

          {/* Group Filter */}
          <div className="flex items-center space-x-1.5 overflow-x-auto pb-1 md:pb-0">
            {['ALL', 'SNH48', 'GNZ48', 'BEJ48', 'CKG48', 'CGT48'].map((g) => (
              <button
                key={g}
                onClick={() => setSelectedGroup(g)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-colors ${
                  selectedGroup === g
                    ? 'bg-pink-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:text-gray-200 hover:bg-gray-750'
                }`}
              >
                {g}
              </button>
            ))}
          </div>
        </div>

        {/* Team Sub-filter */}
        <div className="flex items-center gap-2 pt-2 border-t border-gray-800/60 overflow-x-auto text-xs">
          <Filter className="w-3.5 h-3.5 text-gray-400" />
          <span className="text-gray-400 font-medium">Team:</span>
          {['ALL', 'Team SII', 'Team NII', 'Team HII', 'Team X'].map((t) => (
            <button
              key={t}
              onClick={() => setSelectedTeam(t)}
              className={`px-2.5 py-1 rounded-md transition-colors ${
                selectedTeam === t
                  ? 'bg-gray-700 text-white font-medium border border-gray-600'
                  : 'text-gray-400 hover:text-gray-200'
              }`}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      {/* Members Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-5">
        {filteredMembers.map((member) => (
          <MemberCard key={member.id} member={member} />
        ))}
      </div>

      {filteredMembers.length === 0 && (
        <div className="text-center py-12 text-gray-500 bg-gray-900/40 rounded-2xl border border-gray-800">
          Không tìm thấy thành viên nào khớp với điều kiện tìm kiếm.
        </div>
      )}
    </div>
  );
};

export default Wiki;
