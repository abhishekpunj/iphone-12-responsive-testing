#!/usr/bin/env python3
"""
Basic Usage Example for Responsive Website Tester

This example demonstrates the most common usage patterns for testing
websites with the responsive testing framework.
"""

import asyncio
import sys
import os

# Add parent directory to path to import the tester
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from responsive_website_tester import ResponsiveWebsiteTester


async def test_single_website():
    """Test a single website with basic configuration"""
    
    print("🔍 Testing Single Website Example")
    print("=" * 50)
    
    # Website to test
    url = "https://example.com"
    
    # Create tester with Firefox for better compatibility
    tester = ResponsiveWebsiteTester(url, "examples/basic_test_results", "firefox")
    
    # Configure test settings
    tester.max_pages_to_test = 3
    tester.timeout = 30000  # 30 seconds
    
    try:
        # Setup browser (headless mode for example)
        await tester.setup_browser(headless=True)
        
        print(f"📱 Testing: {url}")
        print("📏 Viewport: iPhone 12 (390x844px)")
        print("🔄 Running responsive tests...")
        
        # Run the test
        result = await tester.run_test()
        
        # Generate reports
        html_report = tester.generate_html_report(result)
        json_report = tester.generate_json_report(result)
        
        print(f"\n✅ Test completed!")
        print(f"📊 Issues found: {result.total_issues}")
        print(f"📄 Pages tested: {result.pages_tested}")
        print(f"🧩 Sections tested: {result.sections_tested}")
        print(f"⏱️ Duration: {result.test_duration:.1f}s")
        print(f"\n📋 Reports generated:")
        print(f"   📄 HTML: {html_report}")
        print(f"   📊 JSON: {json_report}")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
    finally:
        # Always cleanup
        await tester.cleanup()


async def test_multiple_websites():
    """Test multiple websites in sequence"""
    
    print("\n🔍 Testing Multiple Websites Example")
    print("=" * 50)
    
    # List of websites to test
    websites = [
        "https://example.com",
        "https://httpbin.org",
        "https://jsonplaceholder.typicode.com"
    ]
    
    results = []
    
    for i, url in enumerate(websites, 1):
        print(f"\n📱 Testing {i}/{len(websites)}: {url}")
        
        # Create separate tester for each website
        tester = ResponsiveWebsiteTester(
            url, 
            f"examples/multi_test_results/site_{i}", 
            "chromium"  # Use Chromium for speed in batch testing
        )
        
        tester.max_pages_to_test = 2  # Quick test
        tester.timeout = 20000  # 20 seconds
        
        try:
            await tester.setup_browser(headless=True)
            result = await tester.run_test()
            
            # Generate HTML report
            html_report = tester.generate_html_report(result)
            results.append((url, result, html_report))
            
            print(f"   ✅ {result.total_issues} issues found")
            
        except Exception as e:
            print(f"   ❌ Failed: {str(e)}")
            results.append((url, None, None))
        finally:
            await tester.cleanup()
    
    # Summary
    print(f"\n📊 BATCH TEST SUMMARY")
    print("=" * 50)
    for url, result, report in results:
        if result:
            print(f"✅ {url}: {result.total_issues} issues ({result.test_duration:.1f}s)")
        else:
            print(f"❌ {url}: Test failed")


async def main():
    """Run all examples"""
    print("🚀 Responsive Website Tester - Examples")
    print("=" * 60)
    
    # Run basic example
    await test_single_website()
    
    # Run multiple websites example
    await test_multiple_websites()
    
    print("\n🎉 All examples completed!")
    print("\nCheck the examples/ directory for generated reports.")


if __name__ == "__main__":
    # Run the examples
    asyncio.run(main())
