import { useEffect, useState, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { carsApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import Button from '../components/Button';
import { Plus, Car, Edit, Trash2 } from 'lucide-react';

export default function Cars() {
  const { user, isClient, isOperator } = useAuth();
  const [cars, setCars] = useState([]);
  const [loading, setLoading] = useState(true);
  const wsRef = useRef(null);
  const pingIntervalRef = useRef(null);

  useEffect(() => {
    loadCars();
  }, [user]);

  // WebSocket for online status tracking
  useEffect(() => {
    if (!user?.id) return; // Don't connect if no user
    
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
  }, [user?.id]);

  const loadCars = async () => {
    try {
      setLoading(true);
      let response;
      
      if (isClient) {
        // For CLIENT users, get only their cars
        response = await carsApi.getUserCars(user?.id);
      } else {
        // For ADMIN/OPERATOR, get all cars
        response = await carsApi.getAll();
      }
      
      setCars(response.data);
    } catch (error) {
      console.error('Error loading cars:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка автомобилей...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">{isClient ? 'Мои автомобили' : 'Автомобили'}</h1>
          <p className="mt-2 text-gray-600">{isClient ? 'Ваши зарегистрированные транспортные средства' : 'Управление зарегистрированными транспортными средствами'}</p>
        </div>
        {!isClient && (
          <Button>
            <Plus className="w-4 h-4 mr-2" />
            Добавить автомобиль
          </Button>
        )}
      </div>

      {cars.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <Car className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Автомобили не найдены</h3>
            <p className="text-gray-500 mb-4">{isClient ? 'У вас пока нет зарегистрированных автомобилей.' : 'Начните с регистрации вашего первого автомобиля.'}</p>
            {!isClient && (
              <Button>
                <Plus className="w-4 h-4 mr-2" />
                Добавить автомобиль
              </Button>
            )}
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Все автомобили</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Номерной знак
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Марка
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Модель
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Цвет
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Год
                    </th>
                    {!isOperator && (
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Действия
                      </th>
                    )}
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {cars.map((car) => (
                    <tr key={car.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <Car className="w-5 h-5 text-primary-600 mr-2" />
                          <span className="text-sm font-medium text-gray-900">{car.licensePlate}</span>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {car.make || '-'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {car.model || '-'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {car.color || '-'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {car.year || '-'}
                      </td>
                      {!isOperator && (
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
                      )}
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

