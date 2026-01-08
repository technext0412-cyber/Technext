import { useState, useEffect } from 'react';
import { Navbar } from '../components/Navbar';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '../components/ui/alert-dialog';
import api from '../utils/api';
import { toast } from 'sonner';
import { Users, UserCheck, AlertCircle, FileText, Download, CheckCircle, Clock, Trash2, FileOutput } from 'lucide-react';

export const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [statsRes, candidatesRes] = await Promise.all([
        api.get('/admin/stats'),
        api.get('/admin/candidates')
      ]);
      setStats(statsRes.data);
      setCandidates(candidatesRes.data);
      setLoading(false);
    } catch (error) {
      toast.error('Failed to load dashboard data');
      setLoading(false);
    }
  };

  const handleDownloadResume = async (resumeId, fullName) => {
    if (!resumeId) {
      toast.error('No resume available for this candidate');
      return;
    }

    try {
      const response = await api.get(`/resume/download/${resumeId}`, {
        responseType: 'blob',
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${fullName.replace(' ', '_')}_Resume.docx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Resume downloaded successfully!');
    } catch (error) {
      toast.error('Failed to download resume');
    }
  };

  const handleStatusChange = async (userId, newStatus) => {
    try {
      await api.put(`/admin/candidate/${userId}/status?candidate_status=${newStatus}`);
      toast.success('Candidate status updated successfully');
      loadDashboardData();
    } catch (error) {
      toast.error('Failed to update candidate status');
    }
  };

  const handleDeleteCandidate = async (userId, fullName) => {
    try {
      await api.delete(`/admin/candidate/${userId}`);
      toast.success(`${fullName} deleted successfully`);
      loadDashboardData();
    } catch (error) {
      toast.error('Failed to delete candidate');
    }
  };

  const handleGenerateResume = async (userId, fullName) => {
    try {
      const response = await api.post(`/admin/candidate/${userId}/generate-resume`);
      toast.success(`Resume generated for ${fullName}`);
      loadDashboardData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to generate resume');
    }
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      green: { color: 'status-badge-green', icon: CheckCircle, text: 'Active' },
      yellow: { color: 'status-badge-yellow', icon: Clock, text: 'Warning' },
      red: { color: 'status-badge-red', icon: AlertCircle, text: 'Inactive' }
    };
    
    const config = statusConfig[status] || statusConfig.red;
    const Icon = config.icon;
    
    return (
      <Badge className={config.color}>
        <Icon className="h-3 w-3 mr-1" />
        {config.text}
      </Badge>
    );
  };

  const formatDate = (dateStr) => {
    if (!dateStr) return 'Never';
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background">
        <Navbar />
        <div className="flex items-center justify-center h-96">
          <div className="text-muted-foreground">Loading...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="admin-dashboard">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-heading font-bold tracking-tight mb-2">Admin Dashboard</h1>
          <p className="text-muted-foreground">Monitor and manage candidate profiles</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Total Candidates</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-heading font-bold" data-testid="stat-total-candidates">{stats.total_candidates}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Updated Today</CardTitle>
              <UserCheck className="h-4 w-4 text-success" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-heading font-bold text-success" data-testid="stat-updated-today">{stats.updated_today}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Pending Update</CardTitle>
              <AlertCircle className="h-4 w-4 text-warning" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-heading font-bold text-warning" data-testid="stat-pending-update">{stats.pending_update}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Resume Generated</CardTitle>
              <FileText className="h-4 w-4 text-primary" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-heading font-bold text-primary" data-testid="stat-resume-generated">{stats.resume_generated}</div>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Candidate Overview</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full" data-testid="candidates-table">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Name</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Email</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Primary Skill</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Experience</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Last Updated</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Naukri Status</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Candidate Status</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-muted-foreground">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {candidates.length === 0 ? (
                    <tr>
                      <td colSpan="8" className="text-center py-8 text-muted-foreground">
                        No candidates found
                      </td>
                    </tr>
                  ) : (
                    candidates.map((candidate) => (
                      <tr key={candidate.user_id} className="border-b border-border hover:bg-muted/50 transition-colors" data-testid={`candidate-row-${candidate.user_id}`}>
                        <td className="py-3 px-4 font-medium" data-testid={`candidate-name-${candidate.user_id}`}>{candidate.full_name}</td>
                        <td className="py-3 px-4 text-sm text-muted-foreground" data-testid={`candidate-email-${candidate.user_id}`}>{candidate.email}</td>
                        <td className="py-3 px-4">
                          <Badge variant="secondary" data-testid={`candidate-skill-${candidate.user_id}`}>{candidate.primary_skill || 'N/A'}</Badge>
                        </td>
                        <td className="py-3 px-4 text-sm" data-testid={`candidate-exp-${candidate.user_id}`}>{candidate.total_experience} years</td>
                        <td className="py-3 px-4 text-sm" data-testid={`candidate-updated-${candidate.user_id}`}>{formatDate(candidate.naukri_last_updated)}</td>
                        <td className="py-3 px-4" data-testid={`candidate-status-${candidate.user_id}`}>
                          {getStatusBadge(candidate.status)}
                        </td>
                        <td className="py-3 px-4">
                          <Select
                            defaultValue={candidate.candidate_status}
                            onValueChange={(value) => handleStatusChange(candidate.user_id, value)}
                          >
                            <SelectTrigger className="w-[180px]" data-testid={`candidate-status-select-${candidate.user_id}`}>
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="Active">Active</SelectItem>
                              <SelectItem value="Dropped">Dropped</SelectItem>
                              <SelectItem value="Offer Letter Received">Offer Letter Received</SelectItem>
                            </SelectContent>
                          </Select>
                        </td>
                        <td className="py-3 px-4">
                          <div className="flex gap-2">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => handleGenerateResume(candidate.user_id, candidate.full_name)}
                              data-testid={`generate-resume-${candidate.user_id}`}
                              className="gap-1"
                            >
                              <FileOutput className="h-4 w-4" />
                              Generate
                            </Button>
                            {candidate.has_resume && (
                              <Button
                                size="sm"
                                variant="ghost"
                                onClick={() => handleDownloadResume(candidate.resume_id, candidate.full_name)}
                                data-testid={`download-resume-${candidate.user_id}`}
                                className="gap-1"
                              >
                                <Download className="h-4 w-4" />
                                Download
                              </Button>
                            )}
                            <AlertDialog>
                              <AlertDialogTrigger asChild>
                                <Button
                                  size="sm"
                                  variant="destructive"
                                  data-testid={`delete-candidate-${candidate.user_id}`}
                                  className="gap-1"
                                >
                                  <Trash2 className="h-4 w-4" />
                                  Delete
                                </Button>
                              </AlertDialogTrigger>
                              <AlertDialogContent>
                                <AlertDialogHeader>
                                  <AlertDialogTitle>Delete Candidate</AlertDialogTitle>
                                  <AlertDialogDescription>
                                    Are you sure you want to delete <strong>{candidate.full_name}</strong>? 
                                    This action cannot be undone. All data including profile, resumes, and history will be permanently deleted.
                                  </AlertDialogDescription>
                                </AlertDialogHeader>
                                <AlertDialogFooter>
                                  <AlertDialogCancel>Cancel</AlertDialogCancel>
                                  <AlertDialogAction
                                    onClick={() => handleDeleteCandidate(candidate.user_id, candidate.full_name)}
                                    className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                                  >
                                    Delete
                                  </AlertDialogAction>
                                </AlertDialogFooter>
                              </AlertDialogContent>
                            </AlertDialog>
                          </div>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};
