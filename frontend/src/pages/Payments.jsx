import { useEffect, useState, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import { paymentsApi } from '../services/api';
import Card, { CardHeader, CardTitle, CardContent } from '../components/Card';
import Button from '../components/Button';
import { CreditCard, CheckCircle, XCircle, Clock, AlertTriangle } from 'lucide-react';
import { formatCurrency, formatDate } from '../utils/format';

export default function Payments() {
  const { user, isClient, isAdmin, isOperator } = useAuth();
  const { refreshPendingPayments } = useNotification();
  const [payments, setPayments] = useState([]);
  const [pendingPayments, setPendingPayments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(null);
  const wsRef = useRef(null);
  const pingIntervalRef = useRef(null);

  useEffect(() => {
    loadPayments();
  }, [user]);

  // WebSocket for real-time updates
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
          
          if (data.type === 'payment') {
            loadPayments();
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
  }, [user?.id, isClient]); // Reconnect when user.id changes

  const loadPayments = async () => {
    try {
      setLoading(true);
      
      if (isClient && user?.id) {
        // For CLIENT users, get payments filtered by user_id
        const [allResponse, pendingResponse] = await Promise.all([
          paymentsApi.getAll(null, user.id),
          paymentsApi.getPending(user.id)
        ]);
        setPayments(allResponse.data);
        setPendingPayments(pendingResponse.data);
      } else {
        // For ADMIN/OPERATOR, get all payments
        const response = await paymentsApi.getAll();
        setPayments(response.data);
        setPendingPayments(response.data.filter(p => 
          p.paymentStatus === 'PENDING' || p.paymentStatus === 'FAILED'
        ));
      }
    } catch (error) {
      console.error('Error loading payments:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePay = async (paymentId) => {
    try {
      setProcessing(paymentId);
      await paymentsApi.process(paymentId);
      alert('✅ Оплата успешно произведена!');
      loadPayments();
      // Refresh notification in Layout
      refreshPendingPayments();
    } catch (error) {
      console.error('Error processing payment:', error);
      // Payment failed but stays PENDING - user can try again
      const errorMessage = error.response?.data?.detail || 'Ошибка обработки платежа';
      alert(`❌ ${errorMessage}\n\nПлатёж остался неоплаченным. Попробуйте ещё раз.`);
      loadPayments(); // Reload to show current status
    } finally {
      setProcessing(null);
    }
  };

  const handleCancel = async (paymentId) => {
    if (!confirm('Вы уверены, что хотите отменить этот платёж?')) {
      return;
    }
    try {
      setProcessing(paymentId);
      await paymentsApi.cancel(paymentId);
      alert('✅ Платёж успешно отменён!');
      loadPayments();
      refreshPendingPayments();
    } catch (error) {
      console.error('Error canceling payment:', error);
      const errorMessage = error.response?.data?.detail || 'Ошибка отмены платежа';
      alert(`❌ ${errorMessage}`);
      loadPayments();
    } finally {
      setProcessing(null);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'PAID':
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      case 'FAILED':
        return <XCircle className="w-5 h-5 text-red-600" />;
      case 'REFUNDED':
        return <XCircle className="w-5 h-5 text-gray-600" />;
      case 'CANCELLED':
        return <XCircle className="w-5 h-5 text-orange-600" />;
      default:
        return <Clock className="w-5 h-5 text-yellow-600" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'PAID':
        return 'bg-green-100 text-green-800';
      case 'FAILED':
        return 'bg-red-100 text-red-800';
      case 'REFUNDED':
        return 'bg-gray-100 text-gray-800';
      case 'CANCELLED':
        return 'bg-orange-100 text-orange-800';
      default:
        return 'bg-yellow-100 text-yellow-800';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Загрузка платежей...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Платежи</h1>
        <p className="mt-2 text-gray-600">Просмотр и управление платежными транзакциями</p>
      </div>

      {/* Pending payments alert for clients */}
      {isClient && pendingPayments.length > 0 && (
        <Card className="border-2 border-yellow-400 bg-yellow-50">
          <CardContent className="p-6">
            <div className="flex items-start gap-4">
              <AlertTriangle className="w-8 h-8 text-yellow-600 flex-shrink-0" />
              <div className="flex-1">
                <h3 className="text-lg font-bold text-yellow-800 mb-2">
                  У вас есть неоплаченные парковки!
                </h3>
                <p className="text-yellow-700 mb-4">
                  Пожалуйста, оплатите {pendingPayments.length} {pendingPayments.length === 1 ? 'парковку' : 'парковки'} на общую сумму{' '}
                  <strong>{formatCurrency(pendingPayments.reduce((sum, p) => sum + Number(p.amount), 0))}</strong>
                </p>
                <div className="space-y-2">
                  {pendingPayments.map((payment) => (
                    <div key={payment.id} className="flex items-center justify-between bg-white p-3 rounded-lg shadow-sm">
                      <div>
                        <span className="font-medium">Парковка #{payment.eventId}</span>
                        <span className="mx-2 text-gray-400">•</span>
                        <span className="font-bold text-lg">{formatCurrency(payment.amount)}</span>
                      </div>
                      <Button
                        onClick={() => handlePay(payment.id)}
                        disabled={processing === payment.id}
                        className="bg-green-600 hover:bg-green-700"
                      >
                        {processing === payment.id ? 'Оплата...' : 'Оплатить'}
                      </Button>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {payments.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <CreditCard className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Платежи не найдены</h3>
            <p className="text-gray-500">Записи о платежах появятся здесь.</p>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Все платежи</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      ID платежа
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      ID события
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Сумма
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Способ
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Статус
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Обработано
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Действия
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {payments.map((payment) => (
                    <tr key={payment.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        #{payment.id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        Событие #{payment.eventId}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-semibold text-gray-900">
                        {formatCurrency(payment.amount)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {payment.paymentMethod === 'CARD' ? 'Карта' : payment.paymentMethod === 'CASH' ? 'Наличные' : payment.paymentMethod}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center gap-2">
                          {getStatusIcon(payment.paymentStatus)}
                          <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(payment.paymentStatus)}`}>
                            {payment.paymentStatus === 'PAID' ? 'Оплачено' : 
                             payment.paymentStatus === 'PENDING' ? 'Ожидает' : 
                             payment.paymentStatus === 'FAILED' ? 'Ошибка' : 
                             payment.paymentStatus === 'REFUNDED' ? 'Возврат' : 
                             payment.paymentStatus === 'CANCELLED' ? 'Отменено' : payment.paymentStatus}
                          </span>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {payment.processedAt ? formatDate(payment.processedAt) : '-'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        {isClient && (payment.paymentStatus === 'PENDING' || payment.paymentStatus === 'FAILED') && (
                          <Button
                            size="sm"
                            onClick={() => handlePay(payment.id)}
                            disabled={processing === payment.id}
                            className={payment.paymentStatus === 'FAILED' ? 'bg-red-600 hover:bg-red-700' : 'bg-green-600 hover:bg-green-700'}
                          >
                            {processing === payment.id ? 'Оплата...' : (payment.paymentStatus === 'FAILED' ? 'Повторить' : 'Оплатить')}
                          </Button>
                        )}
                        {(isAdmin || isOperator) && (payment.paymentStatus === 'PENDING' || payment.paymentStatus === 'FAILED') && (
                          <Button
                            size="sm"
                            onClick={() => handleCancel(payment.id)}
                            disabled={processing === payment.id}
                            className="bg-orange-600 hover:bg-orange-700"
                          >
                            {processing === payment.id ? 'Отмена...' : 'Отменить'}
                          </Button>
                        )}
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

