import { useState } from 'react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Textarea } from './ui/textarea';
import Select from 'react-select';
import { Plus, Trash2 } from 'lucide-react';

export const ComprehensiveProfileForm = ({ profile, skills, onSave, onCancel }) => {
  const [formData, setFormData] = useState({
    full_name: profile?.full_name || '',
    phone_number: profile?.phone_number || '',
    total_experience: profile?.total_experience || 0,
    relevant_experience: profile?.relevant_experience || 0,
    primary_skill: profile?.primary_skill || '',
    secondary_skills: profile?.secondary_skills || [],
    expected_ctc: profile?.expected_ctc || '',
    notice_period: profile?.notice_period || '',
    preferred_location: profile?.preferred_location || '',
    naukri_profile_url: profile?.naukri_profile_url || '',
    education: profile?.education || [],
    work_experience: profile?.work_experience || [],
    technical_skills: profile?.technical_skills || {
      operating_system: 'WINDOWS FAMILY',
      rdbms: '',
      etl_tools: '',
      reporting_tools: '',
      query_language: ''
    },
    projects: profile?.projects || []
  });

  const addEducation = () => {
    setFormData({
      ...formData,
      education: [...formData.education, {
        university: '',
        college: '',
        department: '',
        cgpa: 0,
        start_year: new Date().getFullYear() - 4,
        passout_year: new Date().getFullYear()
      }]
    });
  };

  const removeEducation = (index) => {
    const newEducation = formData.education.filter((_, i) => i !== index);
    setFormData({ ...formData, education: newEducation });
  };

  const updateEducation = (index, field, value) => {
    const newEducation = [...formData.education];
    newEducation[index][field] = value;
    setFormData({ ...formData, education: newEducation });
  };

  const addWorkExperience = () => {
    setFormData({
      ...formData,
      work_experience: [...formData.work_experience, {
        company: '',
        designation: '',
        from_date: '',
        to_date: '',
        responsibilities: []
      }]
    });
  };

  const removeWorkExperience = (index) => {
    const newWorkExp = formData.work_experience.filter((_, i) => i !== index);
    setFormData({ ...formData, work_experience: newWorkExp });
  };

  const updateWorkExperience = (index, field, value) => {
    const newWorkExp = [...formData.work_experience];
    newWorkExp[index][field] = value;
    setFormData({ ...formData, work_experience: newWorkExp });
  };

  const addProject = () => {
    setFormData({
      ...formData,
      projects: [...formData.projects, {
        title: '',
        role: '',
        environment: '',
        responsibilities: []
      }]
    });
  };

  const removeProject = (index) => {
    const newProjects = formData.projects.filter((_, i) => i !== index);
    setFormData({ ...formData, projects: newProjects });
  };

  const updateProject = (index, field, value) => {
    const newProjects = [...formData.projects];
    newProjects[index][field] = value;
    setFormData({ ...formData, projects: newProjects });
  };

  const updateProjectResponsibilities = (projIndex, responsibilities) => {
    const newProjects = [...formData.projects];
    newProjects[projIndex].responsibilities = responsibilities.split('\n').filter(r => r.trim());
    setFormData({ ...formData, projects: newProjects });
  };

  const handleSubmit = () => {
    onSave(formData);
  };

  return (
    <div className="max-w-5xl mx-auto">
      <Tabs defaultValue="basic" className="w-full">
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="basic">Basic Info</TabsTrigger>
          <TabsTrigger value="education">Education</TabsTrigger>
          <TabsTrigger value="experience">Work Experience</TabsTrigger>
          <TabsTrigger value="skills">Technical Skills</TabsTrigger>
          <TabsTrigger value="projects">Projects</TabsTrigger>
        </TabsList>

        <TabsContent value="basic" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Basic Information</CardTitle>
            </CardHeader>
            <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <Label>Full Name *</Label>
                <Input
                  value={formData.full_name}
                  onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                />
              </div>
              <div>
                <Label>Phone Number *</Label>
                <Input
                  value={formData.phone_number}
                  onChange={(e) => setFormData({ ...formData, phone_number: e.target.value })}
                />
              </div>
              <div>
                <Label>Total Experience (Years) *</Label>
                <Input
                  type="number"
                  step="0.5"
                  value={formData.total_experience}
                  onChange={(e) => setFormData({ ...formData, total_experience: parseFloat(e.target.value) })}
                />
              </div>
              <div>
                <Label>Relevant Experience (Years) *</Label>
                <Input
                  type="number"
                  step="0.5"
                  value={formData.relevant_experience}
                  onChange={(e) => setFormData({ ...formData, relevant_experience: parseFloat(e.target.value) })}
                />
              </div>
              <div>
                <Label>Primary Skill *</Label>
                <Select
                  options={skills.map(s => ({ value: s, label: s }))}
                  value={formData.primary_skill ? { value: formData.primary_skill, label: formData.primary_skill } : null}
                  onChange={(option) => setFormData({ ...formData, primary_skill: option.value })}
                />
              </div>
              <div>
                <Label>Secondary Skills</Label>
                <Select
                  isMulti
                  options={skills.map(s => ({ value: s, label: s }))}
                  value={formData.secondary_skills?.map(s => ({ value: s, label: s })) || []}
                  onChange={(options) => setFormData({ ...formData, secondary_skills: options.map(o => o.value) })}
                />
              </div>
              <div>
                <Label>Expected CTC</Label>
                <Input
                  value={formData.expected_ctc}
                  placeholder="e.g., 12 LPA"
                  onChange={(e) => setFormData({ ...formData, expected_ctc: e.target.value })}
                />
              </div>
              <div>
                <Label>Notice Period</Label>
                <Input
                  value={formData.notice_period}
                  placeholder="e.g., 30 days"
                  onChange={(e) => setFormData({ ...formData, notice_period: e.target.value })}
                />
              </div>
              <div>
                <Label>Preferred Location</Label>
                <Input
                  value={formData.preferred_location}
                  placeholder="e.g., Bangalore"
                  onChange={(e) => setFormData({ ...formData, preferred_location: e.target.value })}
                />
              </div>
              <div>
                <Label>Naukri Profile URL</Label>
                <Input
                  value={formData.naukri_profile_url}
                  placeholder="https://www.naukri.com/profile"
                  onChange={(e) => setFormData({ ...formData, naukri_profile_url: e.target.value })}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="education" className="space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="text-lg font-semibold">Education Details</h3>
            <Button onClick={addEducation} className="gap-2">
              <Plus className="h-4 w-4" />
              Add Education
            </Button>
          </div>
          
          {formData.education.map((edu, index) => (
            <Card key={index}>
              <CardHeader>
                <div className="flex justify-between items-center">
                  <CardTitle className="text-base">Education {index + 1}</CardTitle>
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={() => removeEducation(index)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </CardHeader>
              <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label>University *</Label>
                  <Input
                    value={edu.university}
                    onChange={(e) => updateEducation(index, 'university', e.target.value)}
                    placeholder="e.g., JNTU"
                  />
                </div>
                <div>
                  <Label>College *</Label>
                  <Input
                    value={edu.college}
                    onChange={(e) => updateEducation(index, 'college', e.target.value)}
                    placeholder="e.g., ABC Engineering College"
                  />
                </div>
                <div>
                  <Label>Department *</Label>
                  <Input
                    value={edu.department}
                    onChange={(e) => updateEducation(index, 'department', e.target.value)}
                    placeholder="e.g., Computer Science Engineering"
                  />
                </div>
                <div>
                  <Label>CGPA *</Label>
                  <Input
                    type="number"
                    step="0.01"
                    value={edu.cgpa}
                    onChange={(e) => updateEducation(index, 'cgpa', parseFloat(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Start Year *</Label>
                  <Input
                    type="number"
                    value={edu.start_year}
                    onChange={(e) => updateEducation(index, 'start_year', parseInt(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Passout Year *</Label>
                  <Input
                    type="number"
                    value={edu.passout_year}
                    onChange={(e) => updateEducation(index, 'passout_year', parseInt(e.target.value))}
                  />
                </div>
              </CardContent>
            </Card>
          ))}
          
          {formData.education.length === 0 && (
            <p className="text-center text-muted-foreground py-8">No education added yet. Click "Add Education" to start.</p>
          )}
        </TabsContent>

        <TabsContent value="experience" className="space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="text-lg font-semibold">Work Experience</h3>
            <Button onClick={addWorkExperience} className="gap-2">
              <Plus className="h-4 w-4" />
              Add Experience
            </Button>
          </div>
          
          {formData.work_experience.map((work, index) => (
            <Card key={index}>
              <CardHeader>
                <div className="flex justify-between items-center">
                  <CardTitle className="text-base">Experience {index + 1}</CardTitle>
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={() => removeWorkExperience(index)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </CardHeader>
              <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label>Company *</Label>
                  <Input
                    value={work.company}
                    onChange={(e) => updateWorkExperience(index, 'company', e.target.value)}
                  />
                </div>
                <div>
                  <Label>Designation *</Label>
                  <Input
                    value={work.designation}
                    onChange={(e) => updateWorkExperience(index, 'designation', e.target.value)}
                  />
                </div>
                <div>
                  <Label>From Date *</Label>
                  <Input
                    type="month"
                    value={work.from_date}
                    onChange={(e) => updateWorkExperience(index, 'from_date', e.target.value)}
                  />
                </div>
                <div>
                  <Label>To Date *</Label>
                  <Input
                    type="month"
                    value={work.to_date}
                    onChange={(e) => updateWorkExperience(index, 'to_date', e.target.value)}
                  />
                </div>
              </CardContent>
            </Card>
          ))}
          
          {formData.work_experience.length === 0 && (
            <p className="text-center text-muted-foreground py-8">No work experience added yet.</p>
          )}
        </TabsContent>

        <TabsContent value="skills" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Technical Skills Structure</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label>Operating System</Label>
                <Input
                  value={formData.technical_skills.operating_system}
                  onChange={(e) => setFormData({
                    ...formData,
                    technical_skills: { ...formData.technical_skills, operating_system: e.target.value }
                  })}
                  placeholder="WINDOWS FAMILY"
                />
              </div>
              <div>
                <Label>RDBMS</Label>
                <Input
                  value={formData.technical_skills.rdbms}
                  onChange={(e) => setFormData({
                    ...formData,
                    technical_skills: { ...formData.technical_skills, rdbms: e.target.value }
                  })}
                  placeholder="SQL Server, PostgreSQL, MySQL, MongoDB"
                />
              </div>
              <div>
                <Label>ETL Tools</Label>
                <Input
                  value={formData.technical_skills.etl_tools}
                  onChange={(e) => setFormData({
                    ...formData,
                    technical_skills: { ...formData.technical_skills, etl_tools: e.target.value }
                  })}
                  placeholder="Query Editor, SSIS, Data Modeling, Power Automate"
                />
              </div>
              <div>
                <Label>Reporting Tools</Label>
                <Input
                  value={formData.technical_skills.reporting_tools}
                  onChange={(e) => setFormData({
                    ...formData,
                    technical_skills: { ...formData.technical_skills, reporting_tools: e.target.value }
                  })}
                  placeholder="Power BI Desktop, Power BI Service, Tableau"
                />
              </div>
              <div>
                <Label>Query Language</Label>
                <Input
                  value={formData.technical_skills.query_language}
                  onChange={(e) => setFormData({
                    ...formData,
                    technical_skills: { ...formData.technical_skills, query_language: e.target.value }
                  })}
                  placeholder="DAX, SQL, Python"
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="projects" className="space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="text-lg font-semibold">Projects</h3>
            <Button onClick={addProject} className="gap-2">
              <Plus className="h-4 w-4" />
              Add Project
            </Button>
          </div>
          
          {formData.projects.map((project, index) => (
            <Card key={index}>
              <CardHeader>
                <div className="flex justify-between items-center">
                  <CardTitle className="text-base">Project {index + 1}</CardTitle>
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={() => removeProject(index)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <Label>Project Title *</Label>
                    <Input
                      value={project.title}
                      onChange={(e) => updateProject(index, 'title', e.target.value)}
                    />
                  </div>
                  <div>
                    <Label>Role *</Label>
                    <Input
                      value={project.role}
                      onChange={(e) => updateProject(index, 'role', e.target.value)}
                      placeholder="e.g., BI Developer"
                    />
                  </div>
                  <div>
                    <Label>Environment *</Label>
                    <Input
                      value={project.environment}
                      onChange={(e) => updateProject(index, 'environment', e.target.value)}
                      placeholder="e.g., Power BI, SQL Server"
                    />
                  </div>
                </div>
                <div>
                  <Label>Responsibilities (One per line) *</Label>
                  <Textarea
                    rows={8}
                    value={project.responsibilities.join('\n')}
                    onChange={(e) => updateProjectResponsibilities(index, e.target.value)}
                    placeholder="Enter each responsibility on a new line..."
                  />
                </div>
              </CardContent>
            </Card>
          ))}
          
          {formData.projects.length === 0 && (
            <p className="text-center text-muted-foreground py-8">No projects added yet.</p>
          )}
        </TabsContent>
      </Tabs>

      <div className="flex justify-end gap-4 mt-6">
        <Button variant="outline" onClick={onCancel}>Cancel</Button>
        <Button onClick={handleSubmit}>Save All Changes</Button>
      </div>
    </div>
  );
};
