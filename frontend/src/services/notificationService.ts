import api from './api';

export const notificationService = {
  getNotifications: async () => {
    const response = await api.get('/notifications/');
    return response.data;
  },
  
  markAsRead: async (id: string) => {
    const response = await api.patch(`/notifications/read/${id}`);
    return response.data;
  },
  
  clearAll: async () => {
    const response = await api.delete('/notifications/clear');
    return response.data;
  }
};
