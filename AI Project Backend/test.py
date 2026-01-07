"""
Test script for Music Recommender Backend
Run: python test.py
"""
import requests
import json
import time

BASE_URL = "http://localhost:5000"

def print_section(title):
    """Print a formatted section title"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def test_endpoint(endpoint, params, description):
    """Test a single API endpoint"""
    print(f"\n🔍 {description}")
    print(f"   URL: {BASE_URL}/{endpoint}")
    print(f"   Parameters: {params}")
    
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=10)
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success!")
            
            # Pretty print the response
            if "recommendations" in data:
                print(f"\n   📊 Found {data.get('count', len(data['recommendations']))} recommendations:")
                for i, rec in enumerate(data["recommendations"], 1):
                    name = rec.get('track_name', 'Unknown')
                    artist = rec.get('track_artist', 'Unknown')
                    score = rec.get('similarity_score', 'N/A')
                    print(f"      {i}. {name} - {artist} (score: {score})")
            elif "matches_found" in data:
                print(f"\n   🔎 Search found {data['matches_found']} matches")
                print(f"   🎯 Selected: {data['selected_song']['name']}")
                print(f"   🎤 Artist: {data['selected_song']['artist']}")
                
                if data['recommendations']:
                    print(f"\n   📊 Recommendations:")
                    for i, rec in enumerate(data["recommendations"], 1):
                        name = rec.get('track_name', 'Unknown')
                        artist = rec.get('track_artist', 'Unknown')
                        print(f"      {i}. {name} - {artist}")
            
            return True
            
        else:
            print(f"   ❌ Error: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Cannot connect to {BASE_URL}")
        print("      Make sure Flask server is running: python app.py")
        return False
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
        return False

def main():
    """Main test function"""
    print_section("🎵 MUSIC RECOMMENDER BACKEND TEST")
    
    # Wait a moment for server to start if needed
    time.sleep(1)
    
    # Test 1: Home endpoint
    print("\n1️⃣ Testing Home Endpoint")
    test_endpoint("", {}, "API Information")
    
    # Test 2: Stats endpoint
    print("\n2️⃣ Testing Stats Endpoint")
    test_endpoint("stats", {}, "Dataset Statistics")
    
    # Test 3: Exact match recommendation
    print("\n3️⃣ Testing Exact Match Recommendation")
    test_endpoint("recommend", {"song": "Shape of You", "n": 3}, "Recommend similar to 'Shape of You'")
    
    # Test 4: Search with partial match
    print("\n4️⃣ Testing Search Recommendation")
    test_endpoint("search", {"q": "love", "n": 3}, "Search for songs with 'love' and recommend")
    
    # Test 5: Error cases
    print("\n5️⃣ Testing Error Cases")
    
    # Missing parameter
    test_endpoint("recommend", {}, "Missing 'song' parameter (should fail)")
    
    # Song not found
    test_endpoint("recommend", {"song": "ThisSongDoesNotExist123", "n": 2}, 
                  "Non-existent song (should fail gracefully)")
    
    # Invalid n parameter
    test_endpoint("recommend", {"song": "test", "n": -1}, "Invalid n parameter")
    
    print_section("📊 TEST SUMMARY")
    print("\n✅ Backend test completed!")
    print("\n📝 To use the API:")
    print("   1. Start server: python app.py")
    print("   2. Test endpoints with:")
    print("      - Browser: http://localhost:5000/recommend?song=Shape%20of%20You")
    print("      - curl: curl 'http://localhost:5000/search?q=love&n=3'")
    print("      - Python: requests.get('http://localhost:5000/stats')")

def quick_test():
    """Quick test without waiting for server"""
    print("🚀 Quick API Test")
    
    endpoints = [
        ("", "API Info"),
        ("stats", "Dataset Stats"),
        ("recommend?song=test&n=2", "Recommendation"),
        ("search?q=love&n=2", "Search")
    ]
    
    for endpoint, desc in endpoints:
        url = f"{BASE_URL}/{endpoint}"
        print(f"\n{desc}: {url}")
        try:
            r = requests.get(url, timeout=5)
            print(f"   Status: {r.status_code}")
            if r.status_code == 200:
                print("   ✅ OK")
        except:
            print("   ❌ Cannot connect (is server running?)")

if __name__ == "__main__":
    # Check if we should run quick test
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        quick_test()
    else:
        main()