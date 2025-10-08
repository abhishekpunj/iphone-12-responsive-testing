#!/usr/bin/env python3
"""
CI/CD Integration Example for Responsive Website Tester

This example demonstrates how to integrate responsive testing
into continuous integration and deployment pipelines.
"""

import asyncio
import sys
import os
import json
from datetime import datetime

# Add parent directory to path to import the tester
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from responsive_website_tester import ResponsiveWebsiteTester


class ContinuousResponsiveTesting:
    """CI/CD integration for responsive website testing"""
    
    def __init__(self, config_file="ci_config.json"):
        self.config = self.load_config(config_file)
        self.results = []
        
    def load_config(self, config_file):
        """Load testing configuration"""
        default_config = {
            "environments": {
                "staging": "https://staging.example.com",
                "production": "https://example.com"
            },
            "test_settings": {
                "browser": "chromium",
                "max_pages": 5,
                "timeout": 45,
                "headless": True
            },
            "thresholds": {
                "max_high_priority_issues": 0,
                "max_medium_priority_issues": 3,
                "max_total_issues": 5
            },
            "notifications": {
                "slack_webhook": "",
                "email": ""
            }
        }
        
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults
                    for key, value in default_config.items():
                        if key not in config:
                            config[key] = value
                return config
            else:
                return default_config
        except Exception as e:
            print(f"⚠️ Config loading failed, using defaults: {str(e)}")
            return default_config
    
    async def test_environment(self, env_name, url):
        """Test a specific environment"""
        print(f"🔄 Testing {env_name}: {url}")
        
        # Create tester
        tester = ResponsiveWebsiteTester(
            url,
            f"ci_reports/{env_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            self.config["test_settings"]["browser"]
        )
        
        # Apply settings
        tester.max_pages_to_test = self.config["test_settings"]["max_pages"]
        tester.timeout = self.config["test_settings"]["timeout"] * 1000
        
        try:
            await tester.setup_browser(headless=self.config["test_settings"]["headless"])
            result = await tester.run_test()
            
            # Generate reports
            html_report = tester.generate_html_report(result)
            json_report = tester.generate_json_report(result)
            
            # Categorize issues by severity
            issue_counts = {"high": 0, "medium": 0, "low": 0}
            for issue in result.issues:
                issue_counts[issue.severity] += 1
            
            test_result = {
                "environment": env_name,
                "url": url,
                "timestamp": datetime.now().isoformat(),
                "total_issues": result.total_issues,
                "issue_breakdown": issue_counts,
                "pages_tested": result.pages_tested,
                "sections_tested": result.sections_tested,
                "duration": result.test_duration,
                "html_report": html_report,
                "json_report": json_report,
                "passed": self.evaluate_test_result(issue_counts)
            }
            
            self.results.append(test_result)
            return test_result
            
        except Exception as e:
            print(f"❌ Test failed for {env_name}: {str(e)}")
            test_result = {
                "environment": env_name,
                "url": url,
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "passed": False
            }
            self.results.append(test_result)
            return test_result
            
        finally:
            await tester.cleanup()
    
    def evaluate_test_result(self, issue_counts):
        """Evaluate if test passes CI/CD thresholds"""
        thresholds = self.config["thresholds"]
        
        if issue_counts["high"] > thresholds["max_high_priority_issues"]:
            return False
        
        if issue_counts["medium"] > thresholds["max_medium_priority_issues"]:
            return False
        
        total_issues = sum(issue_counts.values())
        if total_issues > thresholds["max_total_issues"]:
            return False
        
        return True
    
    async def run_full_pipeline(self):
        """Run complete CI/CD testing pipeline"""
        print("🚀 Starting CI/CD Responsive Testing Pipeline")
        print("=" * 60)
        
        start_time = datetime.now()
        
        # Test all environments
        for env_name, url in self.config["environments"].items():
            await self.test_environment(env_name, url)
        
        # Generate pipeline report
        duration = (datetime.now() - start_time).total_seconds()
        self.generate_pipeline_report(duration)
        
        # Check if pipeline passes
        all_passed = all(result.get("passed", False) for result in self.results)
        
        print(f"\n{'✅ PIPELINE PASSED' if all_passed else '❌ PIPELINE FAILED'}")
        
        # Return exit code for CI/CD system
        return 0 if all_passed else 1
    
    def generate_pipeline_report(self, duration):
        """Generate comprehensive pipeline report"""
        print(f"\n📊 CI/CD PIPELINE REPORT")
        print("=" * 60)
        print(f"⏱️ Total Duration: {duration:.1f}s")
        print(f"🌐 Environments Tested: {len(self.config['environments'])}")
        
        total_issues = 0
        passed_envs = 0
        
        for result in self.results:
            env_name = result["environment"]
            if result.get("error"):
                print(f"❌ {env_name}: ERROR - {result['error']}")
            else:
                issues = result["total_issues"]
                total_issues += issues
                status = "✅ PASS" if result["passed"] else "❌ FAIL"
                
                print(f"{status} {env_name}: {issues} issues "
                      f"(H:{result['issue_breakdown']['high']}, "
                      f"M:{result['issue_breakdown']['medium']}, "
                      f"L:{result['issue_breakdown']['low']})")
                
                if result["passed"]:
                    passed_envs += 1
        
        print(f"\n📈 Summary:")
        print(f"   Environments Passed: {passed_envs}/{len(self.results)}")
        print(f"   Total Issues Found: {total_issues}")
        
        # Save detailed report
        report_data = {
            "pipeline_summary": {
                "timestamp": datetime.now().isoformat(),
                "duration": duration,
                "total_environments": len(self.config["environments"]),
                "passed_environments": passed_envs,
                "total_issues": total_issues,
                "overall_status": "PASSED" if passed_envs == len(self.results) else "FAILED"
            },
            "environment_results": self.results,
            "configuration": self.config
        }
        
        report_file = f"ci_reports/pipeline_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs(os.path.dirname(report_file), exist_ok=True)
        
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"📋 Detailed report: {report_file}")


async def main():
    """Run CI/CD integration example"""
    
    # Create example config file
    example_config = {
        "environments": {
            "example": "https://example.com",
            "httpbin": "https://httpbin.org"
        },
        "test_settings": {
            "browser": "chromium",
            "max_pages": 2,
            "timeout": 30,
            "headless": True
        },
        "thresholds": {
            "max_high_priority_issues": 0,
            "max_medium_priority_issues": 2,
            "max_total_issues": 3
        }
    }
    
    config_file = "examples/ci_config_example.json"
    with open(config_file, 'w') as f:
        json.dump(example_config, f, indent=2)
    
    print(f"📝 Created example config: {config_file}")
    
    # Run CI/CD pipeline
    ci_tester = ContinuousResponsiveTesting(config_file)
    exit_code = await ci_tester.run_full_pipeline()
    
    print(f"\n🏁 Pipeline completed with exit code: {exit_code}")
    return exit_code


if __name__ == "__main__":
    # Run the CI/CD example
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
