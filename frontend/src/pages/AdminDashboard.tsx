import React, { useState } from 'react';
import { ShieldCheck, UserCheck, Footprints, UserPlus } from 'lucide-react';
import { useAppStore } from '../store/useAppStore';

interface VipUser {
  id: string;
  email: string;
  name: string;
  isVip: boolean;
  grantedAt: string;
}

const SAMPLE_USERS: VipUser[] = [
  { id: 'usr_01', email: 'vip_fan1@gmail.com', name: 'Trần Văn Fan', isVip: true, grantedAt: '2026-11-10' },
  { id: 'usr_02', email: 'friend_test@gmail.com', name: 'Nguyễn Văn Bạn', isVip: true, grantedAt: '2026-11-12' },
  { id: 'usr_03', email: 'stan48_fan@gmail.com', name: 'Lê Fan Cứng', isVip: false, grantedAt: 'Chưa cấp' },
];

const SAMPLE_MASTER_FOOTPRINTS = [
  {
    time: '22:15:30',
    visitor: '孙芮 (Tôn Nhuế)',
    visitorId: 63556,
    roomOwner: '宋昕冉 (Tống Hân Nhiễm)',
    roomId: 'room_677838',
    status: 'Đã vào phòng'
  },
  {
    time: '21:04:10',
    visitor: '许佳琪 (Hứa Giai Kỳ)',
    visitorId: 63557,
    roomOwner: '戴萌 (Đới Manh)',
    roomId: 'room_63558',
    status: 'Đã vào phòng'
  },
  {
    time: '19:40:22',
    visitor: '宋昕冉 (Tống Hân Nhiễm)',
    visitorId: 677838,
    roomOwner: '孙芮 (Tôn Nhuế)',
    roomId: 'room_63556',
    status: 'Đã vào phòng'
  }
];

export const AdminDashboard: React.FC = () => {
  const { isVip, setVip } = useAppStore();
  const [users, setUsers] = useState<VipUser[]>(SAMPLE_USERS);
  const [newEmail, setNewEmail] = useState('');

  const handleGrantVip = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newEmail.trim()) return;

    const newUser: VipUser = {
      id: `usr_${Date.now()}`,
      email: newEmail.trim(),
      name: newEmail.split('@')[0],
      isVip: true,
      grantedAt: new Date().toISOString().split('T')[0]
    };
    setUsers([...users, newUser]);
    setNewEmail('');
  };

  const toggleUserVip = (userId: string) => {
    setUsers(users.map((u) => (u.id === userId ? { ...u, isVip: !u.isVip } : u)));
  };

  return (
    <div className="space-y-6">
      {/* Admin Title */}
      <div className="bg-gradient-to-r from-purple-950 via-gray-900 to-gray-900 border border-purple-800/40 rounded-2xl p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-6 h-6 text-purple-400" />
            <h1 className="text-2xl font-bold text-white">Cổng Quản Trị Hệ Thống (Admin Control Vault)</h1>
          </div>
          <p className="text-xs text-gray-400 mt-1">
            Quản lý quyền VIP người dùng, mở khóa Live bị xóa tự động và theo dõi ma trận dấu chân toàn bộ idol.
          </p>
        </div>

        {/* Global Demo Switch */}
        <div className="flex items-center gap-3 bg-gray-950/80 p-2 rounded-xl border border-purple-500/30">
          <span className="text-xs text-gray-300 font-medium">Chế độ Quyền Tài Khoản Bạn:</span>
          <button
            onClick={() => setVip(!isVip)}
            className={`px-3 py-1 rounded-lg text-xs font-bold transition-all ${
              isVip ? 'bg-amber-500 text-black shadow-lg shadow-amber-500/20' : 'bg-gray-800 text-gray-400'
            }`}
          >
            {isVip ? '👑 VIP: ĐANG BẬT' : 'FAN THƯỜNG'}
          </button>
        </div>
      </div>

      {/* Grid: VIP Granting & Master Footprints */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* VIP Access Management */}
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-white text-base flex items-center gap-2">
              <UserCheck className="w-5 h-5 text-amber-400" />
              <span>Phân Quyền VIP (Cấp Quyền Xem Live Bị Xóa & Dịch AI)</span>
            </h3>
            <span className="text-xs text-amber-400 bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">
              Supabase RLS
            </span>
          </div>

          {/* Form grant VIP */}
          <form onSubmit={handleGrantVip} className="flex gap-2">
            <input
              type="email"
              value={newEmail}
              onChange={(e) => setNewEmail(e.target.value)}
              placeholder="Nhập email user muốn cấp quyền VIP..."
              className="flex-1 bg-gray-950 border border-gray-700 rounded-xl px-4 py-2 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-purple-500"
            />
            <button
              type="submit"
              className="px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-md"
            >
              <UserPlus className="w-4 h-4" />
              <span>Cấp VIP</span>
            </button>
          </form>

          {/* Users List */}
          <div className="divide-y divide-gray-800 border border-gray-800 rounded-xl overflow-hidden bg-gray-950">
            {users.map((u) => (
              <div key={u.id} className="p-3.5 flex items-center justify-between hover:bg-gray-900/50">
                <div>
                  <h4 className="text-xs font-semibold text-white">{u.name}</h4>
                  <p className="text-[11px] text-gray-500 font-mono">{u.email}</p>
                </div>

                <div className="flex items-center gap-3">
                  <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                    u.isVip ? 'bg-amber-500/20 text-amber-400 border border-amber-500/40' : 'bg-gray-800 text-gray-500'
                  }`}>
                    {u.isVip ? 'VIP ĐƯỢC PHÉP' : 'CHẶN RLS'}
                  </span>
                  <button
                    onClick={() => toggleUserVip(u.id)}
                    className="text-xs text-gray-400 hover:text-white underline"
                  >
                    Đổi
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Master Footprint Radar Matrix */}
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-white text-base flex items-center gap-2">
              <Footprints className="w-5 h-5 text-pink-400" />
              <span>Ma Trận Dấu Chân Idol 24/7 (Master Footprint Radar)</span>
            </h3>
            <span className="text-xs text-pink-400 bg-pink-500/10 px-2 py-0.5 rounded border border-pink-500/20">
              Admin Realtime
            </span>
          </div>

          <div className="space-y-3">
            {SAMPLE_MASTER_FOOTPRINTS.map((fp, i) => (
              <div key={i} className="bg-gray-950 border border-gray-800/80 p-3.5 rounded-xl flex items-center justify-between">
                <div>
                  <div className="flex items-center gap-2 text-xs">
                    <span className="font-mono text-gray-400">{fp.time}</span>
                    <span className="text-pink-300 font-bold">{fp.visitor}</span>
                  </div>
                  <p className="text-[11px] text-gray-400 mt-1">
                    Đã ghé thăm túi phòng của: <strong className="text-gray-200">{fp.roomOwner}</strong>
                  </p>
                </div>

                <span className="text-[10px] bg-emerald-500/10 text-emerald-400 px-2 py-1 rounded-md border border-emerald-500/20 font-medium">
                  {fp.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
