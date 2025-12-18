import { useEffect, useState } from 'react';
import { placesApi, zonesApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import Button from '../components/Button';
import { Plus, ParkingCircle, Edit, Trash2 } from 'lucide-react';

export default function Places() {
  const [places, setPlaces] = useState([]);
  const [zones, setZones] = useState([]);
  const [selectedZone, setSelectedZone] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadZones();
    loadPlaces();
  }, []);

  useEffect(() => {
    loadPlaces(selectedZone || null);
  }, [selectedZone]);

  const loadZones = async () => {
    try {
      const response = await zonesApi.getAll();
      setZones(response.data);
    } catch (error) {
      console.error('Error loading zones:', error);
    }
  };

  const loadPlaces = async (zoneId = null) => {
    try {
      setLoading(true);
      const response = await placesApi.getAll(zoneId);
      setPlaces(response.data);
    } catch (error) {
      console.error('Error loading places:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading && places.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка мест...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Парковочные места</h1>
          <p className="mt-2 text-gray-600">Управление отдельными парковочными местами</p>
        </div>
        <Button>
          <Plus className="w-4 h-4 mr-2" />
          Добавить место
        </Button>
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

      {places.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <ParkingCircle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Места не найдены</h3>
            <p className="text-gray-500 mb-4">Начните с создания первого парковочного места.</p>
            <Button>
              <Plus className="w-4 h-4 mr-2" />
              Добавить место
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {places.map((place) => (
            <Card key={place.id}>
              <CardContent className="p-4">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <ParkingCircle className="w-5 h-5 text-primary-600" />
                    <span className="font-semibold text-gray-900">{place.placeNumber}</span>
                  </div>
                  <div className="flex gap-2">
                    <button className="text-gray-400 hover:text-primary-600">
                      <Edit className="w-4 h-4" />
                    </button>
                    <button className="text-gray-400 hover:text-red-600">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500">ID зоны:</span>
                    <span className="font-medium text-gray-900">{place.zoneId}</span>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500">Тип:</span>
                    <span className="font-medium text-gray-900">{place.placeType}</span>
                  </div>
                  <div className="flex items-center gap-2 pt-2">
                    {place.isReserved && (
                      <span className="px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                        Занято
                      </span>
                    )}
                    {place.isHandicapAccessible && (
                      <span className="px-2 py-1 text-xs font-semibold rounded-full bg-purple-100 text-purple-800">
                        Для инвалидов
                      </span>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

