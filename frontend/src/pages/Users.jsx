import { useEffect, useState, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { usersApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import Button from '../components/Button';
import { Plus, Users as UsersIcon, Edit, Trash2, Mail, Phone, Car, ChevronDown, ChevronUp } from 'lucide-react';
import { formatDate } from '../utils/format';

export default function Users() {
  const { isOperator, user } = useAuth();
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expandedUsers, setExpandedUsers] = useState(new Set());
  const wsRef = useRef(null);
  const pingIntervalRef = useRef(null);

  useEffect(() => {
    loadUsers();
    
    if (!user?.id) return; // Don't connect if no user
    
    // Connect to WebSocket for real-time user status updates
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
    const wsUrl = apiUrl.replace('http://', 'ws://').replace('https://', 'wss://').replace('/api', '') + '/ws/frontend';
    
    const connectWebSocket = () => {
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        console.log('Users: Connected to real-time updates');
        // Register current user
        setTimeout(() => {
          if (user?.id && ws.readyState === WebSocket.OPEN) {
            const registerMessage = { type: 'register', user_id: user.id };
            console.log('Users: Sending register message', registerMessage);
            ws.send(JSON.stringify(registerMessage));
            // Reload users once to get initial online status (silently, without loading indicator)
            setTimeout(() => loadUsers(true), 1000);
          }
        }, 100);
      };
      
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          // Update user activity by sending ping (for online status tracking)
          // Don't send ping on pong messages to avoid infinite loop
          if (data.type !== 'pong' && user?.id && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'ping' }));
          }
          
          if (data.type === 'user_status') {
            // Update user online status in real-time
            console.log('Users: Received user_status update', data);
            setUsers(prevUsers => 
              prevUsers.map(u => 
                u.id === data.user_id 
                  ? { ...u, isOnline: data.action === 'online' }
                  : u
              )
            );
          } else if (data.type === 'connected') {
            // When WebSocket connects, reload users once to get current status (silently)
            setTimeout(() => loadUsers(true), 1000);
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

  const loadUsers = async (silent = false) => {
    try {
      if (!silent) {
        setLoading(true);
      }
      const response = await usersApi.getAll();
      if (!silent) {
        console.log('Users: Loaded users with statuses', response.data.map(u => ({ id: u.id, username: u.username, isOnline: u.isOnline })));
      }
      setUsers(response.data);
    } catch (error) {
      console.error('Error loading users:', error);
    } finally {
      if (!silent) {
        setLoading(false);
      }
    }
  };

  const toggleUserCars = (userId) => {
    const newExpanded = new Set(expandedUsers);
    if (newExpanded.has(userId)) {
      newExpanded.delete(userId);
    } else {
      newExpanded.add(userId);
    }
    setExpandedUsers(newExpanded);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка пользователей...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Пользователи</h1>
          <p className="mt-2 text-gray-600">Управление пользователями системы и их аккаунтами</p>
        </div>
        {!isOperator && (
          <Button>
            <Plus className="w-4 h-4 mr-2" />
            Добавить пользователя
          </Button>
        )}
      </div>

      {users.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <UsersIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Пользователи не найдены</h3>
            <p className="text-gray-500 mb-4">Начните с создания первого пользователя.</p>
            {!isOperator && (
              <Button>
                <Plus className="w-4 h-4 mr-2" />
                Добавить пользователя
              </Button>
            )}
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Все пользователи</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Пользователь
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Контакты
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Роль
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Статус
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Автомобили
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Создан
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Действия
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {users.map((user) => (
                    <tr key={user.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {user.firstName} {user.lastName}
                          </div>
                          <div className="text-sm text-gray-500">@{user.username}</div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm text-gray-500">
                          <div className="flex items-center mb-1">
                            <Mail className="w-4 h-4 mr-2" />
                            {user.email}
                          </div>
                          {user.phoneNumber && (
                            <div className="flex items-center">
                              <Phone className="w-4 h-4 mr-2" />
                              {user.phoneNumber}
                            </div>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-blue-100 text-blue-800">
                          {user.role}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          user.isOnline 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-gray-100 text-gray-800'
                        }`}>
                          {user.isOnline ? 'Активен' : 'Неактивен'}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-500">
                        {user.cars && user.cars.length > 0 ? (
                          <div>
                            <button
                              onClick={() => toggleUserCars(user.id)}
                              className="flex items-center gap-1 text-primary-600 hover:text-primary-800"
                            >
                              <Car className="w-4 h-4" />
                              <span>{user.cars.length} {user.cars.length === 1 ? 'автомобиль' : 'автомобилей'}</span>
                              {expandedUsers.has(user.id) ? (
                                <ChevronUp className="w-4 h-4" />
                              ) : (
                                <ChevronDown className="w-4 h-4" />
                              )}
                            </button>
                            {expandedUsers.has(user.id) && (
                              <div className="mt-2 ml-5 space-y-1">
                                {user.cars.map((car) => (
                                  <div key={car.id} className="text-xs bg-gray-50 p-2 rounded">
                                    <div className="font-medium">{car.licensePlate}</div>
                                    <div className="text-gray-500">
                                      {car.make} {car.model} {car.year && `(${car.year})`}
                                    </div>
                                    {car.color && (
                                      <div className="text-gray-400">Цвет: {car.color}</div>
                                    )}
                                  </div>
                                ))}
                              </div>
                            )}
                          </div>
                        ) : (
                          <span className="text-gray-400">Нет автомобилей</span>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {formatDate(user.createdAt)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        <div className="flex items-center gap-2">
                          <button className="text-primary-600 hover:text-primary-800">
                            <Edit className="w-4 h-4" />
                          </button>
                          <button className="text-red-600 hover:text-red-800">
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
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

