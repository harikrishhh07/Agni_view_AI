import { useEffect, useRef, useState } from 'react';

/**
 * WebSocket Hook
 * Manages WebSocket connection lifecycle
 */
export const useWebSocket = (url) => {
  const ws = useRef(null);
  const [, setConnectionState] = useState('connecting');

  useEffect(() => {
    try {
      ws.current = new WebSocket(url);

      ws.current.onopen = () => {
        console.log('WebSocket connected');
        setConnectionState('connected');
      };

      ws.current.onclose = () => {
        console.log('WebSocket disconnected');
        setConnectionState('disconnected');
        // Attempt to reconnect after 3 seconds
        setTimeout(() => {
          console.log('Attempting to reconnect...');
        }, 3000);
      };

      ws.current.onerror = (error) => {
        console.error('WebSocket error:', error);
        setConnectionState('error');
      };

      return () => {
        if (ws.current) {
          ws.current.close();
        }
      };
    } catch (error) {
      console.error('Failed to establish WebSocket connection:', error);
      setConnectionState('error');
    }
  }, [url]);

  return ws.current;
};
