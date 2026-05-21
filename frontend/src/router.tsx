import { createBrowserRouter, RouterProvider, Navigate } from 'react-router-dom';
import AppShell from './components/layout/AppShell';
import ProtectedRoute from './components/layout/ProtectedRoute';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import UploadPage from './pages/UploadPage';
import DeclarationsPage from './pages/DeclarationsPage';

const router = createBrowserRouter([
  {
    path: '/login',
    element: <LoginPage />
  },
  {
    path: '/',
    element: (
      <ProtectedRoute>
        <AppShell />
      </ProtectedRoute>
    ),
    children: [
      {
        path: '/',
        element: <DashboardPage />
      },
      {
        path: '/documents',
        element: <UploadPage />
      },
      {
        path: '/declarations',
        element: <DeclarationsPage />
      },
      {
        path: '*',
        element: <Navigate to="/" replace />
      }
    ]
  }
]);

export default function AppRouter() {
  // Use a minimal wrapper to avoid conflicts with AuthStore initialization if needed
  return <RouterProvider router={router} />;
}
