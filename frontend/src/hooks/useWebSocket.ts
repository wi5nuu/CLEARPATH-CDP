import { useCallback, useEffect, useRef, useState } from 'react';
import { useAuthStore } from '../store/authStore';

export type WsStatus = 'connecting' | 'connected' | 'disconnected' | 'error';

export function useWebSocket() {
  const [messages, setMessages] = useState<any[]>([]);
  const [status, setStatus] = useState<WsStatus>('disconnected');
  const ws = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const reconnectAttempts = useRef(0);
  const isMounted = useRef(true);

  const token = useAuthStore((state) => state.token);

  const clearReconnectTimer = () => {
    if (reconnectTimer.current) {
      clearTimeout(reconnectTimer.current);
      reconnectTimer.current = null;
    }
  };

  const connect = useCallback(() => {
    if (!token || !isMounted.current) return;

    // Close any existing connection
    if (ws.current && ws.current.readyState !== WebSocket.CLOSED) {
      ws.current.close();
    }

    const wsUrl = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/api/v1/ws';
    setStatus('connecting');

    const socket = new WebSocket(`${wsUrl}?token=${token}`);
    ws.current = socket;

    socket.onopen = () => {
      if (!isMounted.current) return;
      console.log('[WS] Connected');
      setStatus('connected');
      reconnectAttempts.current = 0;
    };

    socket.onmessage = (event) => {
      if (!isMounted.current) return;
      try {
        const data = JSON.parse(event.data);
        setMessages((prev) => [...prev, data]);
      } catch (e) {
        console.error('[WS] Failed to parse message:', e);
      }
    };

    socket.onerror = () => {
      if (!isMounted.current) return;
      console.warn('[WS] Error encountered');
      setStatus('error');
    };

    socket.onclose = (event) => {
      if (!isMounted.current) return;
      console.log(`[WS] Disconnected (code: ${event.code})`);
      setStatus('disconnected');

      // Don't reconnect if closed intentionally (code 1000) or unauthorized (1008)
      if (event.code === 1000 || event.code === 1008 || !token) return;

      // Exponential backoff: 1s, 2s, 4s, 8s, max 30s
      const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 30000);
      reconnectAttempts.current += 1;
      console.log(`[WS] Reconnecting in ${delay / 1000}s (attempt ${reconnectAttempts.current})...`);

      reconnectTimer.current = setTimeout(() => {
        if (isMounted.current) connect();
      }, delay);
    };
  }, [token]);

  // Ping to keep connection alive every 30s
  useEffect(() => {
    if (status !== 'connected') return;
    const pingInterval = setInterval(() => {
      if (ws.current?.readyState === WebSocket.OPEN) {
        ws.current.send('ping');
      }
    }, 30_000);
    return () => clearInterval(pingInterval);
  }, [status]);

  // Connect/disconnect when token changes
  useEffect(() => {
    isMounted.current = true;

    if (token) {
      connect();
    } else {
      ws.current?.close(1000);
      setStatus('disconnected');
    }

    return () => {
      isMounted.current = false;
      clearReconnectTimer();
      ws.current?.close(1000);
    };
  }, [token, connect]);

  const sendMessage = useCallback((data: object) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(data));
    } else {
      console.warn('[WS] Cannot send — socket not open');
    }
  }, []);

  return { messages, status, sendMessage };
}
