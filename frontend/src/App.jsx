import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { NotificationProvider } from './contexts/NotificationContext';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Zones from './pages/Zones';
import Places from './pages/Places';
import Events from './pages/Events';
import Payments from './pages/Payments';
import Cars from './pages/Cars';
import Users from './pages/Users';
import Map from './pages/Map';

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/*"
            element={
              <ProtectedRoute>
                <NotificationProvider>
                  <Layout>
                  <Routes>
                    <Route path="/" element={<Dashboard />} />
                    <Route path="/map" element={<Map />} />
                    <Route
                      path="/zones"
                      element={
                        <ProtectedRoute allowedRoles={['ADMIN', 'OPERATOR']}>
                          <Zones />
                        </ProtectedRoute>
                      }
                    />
                    <Route
                      path="/places"
                      element={
                        <ProtectedRoute allowedRoles={['ADMIN', 'OPERATOR']}>
                          <Places />
                        </ProtectedRoute>
                      }
                    />
                    <Route path="/events" element={<Events />} />
                    <Route path="/payments" element={<Payments />} />
                    <Route path="/cars" element={<Cars />} />
                    <Route
                      path="/users"
                      element={
                        <ProtectedRoute allowedRoles={['ADMIN', 'OPERATOR']}>
                          <Users />
                        </ProtectedRoute>
                      }
                    />
                    <Route path="*" element={<Navigate to="/" replace />} />
                  </Routes>
                  </Layout>
                </NotificationProvider>
              </ProtectedRoute>
            }
          />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;

