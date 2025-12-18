import { useEffect, useState, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { placesApi, placesApiWithDevices, zonesApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import { MapPin, Wifi, WifiOff, Camera, CameraOff, AlertCircle } from 'lucide-react';

export default function Map() {
  const { user, isAdmin, isOperator } = useAuth();
  const [places, setPlaces] = useState([]);
  const [zones, setZones] = useState([]);
  const [selectedZone, setSelectedZone] = useState('');
  const [loading, setLoading] = useState(true);
  const wsRef = useRef(null);
  const pingIntervalRef = useRef(null);

  useEffect(() => {
    loadZones();
    loadPlaces();
  }, [selectedZone]);
  
  // WebSocket for real-time updates
  useEffect(() => {
    if (!user?.id) return; // Don't connect if no user
    
    // Connect to WebSocket for real-time updates
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
    const wsUrl = apiUrl.replace('http://', 'ws://').replace('https://', 'wss://').replace('/api', '') + '/ws/frontend';
    
    const connectWebSocket = () => {
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        console.log('Map: Connected to real-time updates');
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
          
          if (data.type === 'device_status') {
            // Update device status in real-time
            setPlaces(prevPlaces => 
              prevPlaces.map(place => {
                if (data.device_type === 'sensor' && place.sensor?.sensorCode === data.sensor_code) {
                  return {
                    ...place,
                    sensor: { ...place.sensor, status: data.status }
                  };
                }
                if (data.device_type === 'camera' && place.camera?.cameraCode === data.camera_code) {
                  return {
                    ...place,
                    camera: { ...place.camera, status: data.status }
                  };
                }
                return place;
              })
            );
          } else if (data.type === 'parking_event') {
            // Reload places when parking events occur (to update reserved status)
            loadPlaces();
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
        console.log('Map: WebSocket disconnected, reconnecting...');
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
  }, [isAdmin, isOperator, user?.id]); // Reconnect when user.id changes

  const loadZones = async () => {
    try {
      const response = await zonesApi.getAll();
      setZones(response.data);
    } catch (error) {
      console.error('Error loading zones:', error);
    }
  };

  const loadPlaces = async () => {
    try {
      setLoading(true);
      let response;
      if (isAdmin || isOperator) {
        // Load places with device information
        response = await placesApiWithDevices.getAll(selectedZone || null);
      } else {
        // Load places without device information for regular users
        response = await placesApi.getAll(selectedZone || null);
      }
      setPlaces(response.data);
    } catch (error) {
      console.error('Error loading places:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'ACTIVE':
        return 'bg-green-100 text-green-800';
      case 'INACTIVE':
        return 'bg-gray-100 text-gray-800';
      case 'MAINTENANCE':
        return 'bg-yellow-100 text-yellow-800';
      case 'ERROR':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getPlaceColor = (place) => {
    if (place.isReserved) return 'bg-blue-200 border-blue-400';
    if (place.placeType === 'PREMIUM') return 'bg-yellow-200 border-yellow-400';
    if (place.placeType === 'HANDICAP') return 'bg-purple-200 border-purple-400';
    if (place.placeType === 'ELECTRIC_CHARGING') return 'bg-green-200 border-green-400';
    return 'bg-gray-200 border-gray-400';
  };

  if (loading && places.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка карты...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Карта парковки</h1>
          <p className="mt-2 text-gray-600">
            {isAdmin || isOperator 
              ? 'Просмотр парковочных мест с информацией о датчиках и камерах'
              : 'Просмотр доступных парковочных мест'}
          </p>
        </div>
      </div>

      {/* Filter */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center gap-4">
            <label className="text-sm font-medium text-gray-700">Фильтр по зоне:</label>
            <select
              value={selectedZone}
              onChange={(e) => setSelectedZone(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="">Все зоны</option>
              {zones.map((zone) => (
                <option key={zone.id} value={zone.id}>
                  {zone.name}
                </option>
              ))}
            </select>
          </div>
        </CardContent>
      </Card>

      {/* Map Grid */}
      {places.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <MapPin className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Места не найдены</h3>
            <p className="text-gray-500">В выбранной зоне нет доступных парковочных мест.</p>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Схема парковочных мест</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-4 md:grid-cols-8 lg:grid-cols-12 gap-3">
              {places.map((place) => (
                <div
                  key={place.id}
                  className={`relative p-3 rounded-lg border-2 ${getPlaceColor(place)} transition-all hover:shadow-lg cursor-pointer`}
                >
                  <div className="text-center">
                    <div className="font-bold text-sm mb-1">{place.placeNumber}</div>
                    <div className="text-xs opacity-75">{place.placeType}</div>
                  </div>
                  
                  {/* Device Status Indicators (only for Admin/Operator) */}
                  {(isAdmin || isOperator) && (
                    <div className="absolute top-1 right-1 flex gap-1">
                      {place.sensor ? (
                        <div className="relative group">
                          {place.sensor.status === 'ACTIVE' ? (
                            <Wifi className="w-4 h-4 text-green-600" />
                          ) : (
                            <WifiOff className="w-4 h-4 text-red-600" />
                          )}
                          <div className="absolute bottom-full right-0 mb-2 hidden group-hover:block bg-gray-900 text-white text-xs rounded py-1 px-2 whitespace-nowrap z-10">
                            Датчик: {place.sensor.sensorCode} ({place.sensor.status})
                          </div>
                        </div>
                      ) : (
                        <AlertCircle className="w-4 h-4 text-gray-400" />
                      )}
                      {place.camera ? (
                        <div className="relative group">
                          {place.camera.status === 'ACTIVE' ? (
                            <Camera className="w-4 h-4 text-green-600" />
                          ) : (
                            <CameraOff className="w-4 h-4 text-red-600" />
                          )}
                          <div className="absolute bottom-full right-0 mb-2 hidden group-hover:block bg-gray-900 text-white text-xs rounded py-1 px-2 whitespace-nowrap z-10">
                            Камера: {place.camera.cameraCode} ({place.camera.status})
                          </div>
                        </div>
                      ) : (
                        <AlertCircle className="w-4 h-4 text-gray-400" />
                      )}
                    </div>
                  )}

                  {place.isReserved && (
                    <div className="absolute bottom-1 left-1 right-1 text-xs text-center bg-blue-500 text-white rounded px-1">
                      Занято
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Legend */}
            <div className="mt-6 pt-6 border-t border-gray-200">
              <h3 className="text-sm font-medium text-gray-700 mb-3">Условные обозначения</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                <div className="flex items-center gap-2">
                  <div className="w-6 h-6 bg-gray-200 border-2 border-gray-400 rounded"></div>
                  <span>Стандартное</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-6 h-6 bg-yellow-200 border-2 border-yellow-400 rounded"></div>
                  <span>Премиум</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-6 h-6 bg-purple-200 border-2 border-purple-400 rounded"></div>
                  <span>Для инвалидов</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-6 h-6 bg-green-200 border-2 border-green-400 rounded"></div>
                  <span>Электрозарядка</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-6 h-6 bg-blue-200 border-2 border-blue-400 rounded"></div>
                  <span>Занято</span>
                </div>
                {(isAdmin || isOperator) && (
                  <>
                    <div className="flex items-center gap-2">
                      <Wifi className="w-4 h-4 text-green-600" />
                      <span>Датчик активен</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Camera className="w-4 h-4 text-green-600" />
                      <span>Камера активна</span>
                    </div>
                  </>
                )}
              </div>
            </div>

            {/* Device Details Table (only for Admin/Operator) */}
            {(isAdmin || isOperator) && (
              <div className="mt-6 pt-6 border-t border-gray-200">
                <h3 className="text-sm font-medium text-gray-700 mb-3">Детали устройств</h3>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Место</th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Датчик</th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Статус датчика</th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Камера</th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Статус камеры</th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">IP адрес</th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {places.map((place) => (
                        <tr key={place.id}>
                          <td className="px-4 py-2 text-sm font-medium">{place.placeNumber}</td>
                          <td className="px-4 py-2 text-sm">
                            {place.sensor ? place.sensor.sensorCode : '-'}
                          </td>
                          <td className="px-4 py-2 text-sm">
                            {place.sensor ? (
                              <span className={`px-2 py-1 text-xs rounded-full ${getStatusColor(place.sensor.status)}`}>
                                {place.sensor.status}
                              </span>
                            ) : (
                              '-'
                            )}
                          </td>
                          <td className="px-4 py-2 text-sm">
                            {place.camera ? place.camera.cameraCode : '-'}
                          </td>
                          <td className="px-4 py-2 text-sm">
                            {place.camera ? (
                              <span className={`px-2 py-1 text-xs rounded-full ${getStatusColor(place.camera.status)}`}>
                                {place.camera.status}
                              </span>
                            ) : (
                              '-'
                            )}
                          </td>
                          <td className="px-4 py-2 text-sm">
                            {place.camera?.ipAddress || '-'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}

