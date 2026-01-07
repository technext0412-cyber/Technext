import { Link, useNavigate } from 'react-router-dom';
import { LogOut, User } from 'lucide-react';
import { Button } from './ui/button';
import { logout, getUser } from '../utils/auth';

export const Navbar = () => {
  const navigate = useNavigate();
  const user = getUser();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <nav className="glass-header sticky top-0 z-20">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2">
          <div className="text-2xl font-heading font-bold text-primary">TechNext</div>
          <div className="text-sm text-muted-foreground hidden md:block">Candidate Portal</div>
        </Link>
        
        <div className="flex items-center gap-4">
          {user && (
            <>
              <div className="flex items-center gap-2 text-sm">
                <User className="h-4 w-4 text-muted-foreground" />
                <span className="font-medium">{user.user_data?.full_name || user.user_data?.email}</span>
                <span className="text-xs bg-primary/10 text-primary px-2 py-1 rounded-full">
                  {user.user_type === 'admin' ? 'Admin' : 'Candidate'}
                </span>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={handleLogout}
                data-testid="logout-button"
                className="gap-2"
              >
                <LogOut className="h-4 w-4" />
                Logout
              </Button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
};