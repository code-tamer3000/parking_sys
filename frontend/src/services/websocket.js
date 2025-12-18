class WebSocketService {
  constructor() {
    this.connections = new Map();
    this.listeners = new Map();
  }

  connect(endpoint, onMessage) {
    const wsUrl = `ws://localhost:8000${endpoint}`;
    
    if (this.connections.has(endpoint)) {
      return this.connections.get(endpoint);
    }

    const ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
      console.log(`WebSocket connected: ${endpoint}`);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (onMessage) {
          onMessage(data);
        }
        // Notify all listeners for this endpoint
        const listeners = this.listeners.get(endpoint) || [];
        listeners.forEach(listener => listener(data));
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    ws.onerror = (error) => {
      console.error(`WebSocket error on ${endpoint}:`, error);
    };

    ws.onclose = () => {
      console.log(`WebSocket disconnected: ${endpoint}`);
      this.connections.delete(endpoint);
    };

    this.connections.set(endpoint, ws);
    return ws;
  }

  subscribe(endpoint, callback) {
    if (!this.listeners.has(endpoint)) {
      this.listeners.set(endpoint, []);
    }
    this.listeners.get(endpoint).push(callback);

    // Return unsubscribe function
    return () => {
      const listeners = this.listeners.get(endpoint) || [];
      const index = listeners.indexOf(callback);
      if (index > -1) {
        listeners.splice(index, 1);
      }
    };
  }

  disconnect(endpoint) {
    const ws = this.connections.get(endpoint);
    if (ws) {
      ws.close();
      this.connections.delete(endpoint);
    }
  }

  disconnectAll() {
    this.connections.forEach((ws) => ws.close());
    this.connections.clear();
    this.listeners.clear();
  }
}

export default new WebSocketService();

