import { create } from 'zustand';

interface NotificationState {
  notifications: any[];
  unreadCount: number;
}

export const useNotificationStore = create<NotificationState>(() => ({
  notifications: [],
  unreadCount: 0,
}));
