import { Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { UserPlus, LogIn, Building2, Users, FileText, Clock } from 'lucide-react';

export const Landing = () => {
  return (
    <div className="min-h-screen bg-background">
      <nav className="glass-header">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <img 
              src="https://customer-assets.emergentagent.com/job_consultant-hub-28/artifacts/ecemsrem_HD_Logo_Or.jpg" 
              alt="TechNext Logo" 
              className="h-10 w-auto"
            />
          </div>
          <div className="flex gap-3">
            <Link to="/login">
              <Button variant="outline" size="sm" data-testid="nav-login-button" className="gap-2">
                <LogIn className="h-4 w-4" />
                Login
              </Button>
            </Link>
            <Link to="/signup">
              <Button size="sm" data-testid="nav-signup-button" className="gap-2">
                <UserPlus className="h-4 w-4" />
                Sign Up
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      <section className="hero-gradient py-20 md:py-32">
        <div className="max-w-7xl mx-auto px-6 text-center text-white">
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-heading font-bold tracking-tight mb-6">
            TechNext Candidate Automation Portal
          </h1>
          <p className="text-lg md:text-xl text-white/90 mb-8 max-w-2xl mx-auto leading-relaxed">
            Automate your candidate profile monitoring, resume generation, and recruiter tracking all in one place.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/signup">
              <Button size="lg" variant="secondary" data-testid="hero-signup-button" className="gap-2 text-base h-12 px-8">
                <UserPlus className="h-5 w-5" />
                Get Started
              </Button>
            </Link>
            <Link to="/login">
              <Button size="lg" variant="outline" data-testid="hero-login-button" className="gap-2 text-base h-12 px-8 bg-white/10 text-white border-white/30 hover:bg-white/20">
                <LogIn className="h-5 w-5" />
                Login
              </Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="py-16 md:py-24 bg-white">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-3xl font-heading font-semibold text-center mb-12 tracking-tight">Key Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            <div className="bg-background border border-border rounded-lg p-6 shadow-sm hover:shadow-md transition-all">
              <div className="bg-primary/10 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                <Users className="h-6 w-6 text-primary" />
              </div>
              <h3 className="text-xl font-heading font-semibold mb-2">Profile Management</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Complete profile management with all essential candidate details.
              </p>
            </div>
            <div className="bg-background border border-border rounded-lg p-6 shadow-sm hover:shadow-md transition-all">
              <div className="bg-primary/10 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                <Clock className="h-6 w-6 text-primary" />
              </div>
              <h3 className="text-xl font-heading font-semibold mb-2">Naukri Monitoring</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Track profile updates with color-coded status indicators.
              </p>
            </div>
            <div className="bg-background border border-border rounded-lg p-6 shadow-sm hover:shadow-md transition-all">
              <div className="bg-primary/10 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                <FileText className="h-6 w-6 text-primary" />
              </div>
              <h3 className="text-xl font-heading font-semibold mb-2">Resume Generator</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Auto-generate ATS-friendly resumes with one click.
              </p>
            </div>
            <div className="bg-background border border-border rounded-lg p-6 shadow-sm hover:shadow-md transition-all">
              <div className="bg-primary/10 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
                <Building2 className="h-6 w-6 text-primary" />
              </div>
              <h3 className="text-xl font-heading font-semibold mb-2">Admin Dashboard</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Comprehensive dashboard for recruiters to monitor candidates.
              </p>
            </div>
          </div>
        </div>
      </section>

      <footer className="bg-background border-t border-border py-8">
        <div className="max-w-7xl mx-auto px-6 text-center text-sm text-muted-foreground">
          <p>&copy; {new Date().getFullYear()} TechNext. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};