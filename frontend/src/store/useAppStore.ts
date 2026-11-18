import { create } from 'zustand';

export interface IdolMember {
  id: number;
  pocket48_member_id: number;
  name_cn: string;
  name_vi: string;
  romaji: string;
  group: string;
  team: string;
  team_color: string;
  avatar_url: string;
  status: 'active' | 'graduated' | 'hiatus';
  units?: string[];
  roommates?: string[];
}

interface AppState {
  currentTheme: 'light' | 'dark';
  setTheme: (theme: 'light' | 'dark') => void;

  // VIP & Role state (for demo & live Supabase sync)
  isVip: boolean;
  isAdmin: boolean;
  setVip: (val: boolean) => void;
  setAdmin: (val: boolean) => void;

  // Oshi / Push filter
  pushedMemberIds: number[];
  togglePushMember: (memberId: number) => void;
  isPushed: (memberId: number) => boolean;

  // Selected live for player
  selectedLive: {
    liveId: string;
    title: string;
    member: string;
    videoUrl?: string;
    isVipOnly?: boolean;
  } | null;
  setSelectedLive: (live: AppState['selectedLive']) => void;
}

export const useAppStore = create<AppState>((set, get) => ({
  currentTheme: 'dark',
  setTheme: (theme) => set({ currentTheme: theme }),

  isVip: true, // Default to true in development for full feature preview
  isAdmin: true,
  setVip: (isVip) => set({ isVip }),
  setAdmin: (isAdmin) => set({ isAdmin }),

  pushedMemberIds: [677838], // Default tracking Song Xinran
  togglePushMember: (memberId) => {
    const current = get().pushedMemberIds;
    if (current.includes(memberId)) {
      set({ pushedMemberIds: current.filter((id) => id !== memberId) });
    } else {
      set({ pushedMemberIds: [...current, memberId] });
    }
  },
  isPushed: (memberId) => get().pushedMemberIds.includes(memberId),

  selectedLive: {
    liveId: 'live_demo_677838',
    title: 'Buổi tối cùng Nhiễm Nhiễm 🌸 (Đồng bộ Đạn mạc & Dịch VIP)',
    member: '宋昕冉 (Tống Hân Nhiễm)',
    videoUrl: 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4',
    isVipOnly: false
  },
  setSelectedLive: (selectedLive) => set({ selectedLive })
}));
