import { useEffect, useState, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { zonesApi, placesApi, eventsApi, paymentsApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import { MapPin, ParkingCircle, Calendar, CreditCard, TrendingUp, Clock } from 'lucide-react';
import { formatCurrency, formatDateShort, formatDuration, calculateCurrentDuration } from '../utils/format';

export default function Dashboard() {
  const { user, isClient, isAdmin, isOperator } = useAuth();
  const [stats, setStats] = useState({
    zones: 0,
    places: 0,
    activeEvents: 0,
    totalRevenue: 0,
    todayEvents: 0,
    pendingPayments: 0,
  });
  const [recentEvents, setRecentEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const wsRef = useRef(null);
  const pingIntervalRef = useRef(null);

  useEffect(() => {
    loadDashboardData();
  }, [user, isClient]);

  useEffect(() => {
    if (!user) return; // Don't connect if no user
    
    // Connect to WebSocket for real-time updates
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
    const wsUrl = apiUrl.replace('http://', 'ws://').replace('https://', 'wss://').replace('/api', '') + '/ws/frontend';
    
    const connectWebSocket = () => {
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        console.log('Dashboard: Connected to real-time updates');
        // Register current user for online status tracking
        // Use setTimeout to ensure WebSocket is fully ready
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
          
          // Reload dashboard data when events or payments are updated
          if (data.type === 'parking_event' || data.type === 'payment') {
            loadDashboardData();
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
      
      ws.onclose = () => {
        if (pingIntervalRef.current) {
          clearInterval(pingIntervalRef.current);
          pingIntervalRef.current = null;
        }
        console.log('WebSocket disconnected, reconnecting in 3s...');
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

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      
      // For clients, filter data by user
      const userId = isClient ? user?.id : null;
      
      const [zonesRes, placesRes, eventsRes, paymentsRes] = await Promise.all([
        zonesApi.getAll(),
        placesApi.getAll(),
        eventsApi.getAll(userId),
        paymentsApi.getAll(null, userId),
      ]);

      const zones = zonesRes.data.length;
      const places = placesRes.data.length;
      const events = eventsRes.data;
      const payments = paymentsRes.data;

      const activeEvents = events.filter(e => !e.exitTime).length;
      const today = new Date().toISOString().split('T')[0];
      const todayEvents = events.filter(e => 
        e.entryTime?.startsWith(today)
      ).length;
      
      const completedPayments = payments.filter(p => p.paymentStatus === 'PAID');
      const totalRevenue = completedPayments.reduce((sum, p) => sum + parseFloat(p.amount), 0);
      const pendingPayments = payments.filter(p => p.paymentStatus === 'PENDING').length;

      setStats({
        zones,
        places,
        activeEvents,
        totalRevenue,
        todayEvents,
        pendingPayments,
      });

      // Get recent events
      const recent = events
        .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt))
        .slice(0, 5);
      setRecentEvents(recent);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка панели управления...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Панель управления</h1>
        <p className="mt-2 text-gray-600">Обзор вашей системы парковки</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Зоны парковки</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">{stats.zones}</p>
              </div>
              <div className="p-3 bg-primary-100 rounded-full">
                <MapPin className="w-8 h-8 text-primary-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Парковочные места</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">{stats.places}</p>
              </div>
              <div className="p-3 bg-green-100 rounded-full">
                <ParkingCircle className="w-8 h-8 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Активные события</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">{stats.activeEvents}</p>
              </div>
              <div className="p-3 bg-yellow-100 rounded-full">
                <Clock className="w-8 h-8 text-yellow-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Revenue card - only for Admin/Operator */}
        {!isClient && (
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">Общий доход</p>
                  <p className="mt-2 text-3xl font-bold text-gray-900">{formatCurrency(stats.totalRevenue)}</p>
                </div>
                <div className="p-3 bg-green-100 rounded-full">
                  <TrendingUp className="w-8 h-8 text-green-600" />
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">События сегодня</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">{stats.todayEvents}</p>
              </div>
              <div className="p-3 bg-blue-100 rounded-full">
                <Calendar className="w-8 h-8 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Ожидающие платежи</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">{stats.pendingPayments}</p>
              </div>
              <div className="p-3 bg-orange-100 rounded-full">
                <CreditCard className="w-8 h-8 text-orange-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Events */}
      <Card>
        <CardHeader>
          <CardTitle>Последние события парковки</CardTitle>
        </CardHeader>
        <CardContent>
          {recentEvents.length === 0 ? (
            <p className="text-gray-500 text-center py-8">Событий пока нет</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      ID события
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      ID места
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Время въезда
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
                  {recentEvents.map((event) => (
                    <tr key={event.id}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        #{event.id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        Место {event.placeId}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {formatDateShort(event.entryTime)}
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
          )}
        </CardContent>
      </Card>
    </div>
  );
}

