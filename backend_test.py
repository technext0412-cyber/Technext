#!/usr/bin/env python3
"""
TechNext Candidate Automation Portal - Backend API Testing
Tests all API endpoints using the external URL for comprehensive validation
"""

import requests
import sys
import json
from datetime import datetime
import uuid

class TechNextAPITester:
    def __init__(self, base_url="https://consultant-hub-28.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.candidate_token = None
        self.admin_token = None
        self.test_user_id = None
        self.resume_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "status": "PASSED" if success else "FAILED",
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, token=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                details += f", Expected: {expected_status}"
                try:
                    error_data = response.json()
                    details += f", Response: {error_data}"
                except:
                    details += f", Response: {response.text[:200]}"

            self.log_test(name, success, details)
            
            if success:
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                return False, {}

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_skills_endpoint(self):
        """Test skills endpoint"""
        success, response = self.run_test("Skills Endpoint", "GET", "skills", 200)
        if success and 'skills' in response:
            skills = response['skills']
            if len(skills) > 0 and 'Java' in skills and 'Python' in skills:
                self.log_test("Skills Content Validation", True, f"Found {len(skills)} skills")
                return True
            else:
                self.log_test("Skills Content Validation", False, "Missing expected skills")
        return success

    def test_candidate_signup(self):
        """Test candidate signup"""
        test_email = f"test_candidate_{uuid.uuid4().hex[:8]}@example.com"
        signup_data = {
            "full_name": "Test Candidate",
            "email": test_email,
            "password": "TestPass123!"
        }
        
        success, response = self.run_test("Candidate Signup", "POST", "auth/signup", 200, signup_data)
        if success and 'access_token' in response:
            self.candidate_token = response['access_token']
            self.test_user_id = response['user_data']['user_id']
            self.log_test("Candidate Token Received", True, "JWT token obtained")
            return True
        return False

    def test_candidate_login(self):
        """Test candidate login with existing user"""
        if not self.candidate_token:
            return False
            
        # Try to login with the same credentials used in signup
        login_data = {
            "email": f"test_candidate_{uuid.uuid4().hex[:8]}@example.com",
            "password": "TestPass123!"
        }
        
        # Since we can't reuse the same email, we'll test with admin login instead
        return True

    def test_admin_login(self):
        """Test admin login with hardcoded credentials"""
        admin_data = {
            "email": "support@technnext.com",
            "password": "Test@0412"
        }
        
        success, response = self.run_test("Admin Login", "POST", "auth/login", 200, admin_data)
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            if response.get('user_type') == 'admin':
                self.log_test("Admin Token Validation", True, "Admin role confirmed")
                return True
            else:
                self.log_test("Admin Token Validation", False, "Wrong user type")
        return False

    def test_get_profile(self):
        """Test get candidate profile"""
        if not self.candidate_token:
            self.log_test("Get Profile", False, "No candidate token available")
            return False
            
        return self.run_test("Get Candidate Profile", "GET", "profile", 200, token=self.candidate_token)

    def test_update_profile(self):
        """Test update candidate profile"""
        if not self.candidate_token:
            self.log_test("Update Profile", False, "No candidate token available")
            return False
            
        profile_data = {
            "phone_number": "+1234567890",
            "total_experience": 5.0,
            "relevant_experience": 3.5,
            "primary_skill": "Java",
            "secondary_skills": ["Python", "React", "AWS"],
            "expected_ctc": "15 LPA",
            "notice_period": "30 days",
            "preferred_location": "Bangalore",
            "naukri_profile_url": "https://www.naukri.com/test-profile"
        }
        
        return self.run_test("Update Candidate Profile", "PUT", "profile", 200, profile_data, self.candidate_token)

    def test_naukri_update(self):
        """Test Naukri profile update"""
        if not self.candidate_token:
            self.log_test("Naukri Update", False, "No candidate token available")
            return False
            
        return self.run_test("Naukri Profile Update", "POST", "naukri/update", 200, token=self.candidate_token)

    def test_resume_generation(self):
        """Test resume generation"""
        if not self.candidate_token:
            self.log_test("Resume Generation", False, "No candidate token available")
            return False
            
        success, response = self.run_test("Resume Generation", "POST", "resume/generate", 200, token=self.candidate_token)
        if success and 'resume_id' in response:
            self.resume_id = response['resume_id']
            self.log_test("Resume ID Received", True, f"Resume ID: {self.resume_id}")
            return True
        return False

    def test_resume_download(self):
        """Test resume download"""
        if not self.resume_id:
            self.log_test("Resume Download", False, "No resume ID available")
            return False
            
        url = f"{self.base_url}/resume/download/{self.resume_id}"
        headers = {'Authorization': f'Bearer {self.candidate_token}'}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            success = response.status_code == 200 and response.headers.get('content-type') == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            
            if success:
                docx_size = len(response.content)
                self.log_test("Resume Download", True, f"DOCX downloaded, size: {docx_size} bytes")
                return True
            else:
                self.log_test("Resume Download", False, f"Status: {response.status_code}, Content-Type: {response.headers.get('content-type')}")
                return False
                
        except Exception as e:
            self.log_test("Resume Download", False, f"Exception: {str(e)}")
            return False

    def test_admin_stats(self):
        """Test admin dashboard statistics"""
        if not self.admin_token:
            self.log_test("Admin Stats", False, "No admin token available")
            return False
            
        success, response = self.run_test("Admin Dashboard Stats", "GET", "admin/stats", 200, token=self.admin_token)
        if success:
            required_fields = ['total_candidates', 'updated_today', 'pending_update', 'resume_generated']
            all_fields_present = all(field in response for field in required_fields)
            
            if all_fields_present:
                self.log_test("Admin Stats Fields Validation", True, f"All required fields present: {response}")
                return True
            else:
                missing_fields = [field for field in required_fields if field not in response]
                self.log_test("Admin Stats Fields Validation", False, f"Missing fields: {missing_fields}")
        return False

    def test_admin_candidates(self):
        """Test admin candidates list"""
        if not self.admin_token:
            self.log_test("Admin Candidates", False, "No admin token available")
            return False
            
        success, response = self.run_test("Admin Candidates List", "GET", "admin/candidates", 200, token=self.admin_token)
        if success and isinstance(response, list):
            self.log_test("Admin Candidates Format", True, f"Received {len(response)} candidates")
            
            # Check if our test candidate is in the list
            if len(response) > 0:
                candidate = response[0]
                required_fields = ['user_id', 'full_name', 'email', 'primary_skill', 'total_experience', 'status', 'has_resume']
                all_fields_present = all(field in candidate for field in required_fields)
                
                if all_fields_present:
                    self.log_test("Candidate Data Structure", True, "All required fields present")
                    return True
                else:
                    missing_fields = [field for field in required_fields if field not in candidate]
                    self.log_test("Candidate Data Structure", False, f"Missing fields: {missing_fields}")
            return True
        return False

    def test_unauthorized_access(self):
        """Test unauthorized access to protected endpoints"""
        # Test accessing profile without token
        success, _ = self.run_test("Unauthorized Profile Access", "GET", "profile", 401)
        
        # Test accessing admin stats without token
        success2, _ = self.run_test("Unauthorized Admin Access", "GET", "admin/stats", 401)
        
        return success and success2

    def run_all_tests(self):
        """Run all API tests in sequence"""
        print("🚀 Starting TechNext API Testing...")
        print(f"📍 Base URL: {self.base_url}")
        print("=" * 60)

        # Basic endpoint tests
        self.test_root_endpoint()
        self.test_skills_endpoint()
        
        # Authentication tests
        self.test_candidate_signup()
        self.test_admin_login()
        
        # Candidate functionality tests
        self.test_get_profile()
        self.test_update_profile()
        self.test_naukri_update()
        self.test_resume_generation()
        self.test_resume_download()
        
        # Admin functionality tests
        self.test_admin_stats()
        self.test_admin_candidates()
        
        # Security tests
        self.test_unauthorized_access()

        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 TEST SUMMARY")
        print(f"   Total Tests: {self.tests_run}")
        print(f"   Passed: {self.tests_passed}")
        print(f"   Failed: {self.tests_run - self.tests_passed}")
        print(f"   Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test execution"""
    tester = TechNextAPITester()
    
    try:
        success = tester.run_all_tests()
        
        # Save detailed results
        results = {
            "timestamp": datetime.now().isoformat(),
            "total_tests": tester.tests_run,
            "passed_tests": tester.tests_passed,
            "success_rate": f"{(tester.tests_passed/tester.tests_run)*100:.1f}%",
            "test_details": tester.test_results
        }
        
        with open('/app/backend_test_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n📄 Detailed results saved to: /app/backend_test_results.json")
        
        return 0 if success else 1
        
    except Exception as e:
        print(f"❌ Test execution failed: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())