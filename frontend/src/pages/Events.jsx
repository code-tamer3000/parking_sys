import { useEffect, useState, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { eventsApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import { Calendar, Clock, MapPin } from 'lucide-react';
import { formatDate, formatDuration, formatTimeAgo, calculateCurrentDuration } from '../utils/format';

export default function Events() {
  const { user, isClient } = useAuth();
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updateCounter, setUpdateCounter] = useState(0);
  const wsRef = useRef(null);
  const pingIntervalRef = useRef(null);

  useEffect(() => {
    loadEvents();
  }, [user]);

  // WebSocket for real-time updates
  useEffect(() => {
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
    const wsUrl = apiUrl.replace('http://', 'ws://').replace('https://', 'wss://').replace('/api', '') + '/ws/frontend';
    
    const connectWebSocket = () => {
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        // Register current user for online status tracking
        setTimeout(() => {
          if (user?.id && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'register', user_id: user.id }));
          }
        }, 100);
      };
      
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          // Update user activity by sending ping (for online status tracking)
          if (user?.id && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'ping' }));
          }
          
          if (data.type === 'parking_event') {
            loadEvents();
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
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
  }, [user?.id]); // Reconnect when user.id changes

  // Update active event durations every 5 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      setUpdateCounter(prev => prev + 1);
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const loadEvents = async () => {
    try {
      setLoading(true);
      // For CLIENT users, filter by their user ID
      const userId = isClient ? user?.id : null;
      const response = await eventsApi.getAll(userId);
      setEvents(response.data);
    } catch (error) {
      console.error('Error loading events:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка событий...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">
          {isClient ? 'Мои события' : 'События парковки'}
        </h1>
        <p className="mt-2 text-gray-600">
          {isClient ? 'Просмотр ваших событий парковки' : 'Просмотр всех событий парковки и их деталей'}
        </p>
      </div>

      {events.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <Calendar className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">События не найдены</h3>
            <p className="text-gray-500">События парковки появятся здесь, когда автомобили будут въезжать и выезжать.</p>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>{isClient ? 'Мои события' : 'Все события'}</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Парковочная зона
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      ID события
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Пользователь
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Автомобиль
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Место
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Время въезда
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Время выезда
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Длительность
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Статус
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {events.map((event) => (
                    <tr key={event.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {event.zoneName || '-'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        #{event.id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {event.userName || `Пользователь ${event.userId}`}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {event.carLicensePlate || `Автомобиль ${event.carId}`}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <div className="flex items-center">
                          <MapPin className="w-4 h-4 mr-1" />
                          Место {event.placeId}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <div className="flex items-center">
                          <Clock className="w-4 h-4 mr-1" />
                          {formatTimeAgo(event.entryTime)}
                        </div>
                        <div className="text-xs text-gray-400 mt-1">
                          {formatDate(event.entryTime)}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {event.exitTime ? (
                          <>
                            <div className="flex items-center">
                              <Clock className="w-4 h-4 mr-1" />
                              {formatTimeAgo(event.exitTime)}
                            </div>
                            <div className="text-xs text-gray-400 mt-1">
                              {formatDate(event.exitTime)}
                            </div>
                          </>
                        ) : (
                          <span className="text-gray-400">-</span>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {event.exitTime 
                          ? (event.duration ? formatDuration(event.duration) : '-')
                          : (() => {
                              const currentDuration = calculateCurrentDuration(event.entryTime);
                              return currentDuration ? formatDuration(currentDuration) : '-';
                            })()
                        }
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          event.exitTime 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-yellow-100 text-yellow-800'
                        }`}>
                          {event.exitTime ? 'Завершено' : 'Активно'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

