import { useEffect, useState } from 'react';
import { zonesApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import Button from '../components/Button';
import { Plus, MapPin, Edit, Trash2 } from 'lucide-react';
import { formatCurrency } from '../utils/format';

export default function Zones() {
  const [zones, setZones] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadZones();
  }, []);

  const loadZones = async () => {
    try {
      setLoading(true);
      const response = await zonesApi.getAll();
      setZones(response.data);
    } catch (error) {
      console.error('Error loading zones:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка зон...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Зоны парковки</h1>
          <p className="mt-2 text-gray-600">Управление зонами парковки и их настройками</p>
        </div>
        <Button>
          <Plus className="w-4 h-4 mr-2" />
          Добавить зону
        </Button>
      </div>

      {zones.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <MapPin className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Зоны не найдены</h3>
            <p className="text-gray-500 mb-4">Начните с создания первой зоны парковки.</p>
            <Button>
              <Plus className="w-4 h-4 mr-2" />
              Добавить зону
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {zones.map((zone) => (
            <Card key={zone.id}>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle>{zone.name}</CardTitle>
                  <div className="flex gap-2">
                    <button className="text-gray-400 hover:text-primary-600">
                      <Edit className="w-4 h-4" />
                    </button>
                    <button className="text-gray-400 hover:text-red-600">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div>
                    <p className="text-sm text-gray-500">Адрес</p>
                    <p className="text-sm font-medium text-gray-900">{zone.address}</p>
                  </div>
                  {zone.description && (
                    <div>
                      <p className="text-sm text-gray-500">Описание</p>
                      <p className="text-sm text-gray-900">{zone.description}</p>
                    </div>
                  )}
                  <div className="grid grid-cols-2 gap-4 pt-3 border-t border-gray-200">
                    <div>
                      <p className="text-sm text-gray-500">Вместимость</p>
                      <p className="text-lg font-semibold text-gray-900">{zone.totalCapacity}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Тариф в час</p>
                      <p className="text-lg font-semibold text-gray-900">
                        {formatCurrency(zone.hourlyRate)}
                      </p>
                    </div>
                  </div>
                  <div className="pt-2">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      zone.isActive 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-gray-100 text-gray-800'
                    }`}>
                      {zone.isActive ? 'Активна' : 'Неактивна'}
                    </span>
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

