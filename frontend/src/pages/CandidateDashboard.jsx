import { useState, useEffect } from 'react';
import { Navbar } from '../components/Navbar';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '../components/ui/dialog';
import { ComprehensiveProfileForm } from '../components/ComprehensiveProfileForm';
import api from '../utils/api';
import { toast } from 'sonner';
import { User, RefreshCw, FileText, Download, Edit, CheckCircle, AlertCircle, Clock } from 'lucide-react';

export const CandidateDashboard = () => {
  const [profile, setProfile] = useState(null);
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editMode, setEditMode] = useState(false);
  const [resumeGenerating, setResumeGenerating] = useState(false);
  const [naukriUpdating, setNaukriUpdating] = useState(false);

  useEffect(() => {
    loadProfile();
    loadSkills();
  }, []);

  const loadProfile = async () => {
    try {
      const response = await api.get('/profile');
      setProfile(response.data);
      setFormData(response.data);
      setLoading(false);
    } catch (error) {
      toast.error('Failed to load profile');
      setLoading(false);
    }
  };

  const loadSkills = async () => {
    try {
      const response = await api.get('/skills');
      setSkills(response.data.skills);
    } catch (error) {
      console.error('Failed to load skills');
    }
  };

  const handleUpdateProfile = async (updatedData) => {
    try {
      await api.put('/profile', updatedData);
      toast.success('Profile updated successfully!');
      setEditMode(false);
      loadProfile();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to update profile');
    }
  };

  const handleUpdateNaukri = async () => {
    setNaukriUpdating(true);
    try {
      const response = await api.post('/naukri/update');
      toast.success(response.data.message);
      loadProfile();
    } catch (error) {
      toast.error('Failed to update Naukri status');
    } finally {
      setNaukriUpdating(false);
    }
  };

  const handleGenerateResume = async () => {
    if (!profile.primary_skill || profile.secondary_skills.length === 0) {
      toast.error('Please complete your profile before generating resume');
      return;
    }

    setResumeGenerating(true);
    try {
      const response = await api.post('/resume/generate');
      toast.success(response.data.message);
      loadProfile();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to generate resume');
    } finally {
      setResumeGenerating(false);
    }
  };

  const handleDownloadResume = async () => {
    if (!profile.resume_id) {
      toast.error('No resume available');
      return;
    }

    try {
      const response = await api.get(`/resume/download/${profile.resume_id}`, {
        responseType: 'blob',
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${profile.full_name.replace(' ', '_')}_Resume.docx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Resume downloaded successfully!');
    } catch (error) {
      toast.error('Failed to download resume');
    }
  };

  const getNaukriStatus = () => {
    if (!profile.naukri_last_updated) {
      return { color: 'red', text: 'Never Updated', icon: AlertCircle };
    }
    const lastUpdated = new Date(profile.naukri_last_updated);
    const daysDiff = Math.floor((new Date() - lastUpdated) / (1000 * 60 * 60 * 24));
    
    if (daysDiff < 7) {
      return { color: 'green', text: `Updated ${daysDiff} days ago`, icon: CheckCircle };
    } else if (daysDiff <= 15) {
      return { color: 'yellow', text: `Updated ${daysDiff} days ago`, icon: Clock };
    } else {
      return { color: 'red', text: `Updated ${daysDiff} days ago`, icon: AlertCircle };
    }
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

  const naukriStatus = getNaukriStatus();
  const StatusIcon = naukriStatus.icon;

  return (
    <div className="min-h-screen bg-background" data-testid="candidate-dashboard">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-heading font-bold tracking-tight mb-2">Welcome, {profile.full_name}!</h1>
          <p className="text-muted-foreground">Manage your profile and generate professional resumes</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card className="lg:col-span-2">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2">
                    <User className="h-5 w-5" />
                    Your Profile
                  </CardTitle>
                  <CardDescription>Complete your profile to generate resume</CardDescription>
                </div>
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={() => setEditMode(true)}
                  data-testid="edit-profile-button" 
                  className="gap-2"
                >
                  <Edit className="h-4 w-4" />
                  Edit Profile
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Email</div>
                  <div className="font-medium" data-testid="profile-email">{profile.email}</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Phone</div>
                  <div className="font-medium" data-testid="profile-phone">{profile.phone_number || 'Not provided'}</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Total Experience</div>
                  <div className="font-medium" data-testid="profile-totalexp">{profile.total_experience || 0} years</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Relevant Experience</div>
                  <div className="font-medium" data-testid="profile-relevantexp">{profile.relevant_experience || 0} years</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Primary Skill</div>
                  <div className="font-medium" data-testid="profile-primary-skill">{profile.primary_skill || 'Not set'}</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Secondary Skills</div>
                  <div className="flex flex-wrap gap-1" data-testid="profile-secondary-skills">
                    {profile.secondary_skills?.length > 0 ? (
                      profile.secondary_skills.map((skill) => (
                        <Badge key={skill} variant="secondary" className="text-xs">{skill}</Badge>
                      ))
                    ) : (
                      <span className="text-sm text-muted-foreground">Not set</span>
                    )}
                  </div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Expected CTC</div>
                  <div className="font-medium" data-testid="profile-ctc">{profile.expected_ctc || 'Not provided'}</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Notice Period</div>
                  <div className="font-medium" data-testid="profile-notice">{profile.notice_period || 'Not provided'}</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Preferred Location</div>
                  <div className="font-medium" data-testid="profile-location">{profile.preferred_location || 'Not provided'}</div>
                </div>
                <div>
                  <div className="text-xs text-muted-foreground uppercase tracking-wider mb-1">Naukri Profile</div>
                  <div className="font-medium truncate" data-testid="profile-naukri">
                    {profile.naukri_profile_url ? (
                      <a href={profile.naukri_profile_url} target="_blank" rel="noopener noreferrer" className="text-primary hover:underline">
                        View Profile
                      </a>
                    ) : (
                      'Not provided'
                    )}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <RefreshCw className="h-5 w-5" />
                  Naukri Profile Status
                </CardTitle>
                <CardDescription>Track your profile updates</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between p-4 bg-background rounded-lg border">
                  <div className="flex items-center gap-3">
                    <StatusIcon className={`h-5 w-5 text-${naukriStatus.color}-600`} />
                    <div>
                      <div className="font-medium text-sm">Status</div>
                      <div className={`text-xs text-${naukriStatus.color}-600`}>{naukriStatus.text}</div>
                    </div>
                  </div>
                  <Badge className={`status-badge-${naukriStatus.color}`} data-testid="naukri-status-badge">
                    {naukriStatus.color.toUpperCase()}
                  </Badge>
                </div>
                <Button 
                  onClick={handleUpdateNaukri}
                  disabled={naukriUpdating}
                  data-testid="update-naukri-button"
                  className="w-full gap-2"
                >
                  <RefreshCw className={`h-4 w-4 ${naukriUpdating ? 'animate-spin' : ''}`} />
                  {naukriUpdating ? 'Updating...' : 'I have updated my Naukri profile'}
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="h-5 w-5" />
                  Resume Generator
                </CardTitle>
                <CardDescription>Generate ATS-friendly resume</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {profile.has_resume && (
                  <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center gap-2 text-green-800 text-sm font-medium">
                      <CheckCircle className="h-4 w-4" />
                      Resume Generated Successfully
                    </div>
                  </div>
                )}
                <Button 
                  onClick={handleGenerateResume}
                  disabled={resumeGenerating}
                  data-testid="generate-resume-button"
                  className="w-full gap-2"
                  variant={profile.has_resume ? "outline" : "default"}
                >
                  <FileText className="h-4 w-4" />
                  {resumeGenerating ? 'Generating...' : profile.has_resume ? 'Regenerate Resume' : 'Generate Resume'}
                </Button>
                {profile.has_resume && (
                  <Button 
                    onClick={handleDownloadResume}
                    data-testid="download-resume-button"
                    className="w-full gap-2"
                    variant="secondary"
                  >
                    <Download className="h-4 w-4" />
                    Download Resume (DOCX)
                  </Button>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      </div>

      {/* Comprehensive Profile Edit Modal */}
      <Dialog open={editMode} onOpenChange={setEditMode}>
        <DialogContent className="max-w-6xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Edit Complete Profile</DialogTitle>
            <DialogDescription>Fill in all details for better resume generation</DialogDescription>
          </DialogHeader>
          <ComprehensiveProfileForm
            profile={profile}
            skills={skills}
            onSave={handleUpdateProfile}
            onCancel={() => setEditMode(false)}
          />
        </DialogContent>
      </Dialog>
    </div>
  );
};
