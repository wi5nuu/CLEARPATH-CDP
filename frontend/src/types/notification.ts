export interface Notification {
  id: string;
  user_id: string;
  type: 'INFO' | 'SUCCESS' | 'WARNING' | 'ERROR';
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}
