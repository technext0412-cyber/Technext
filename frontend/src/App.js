import '@/App.css';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'sonner';
import { Landing } from './pages/Landing';
import { Login } from './pages/Login';
import { Signup } from './pages/Signup';
import { CandidateDashboard } from './pages/CandidateDashboard';
import { AdminDashboard } from './pages/AdminDashboard';
import { ProtectedRoute } from './components/ProtectedRoute';
import { isAuthenticated, getUser } from './utils/auth';

const RedirectToDashboard = () => {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  const user = getUser();
  if (user?.user_type === 'admin') {
    return <Navigate to="/admin/dashboard" replace />;
  }
  return <Navigate to="/candidate/dashboard" replace />;
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />
          <Route path="/dashboard" element={<RedirectToDashboard />} />
          <Route 
            path="/candidate/dashboard" 
            element={
              <ProtectedRoute>
                <CandidateDashboard />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/admin/dashboard" 
            element={
              <ProtectedRoute adminOnly>
                <AdminDashboard />
              </ProtectedRoute>
            } 
          />
        </Routes>
      </BrowserRouter>
      <Toaster position="top-right" richColors />
    </div>
  );
}

export default App;