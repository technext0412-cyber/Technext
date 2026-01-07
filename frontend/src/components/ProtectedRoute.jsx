import { Navigate } from 'react-router-dom';
import { getUser, isAuthenticated } from '../utils/auth';

export const ProtectedRoute = ({ children, adminOnly = false }) => {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }

  if (adminOnly) {
    const user = getUser();
    if (user?.user_type !== 'admin') {
      return <Navigate to="/candidate/dashboard" replace />;
    }
  }

  return children;
};