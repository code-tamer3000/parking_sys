import { Link, useLocation, useNavigate } from 'react-router-dom';
import { 
  LayoutDashboard, 
  MapPin, 
  ParkingCircle, 
  Calendar, 
  CreditCard, 
  Car, 
  Users,
  Menu,
  X,
  Map,
  LogOut,
  AlertTriangle
} from 'lucide-react';
import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import { formatCurrency } from '../utils/format';

function getNavigationItems(role) {
  const baseItems = [
    { name: 'Панель управления', href: '/', icon: LayoutDashboard },
    { name: 'Карта', href: '/map', icon: Map },
    { name: 'События', href: '/events', icon: Calendar },
    { name: 'Платежи', href: '/payments', icon: CreditCard },
  ];

  if (role === 'ADMIN') {
    return [
      ...baseItems,
      { name: 'Зоны', href: '/zones', icon: MapPin },
      { name: 'Места', href: '/places', icon: ParkingCircle },
      { name: 'Автомобили', href: '/cars', icon: Car },
      { name: 'Пользователи', href: '/users', icon: Users },
    ];
  } else if (role === 'OPERATOR') {
    return [
      ...baseItems,
      { name: 'Автомобили', href: '/cars', icon: Car },
      { name: 'Пользователи', href: '/users', icon: Users },
    ];
  } else {
    // CLIENT
    return [
      ...baseItems,
      { name: 'Автомобили', href: '/cars', icon: Car },
    ];
  }
}

export default function Layout({ children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout, isClient } = useAuth();
  const { pendingCount, pendingAmount, showNotification, dismissNotification } = useNotification();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navigation = getNavigationItems(user?.role || 'CLIENT');

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Mobile sidebar backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-gray-600 bg-opacity-75 z-20 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <div
        className={`fixed inset-y-0 left-0 z-30 w-64 bg-white shadow-lg transform transition-transform duration-300 ease-in-out lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex flex-col h-full">
          <div className="flex items-center justify-between h-16 px-6 border-b border-gray-200">
            <h1 className="text-xl font-bold text-primary-600">Система Парковки</h1>
            <button
              onClick={() => setSidebarOpen(false)}
              className="lg:hidden text-gray-500 hover:text-gray-700"
            >
              <X className="w-6 h-6" />
            </button>
          </div>
          <nav className="flex-1 px-4 py-6 space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.href;
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  onClick={() => setSidebarOpen(false)}
                  className={`flex items-center px-4 py-3 text-sm font-medium rounded-lg transition-colors ${
                    isActive
                      ? 'bg-primary-50 text-primary-700'
                      : 'text-gray-700 hover:bg-gray-100'
                  }`}
                >
                  <Icon className="w-5 h-5 mr-3" />
                  {item.name}
                </Link>
              );
            })}
          </nav>
          <div className="px-4 py-4 border-t border-gray-200">
            <div className="px-4 py-2 text-sm text-gray-600 mb-2">
              <div className="font-medium">{user?.firstName} {user?.lastName}</div>
              <div className="text-xs text-gray-500">
                {user?.role === 'ADMIN' ? 'Администратор' : 
                 user?.role === 'OPERATOR' ? 'Оператор' : 
                 user?.role === 'CLIENT' ? 'Клиент' : user?.role}
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="w-full flex items-center px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <LogOut className="w-4 h-4 mr-3" />
              Выйти
            </button>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="lg:pl-64">
        {/* Top bar */}
        <div className="sticky top-0 z-10 flex items-center justify-between h-16 px-6 bg-white border-b border-gray-200">
          <button
            onClick={() => setSidebarOpen(true)}
            className="lg:hidden text-gray-500 hover:text-gray-700"
          >
            <Menu className="w-6 h-6" />
          </button>
          <div className="flex-1" />
          <div className="flex items-center gap-4">
            <div className="hidden md:block text-sm text-gray-600">
              <span className="font-medium">{user?.firstName} {user?.lastName}</span>
              <span className="ml-2 text-gray-500">
                ({user?.role === 'ADMIN' ? 'Администратор' : 
                  user?.role === 'OPERATOR' ? 'Оператор' : 
                  user?.role === 'CLIENT' ? 'Клиент' : user?.role})
              </span>
            </div>
            <button
              onClick={handleLogout}
              className="hidden md:flex items-center px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <LogOut className="w-4 h-4 mr-2" />
              Выйти
            </button>
          </div>
        </div>

        {/* Pending payment notification */}
        {isClient && pendingCount > 0 && showNotification && (
          <div className="bg-yellow-500 text-white px-6 py-3">
            <div className="flex items-center justify-between max-w-7xl mx-auto">
              <div className="flex items-center gap-3">
                <AlertTriangle className="w-5 h-5" />
                <span className="font-medium">
                  У вас {pendingCount} неоплаченных {pendingCount === 1 ? 'парковка' : 'парковки'} на сумму {formatCurrency(pendingAmount)}
                </span>
              </div>
              <div className="flex items-center gap-3">
                <Link
                  to="/payments"
                  className="bg-white text-yellow-600 px-4 py-1 rounded-lg font-medium hover:bg-yellow-50 transition-colors"
                >
                  Оплатить
                </Link>
                <button
                  onClick={dismissNotification}
                  className="text-white hover:text-yellow-100"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Page content */}
        <main className="p-6">{children}</main>
      </div>
    </div>
  );
}

