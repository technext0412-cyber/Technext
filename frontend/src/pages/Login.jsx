import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import api from '../utils/api';
import { ArrowLeft, LogIn } from 'lucide-react';
import { toast } from 'sonner';

export const Login = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [candidateData, setCandidateData] = useState({ email: '', password: '' });
  const [adminData, setAdminData] = useState({ email: '', password: '' });

  const handleLogin = async (credentials, userType) => {
    setLoading(true);

    try {
      const response = await api.post('/auth/login', credentials);
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('user', JSON.stringify(response.data));
      toast.success('Login successful!');
      
      if (response.data.user_type === 'admin') {
        navigate('/admin/dashboard');
      } else {
        navigate('/candidate/dashboard');
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-6">
      <div className="w-full max-w-md">
        <Link to="/" className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground mb-6">
          <ArrowLeft className="h-4 w-4" />
          Back to Home
        </Link>
        
        <div className="bg-white border border-border rounded-lg shadow-sm p-8">
          <div className="text-center mb-6">
            <div className="flex justify-center mb-4">
              <img 
                src="https://customer-assets.emergentagent.com/job_consultant-hub-28/artifacts/ecemsrem_HD_Logo_Or.jpg" 
                alt="TechNext Logo" 
                className="h-16 w-auto"
              />
            </div>
            <h2 className="text-2xl font-heading font-semibold tracking-tight">Welcome Back</h2>
            <p className="text-sm text-muted-foreground mt-2">Login to your account</p>
          </div>

          <Tabs defaultValue="candidate" className="w-full">
            <TabsList className="grid w-full grid-cols-2">
              <TabsTrigger value="candidate" data-testid="candidate-tab">Candidate</TabsTrigger>
              <TabsTrigger value="admin" data-testid="admin-tab">Admin</TabsTrigger>
            </TabsList>

            <TabsContent value="candidate">
              <form onSubmit={(e) => { e.preventDefault(); handleLogin(candidateData, 'candidate'); }} className="space-y-4" data-testid="candidate-login-form">
                <div>
                  <Label htmlFor="candidate-email">Email</Label>
                  <Input
                    id="candidate-email"
                    data-testid="candidate-email-input"
                    type="email"
                    placeholder="john@example.com"
                    required
                    value={candidateData.email}
                    onChange={(e) => setCandidateData({ ...candidateData, email: e.target.value })}
                  />
                </div>

                <div>
                  <Label htmlFor="candidate-password">Password</Label>
                  <Input
                    id="candidate-password"
                    data-testid="candidate-password-input"
                    type="password"
                    placeholder="••••••••"
                    required
                    value={candidateData.password}
                    onChange={(e) => setCandidateData({ ...candidateData, password: e.target.value })}
                  />
                </div>

                <Button type="submit" className="w-full gap-2" disabled={loading} data-testid="candidate-login-button">
                  <LogIn className="h-4 w-4" />
                  {loading ? 'Logging in...' : 'Login as Candidate'}
                </Button>
              </form>
            </TabsContent>

            <TabsContent value="admin">
              <form onSubmit={(e) => { e.preventDefault(); handleLogin(adminData, 'admin'); }} className="space-y-4" data-testid="admin-login-form">
                <div>
                  <Label htmlFor="admin-email">Admin Email</Label>
                  <Input
                    id="admin-email"
                    data-testid="admin-email-input"
                    type="email"
                    placeholder="support@technnext.com"
                    required
                    value={adminData.email}
                    onChange={(e) => setAdminData({ ...adminData, email: e.target.value })}
                  />
                </div>

                <div>
                  <Label htmlFor="admin-password">Admin Password</Label>
                  <Input
                    id="admin-password"
                    data-testid="admin-password-input"
                    type="password"
                    placeholder="••••••••"
                    required
                    value={adminData.password}
                    onChange={(e) => setAdminData({ ...adminData, password: e.target.value })}
                  />
                </div>

                <Button type="submit" className="w-full gap-2" disabled={loading} data-testid="admin-login-button">
                  <LogIn className="h-4 w-4" />
                  {loading ? 'Logging in...' : 'Login as Admin'}
                </Button>
              </form>
            </TabsContent>
          </Tabs>

          <div className="mt-6 text-center text-sm">
            <span className="text-muted-foreground">Don't have an account? </span>
            <Link to="/signup" className="text-primary font-medium hover:underline">
              Sign up here
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};