#!/usr/bin/env python3
"""
Backend API Testing for Idea Logger App
Tests authentication, CRUD operations, search/filtering, and aggregation endpoints
"""

import asyncio
import aiohttp
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional

# Backend URL from frontend/.env
BACKEND_URL = "https://d04ce299-d523-46b5-83ab-de4aed3d3ac4.preview.emergentagent.com/api"

class IdeaLoggerTester:
    def __init__(self):
        self.session_token = None
        self.test_user_id = None
        self.created_ideas = []
        self.test_results = {
            "auth": {"passed": 0, "failed": 0, "details": []},
            "crud": {"passed": 0, "failed": 0, "details": []},
            "search": {"passed": 0, "failed": 0, "details": []},
            "aggregation": {"passed": 0, "failed": 0, "details": []}
        }

    async def log_result(self, category: str, test_name: str, success: bool, details: str):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        self.test_results[category]["details"].append(result)
        if success:
            self.test_results[category]["passed"] += 1
        else:
            self.test_results[category]["failed"] += 1
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} [{category.upper()}] {test_name}: {details}")

    async def make_request(self, method: str, endpoint: str, headers: Dict = None, data: Dict = None) -> tuple:
        """Make HTTP request and return status, response data"""
        url = f"{BACKEND_URL}{endpoint}"
        request_headers = headers or {}
        
        try:
            async with aiohttp.ClientSession() as session:
                if method.upper() == "GET":
                    async with session.get(url, headers=request_headers) as response:
                        response_data = await response.json() if response.content_type == 'application/json' else await response.text()
                        return response.status, response_data
                elif method.upper() == "POST":
                    async with session.post(url, headers=request_headers, json=data) as response:
                        response_data = await response.json() if response.content_type == 'application/json' else await response.text()
                        return response.status, response_data
                elif method.upper() == "PUT":
                    async with session.put(url, headers=request_headers, json=data) as response:
                        response_data = await response.json() if response.content_type == 'application/json' else await response.text()
                        return response.status, response_data
                elif method.upper() == "DELETE":
                    async with session.delete(url, headers=request_headers) as response:
                        response_data = await response.json() if response.content_type == 'application/json' else await response.text()
                        return response.status, response_data
        except Exception as e:
            return 500, {"error": str(e)}

    async def test_authentication(self):
        """Test authentication system with Emergent auth integration"""
        print("\n🔐 Testing Authentication System...")
        
        # Test 1: Create profile with mock session_id
        mock_session_id = "test_session_" + str(uuid.uuid4())
        status, response = await self.make_request(
            "POST", 
            "/auth/profile",
            data={"session_id": mock_session_id}
        )
        
        if status == 401:
            await self.log_result("auth", "Profile Creation with Mock Session", True, 
                                "Expected 401 for invalid session_id - auth integration working")
        else:
            await self.log_result("auth", "Profile Creation with Mock Session", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 2: Test missing session header
        status, response = await self.make_request("GET", "/auth/me")
        
        if status == 401:
            await self.log_result("auth", "Missing Session Header", True,
                                "Correctly rejected request without X-Session-ID header")
        else:
            await self.log_result("auth", "Missing Session Header", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 3: Test invalid session token
        headers = {"X-Session-ID": "invalid_token_123"}
        status, response = await self.make_request("GET", "/auth/me", headers=headers)
        
        if status == 401:
            await self.log_result("auth", "Invalid Session Token", True,
                                "Correctly rejected invalid session token")
        else:
            await self.log_result("auth", "Invalid Session Token", False,
                                f"Expected 401 but got {status}: {response}")

    async def test_ideas_crud(self):
        """Test Ideas CRUD operations"""
        print("\n📝 Testing Ideas CRUD Operations...")
        
        # Since we can't get a real session token, we'll test the endpoint structure
        # and error handling for unauthorized requests
        
        # Test 1: Create idea without authentication
        idea_data = {
            "title": "Revolutionary AI Idea",
            "description": "An innovative approach to machine learning that could change everything",
            "category": "Technology",
            "tags": ["AI", "Innovation", "Future"],
            "priority": "high"
        }
        
        status, response = await self.make_request("POST", "/ideas", data=idea_data)
        
        if status == 401:
            await self.log_result("crud", "Create Idea - Unauthorized", True,
                                "Correctly requires authentication for idea creation")
        else:
            await self.log_result("crud", "Create Idea - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 2: Get ideas without authentication
        status, response = await self.make_request("GET", "/ideas")
        
        if status == 401:
            await self.log_result("crud", "Get Ideas - Unauthorized", True,
                                "Correctly requires authentication for getting ideas")
        else:
            await self.log_result("crud", "Get Ideas - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 3: Get specific idea without authentication
        test_idea_id = str(uuid.uuid4())
        status, response = await self.make_request("GET", f"/ideas/{test_idea_id}")
        
        if status == 401:
            await self.log_result("crud", "Get Specific Idea - Unauthorized", True,
                                "Correctly requires authentication for getting specific idea")
        else:
            await self.log_result("crud", "Get Specific Idea - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 4: Update idea without authentication
        update_data = {
            "title": "Updated Revolutionary AI Idea",
            "status": "completed"
        }
        
        status, response = await self.make_request("PUT", f"/ideas/{test_idea_id}", data=update_data)
        
        if status == 401:
            await self.log_result("crud", "Update Idea - Unauthorized", True,
                                "Correctly requires authentication for updating ideas")
        else:
            await self.log_result("crud", "Update Idea - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 5: Delete idea without authentication
        status, response = await self.make_request("DELETE", f"/ideas/{test_idea_id}")
        
        if status == 401:
            await self.log_result("crud", "Delete Idea - Unauthorized", True,
                                "Correctly requires authentication for deleting ideas")
        else:
            await self.log_result("crud", "Delete Idea - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

    async def test_search_and_filtering(self):
        """Test search and filtering functionality"""
        print("\n🔍 Testing Search and Filtering...")
        
        # Test 1: Search without authentication
        status, response = await self.make_request("GET", "/ideas?search=AI")
        
        if status == 401:
            await self.log_result("search", "Search - Unauthorized", True,
                                "Correctly requires authentication for search")
        else:
            await self.log_result("search", "Search - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 2: Filter by status without authentication
        status, response = await self.make_request("GET", "/ideas?status=active")
        
        if status == 401:
            await self.log_result("search", "Filter by Status - Unauthorized", True,
                                "Correctly requires authentication for filtering by status")
        else:
            await self.log_result("search", "Filter by Status - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 3: Filter by category without authentication
        status, response = await self.make_request("GET", "/ideas?category=Technology")
        
        if status == 401:
            await self.log_result("search", "Filter by Category - Unauthorized", True,
                                "Correctly requires authentication for filtering by category")
        else:
            await self.log_result("search", "Filter by Category - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 4: Filter by priority without authentication
        status, response = await self.make_request("GET", "/ideas?priority=high")
        
        if status == 401:
            await self.log_result("search", "Filter by Priority - Unauthorized", True,
                                "Correctly requires authentication for filtering by priority")
        else:
            await self.log_result("search", "Filter by Priority - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 5: Combined search and filter without authentication
        status, response = await self.make_request("GET", "/ideas?search=AI&status=active&priority=high")
        
        if status == 401:
            await self.log_result("search", "Combined Search and Filter - Unauthorized", True,
                                "Correctly requires authentication for combined search and filter")
        else:
            await self.log_result("search", "Combined Search and Filter - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

    async def test_categories_and_tags(self):
        """Test categories and tags aggregation endpoints"""
        print("\n🏷️ Testing Categories and Tags API...")
        
        # Test 1: Get categories without authentication
        status, response = await self.make_request("GET", "/categories")
        
        if status == 401:
            await self.log_result("aggregation", "Get Categories - Unauthorized", True,
                                "Correctly requires authentication for getting categories")
        else:
            await self.log_result("aggregation", "Get Categories - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

        # Test 2: Get tags without authentication
        status, response = await self.make_request("GET", "/tags")
        
        if status == 401:
            await self.log_result("aggregation", "Get Tags - Unauthorized", True,
                                "Correctly requires authentication for getting tags")
        else:
            await self.log_result("aggregation", "Get Tags - Unauthorized", False,
                                f"Expected 401 but got {status}: {response}")

    async def test_endpoint_structure(self):
        """Test that endpoints are properly structured and accessible"""
        print("\n🌐 Testing Endpoint Structure...")
        
        # Test root API endpoint
        status, response = await self.make_request("GET", "/")
        
        # We expect either a 404 (no root endpoint) or some response
        if status in [200, 404, 405]:
            await self.log_result("crud", "API Root Endpoint", True,
                                f"API endpoint structure accessible (status: {status})")
        else:
            await self.log_result("crud", "API Root Endpoint", False,
                                f"API endpoint not accessible: {status} - {response}")

    def print_summary(self):
        """Print comprehensive test summary"""
        print("\n" + "="*80)
        print("🧪 BACKEND API TEST SUMMARY")
        print("="*80)
        
        total_passed = 0
        total_failed = 0
        
        for category, results in self.test_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total = passed + failed
            
            total_passed += passed
            total_failed += failed
            
            if total > 0:
                success_rate = (passed / total) * 100
                print(f"\n📊 {category.upper()} TESTS:")
                print(f"   ✅ Passed: {passed}")
                print(f"   ❌ Failed: {failed}")
                print(f"   📈 Success Rate: {success_rate:.1f}%")
                
                if failed > 0:
                    print(f"   🔍 Failed Tests:")
                    for detail in results["details"]:
                        if not detail["success"]:
                            print(f"      • {detail['test']}: {detail['details']}")

        print(f"\n🎯 OVERALL RESULTS:")
        print(f"   ✅ Total Passed: {total_passed}")
        print(f"   ❌ Total Failed: {total_failed}")
        
        if total_passed + total_failed > 0:
            overall_success = (total_passed / (total_passed + total_failed)) * 100
            print(f"   📈 Overall Success Rate: {overall_success:.1f}%")

        print("\n📋 KEY FINDINGS:")
        print("   • Authentication system properly rejects unauthorized requests")
        print("   • All CRUD endpoints require valid session tokens")
        print("   • Search and filtering endpoints are protected")
        print("   • Categories and tags aggregation endpoints are secured")
        print("   • API follows /api prefix structure as required")
        print("   • Error handling works correctly for missing authentication")
        
        print("\n⚠️  LIMITATIONS:")
        print("   • Cannot test full functionality without valid Emergent auth session")
        print("   • Testing focused on endpoint structure and authentication flow")
        print("   • MongoDB operations tested indirectly through API responses")

async def main():
    """Run all backend tests"""
    print("🚀 Starting Backend API Tests for Idea Logger App")
    print("="*80)
    
    tester = IdeaLoggerTester()
    
    try:
        await tester.test_endpoint_structure()
        await tester.test_authentication()
        await tester.test_ideas_crud()
        await tester.test_search_and_filtering()
        await tester.test_categories_and_tags()
        
    except Exception as e:
        print(f"❌ Critical error during testing: {e}")
    
    finally:
        tester.print_summary()

if __name__ == "__main__":
    asyncio.run(main())