import { createContext, useContext, useState, useCallback, useEffect, useRef } from 'react';
import { useAuth } from './AuthContext';
import { paymentsApi } from '../services/api';

const NotificationContext = createContext();

export function NotificationProvider({ children }) {
  const { user, isClient } = useAuth();
  const [pendingPayments, setPendingPayments] = useState([]);
  const [showNotification, setShowNotification] = useState(true);
  const wsRef = useRef(null);
  const pingIntervalRef = useRef(null);

  const refreshPendingPayments = useCallback(async () => {
    if (isClient && user?.id) {
      try {
        const response = await paymentsApi.getPending(user.id);
        setPendingPayments(response.data);
        // Show notification again if there are new pending payments
        if (response.data.length > 0) {
          setShowNotification(true);
        }
      } catch (error) {
        console.error('Error fetching pending payments:', error);
      }
    } else {
      setPendingPayments([]);
    }
  }, [user, isClient]);

  // Initial load and WebSocket connection
  useEffect(() => {
    if (!user?.id) return; // Don't connect if no user
    
    refreshPendingPayments();

    // Connect to WebSocket for real-time updates
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
    const wsUrl = apiUrl.replace('http://', 'ws://').replace('https://', 'wss://').replace('/api', '') + '/ws/frontend';
    
    const connectWebSocket = () => {
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        console.log('Notification: Connected to real-time updates');
        // Register current user immediately for online status tracking (for all user types)
        if (user?.id && ws.readyState === WebSocket.OPEN) {
          const registerMessage = { type: 'register', user_id: user.id };
          console.log('Notification: Sending register message', registerMessage);
          ws.send(JSON.stringify(registerMessage));
        }
      };
      
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          console.log('Notification: Received message', data.type);
          
          // Handle initial connection message - register user if not already registered
          if (data.type === 'connected' && user?.id && ws.readyState === WebSocket.OPEN) {
            const registerMessage = { type: 'register', user_id: user.id };
            console.log('Notification: Sending register message after connection', registerMessage);
            ws.send(JSON.stringify(registerMessage));
          }
          
          // Don't send ping on pong messages to avoid infinite loop
          if (data.type !== 'pong' && data.type !== 'connected' && user?.id && ws.readyState === WebSocket.OPEN) {
            // Send ping to update activity timestamp
            ws.send(JSON.stringify({ type: 'ping' }));
          }
          
          // Refresh pending payments when payment status changes
          if (data.type === 'payment') {
            refreshPendingPayments();
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      ws.onerror = (error) => {
        console.error('Notification WebSocket error:', error);
        // Don't log the full error object, just the message
        if (error.target && error.target.readyState === WebSocket.CLOSED) {
          console.log('Notification: WebSocket closed, will reconnect');
        }
      };
      
      ws.onclose = () => {
        if (pingIntervalRef.current) {
          clearInterval(pingIntervalRef.current);
          pingIntervalRef.current = null;
        }
        setTimeout(() => {
          if (wsRef.current?.readyState !== WebSocket.OPEN) {
            wsRef.current = connectWebSocket();
          }
        }, 3000);
      };
      
      return ws;
    };
    
    wsRef.current = connectWebSocket();
    
    // Send periodic ping to keep user active (every 30 seconds)
    pingIntervalRef.current = setInterval(() => {
      if (user?.id && wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'ping' }));
      }
    }, 30000);
    
    return () => {
      if (pingIntervalRef.current) {
        clearInterval(pingIntervalRef.current);
        pingIntervalRef.current = null;
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [user?.id, isClient]); // Reconnect when user.id changes

  const dismissNotification = () => {
    setShowNotification(false);
  };

  const pendingCount = pendingPayments.length;
  const pendingAmount = pendingPayments.reduce((sum, p) => sum + Number(p.amount), 0);

  return (
    <NotificationContext.Provider value={{
      pendingPayments,
      pendingCount,
      pendingAmount,
      showNotification,
      dismissNotification,
      refreshPendingPayments,
    }}>
      {children}
    </NotificationContext.Provider>
  );
}

export function useNotification() {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotification must be used within a NotificationProvider');
  }
  return context;
}

