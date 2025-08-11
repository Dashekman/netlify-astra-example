#!/usr/bin/env python3
"""
Enhanced Backend API Testing with Valid Session
Tests full CRUD functionality with authenticated requests
"""

import asyncio
import aiohttp
import json
import uuid
from datetime import datetime
from typing import Dict, Optional

# Backend URL from frontend/.env
BACKEND_URL = "https://d04ce299-d523-46b5-83ab-de4aed3d3ac4.preview.emergentagent.com/api"
TEST_SESSION_TOKEN = "test_session_token_123"

class EnhancedIdeaLoggerTester:
    def __init__(self):
        self.session_token = TEST_SESSION_TOKEN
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

    async def make_request(self, method: str, endpoint: str, headers: Optional[Dict] = None, data: Optional[Dict] = None) -> tuple:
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

    async def test_authenticated_operations(self):
        """Test full CRUD operations with valid session"""
        print("\n🔐 Testing Authenticated Operations...")
        
        headers = {"X-Session-ID": self.session_token}
        
        # Test 1: Get current user info
        status, response = await self.make_request("GET", "/auth/me", headers=headers)
        
        if status == 200 and isinstance(response, dict) and "email" in response:
            await self.log_result("auth", "Get Current User", True,
                                f"Successfully retrieved user info: {response.get('email')}")
        else:
            await self.log_result("auth", "Get Current User", False,
                                f"Failed to get user info: {status} - {response}")

        # Test 2: Create a new idea
        idea_data = {
            "title": "Revolutionary Machine Learning Algorithm",
            "description": "A breakthrough approach to neural network optimization that could revolutionize AI training efficiency",
            "category": "Artificial Intelligence",
            "tags": ["ML", "AI", "Innovation", "Research"],
            "priority": "high"
        }
        
        status, response = await self.make_request("POST", "/ideas", headers=headers, data=idea_data)
        
        if status == 200 and isinstance(response, dict) and "id" in response:
            idea_id = response["id"]
            self.created_ideas.append(idea_id)
            await self.log_result("crud", "Create Idea", True,
                                f"Successfully created idea with ID: {idea_id}")
        else:
            await self.log_result("crud", "Create Idea", False,
                                f"Failed to create idea: {status} - {response}")
            return

        # Test 3: Get all ideas
        status, response = await self.make_request("GET", "/ideas", headers=headers)
        
        if status == 200 and isinstance(response, list):
            await self.log_result("crud", "Get All Ideas", True,
                                f"Successfully retrieved {len(response)} ideas")
        else:
            await self.log_result("crud", "Get All Ideas", False,
                                f"Failed to get ideas: {status} - {response}")

        # Test 4: Get specific idea
        if self.created_ideas:
            idea_id = self.created_ideas[0]
            status, response = await self.make_request("GET", f"/ideas/{idea_id}", headers=headers)
            
            if status == 200 and isinstance(response, dict) and response.get("id") == idea_id:
                await self.log_result("crud", "Get Specific Idea", True,
                                    f"Successfully retrieved idea: {response.get('title')}")
            else:
                await self.log_result("crud", "Get Specific Idea", False,
                                    f"Failed to get specific idea: {status} - {response}")

        # Test 5: Update idea
        if self.created_ideas:
            idea_id = self.created_ideas[0]
            update_data = {
                "title": "Updated: Revolutionary ML Algorithm",
                "status": "completed",
                "priority": "urgent"
            }
            
            status, response = await self.make_request("PUT", f"/ideas/{idea_id}", headers=headers, data=update_data)
            
            if status == 200 and isinstance(response, dict) and response.get("title") == update_data["title"]:
                await self.log_result("crud", "Update Idea", True,
                                    f"Successfully updated idea: {response.get('title')}")
            else:
                await self.log_result("crud", "Update Idea", False,
                                    f"Failed to update idea: {status} - {response}")

        # Test 6: Search functionality
        status, response = await self.make_request("GET", "/ideas?search=ML", headers=headers)
        
        if status == 200 and isinstance(response, list):
            await self.log_result("search", "Search by Text", True,
                                f"Search returned {len(response)} results")
        else:
            await self.log_result("search", "Search by Text", False,
                                f"Search failed: {status} - {response}")

        # Test 7: Filter by status
        status, response = await self.make_request("GET", "/ideas?status=completed", headers=headers)
        
        if status == 200 and isinstance(response, list):
            await self.log_result("search", "Filter by Status", True,
                                f"Status filter returned {len(response)} results")
        else:
            await self.log_result("search", "Filter by Status", False,
                                f"Status filter failed: {status} - {response}")

        # Test 8: Filter by priority
        status, response = await self.make_request("GET", "/ideas?priority=urgent", headers=headers)
        
        if status == 200 and isinstance(response, list):
            await self.log_result("search", "Filter by Priority", True,
                                f"Priority filter returned {len(response)} results")
        else:
            await self.log_result("search", "Filter by Priority", False,
                                f"Priority filter failed: {status} - {response}")

        # Test 9: Get categories
        status, response = await self.make_request("GET", "/categories", headers=headers)
        
        if status == 200 and isinstance(response, list):
            await self.log_result("aggregation", "Get Categories", True,
                                f"Retrieved {len(response)} categories")
        else:
            await self.log_result("aggregation", "Get Categories", False,
                                f"Failed to get categories: {status} - {response}")

        # Test 10: Get tags
        status, response = await self.make_request("GET", "/tags", headers=headers)
        
        if status == 200 and isinstance(response, list):
            await self.log_result("aggregation", "Get Tags", True,
                                f"Retrieved {len(response)} tags")
        else:
            await self.log_result("aggregation", "Get Tags", False,
                                f"Failed to get tags: {status} - {response}")

        # Test 11: Delete idea
        if self.created_ideas:
            idea_id = self.created_ideas[0]
            status, response = await self.make_request("DELETE", f"/ideas/{idea_id}", headers=headers)
            
            if status == 200 and isinstance(response, dict) and "message" in response:
                await self.log_result("crud", "Delete Idea", True,
                                    f"Successfully deleted idea: {response.get('message')}")
            else:
                await self.log_result("crud", "Delete Idea", False,
                                    f"Failed to delete idea: {status} - {response}")

    def print_summary(self):
        """Print comprehensive test summary"""
        print("\n" + "="*80)
        print("🧪 ENHANCED BACKEND API TEST SUMMARY")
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

async def main():
    """Run enhanced backend tests"""
    print("🚀 Starting Enhanced Backend API Tests with Valid Session")
    print("="*80)
    
    tester = EnhancedIdeaLoggerTester()
    
    try:
        await tester.test_authenticated_operations()
        
    except Exception as e:
        print(f"❌ Critical error during testing: {e}")
    
    finally:
        tester.print_summary()

if __name__ == "__main__":
    asyncio.run(main())