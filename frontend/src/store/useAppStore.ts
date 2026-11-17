import { create } from 'zustand';

interface AppState {
  currentTheme: 'light' | 'dark';
  setTheme: (theme: 'light' | 'dark') => void;
}

export const useAppStore = create<AppState>((set) => ({
  currentTheme: 'dark',
  setTheme: (theme) => set({ currentTheme: theme }),
}));

