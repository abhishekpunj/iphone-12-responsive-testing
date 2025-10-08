#!/usr/bin/env python3
"""
🚀 Responsive Website Tester - Complete All-in-One Solution
📱 Tests website responsiveness on iPhone viewport with enhanced screenshots and reporting

Author: AI Assistant
Version: 2.0.0 - Optimized Single File
"""

import asyncio
import os
import sys
import json
import base64
import argparse
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict

# Core dependencies
try:
    from playwright.async_api import async_playwright, Page, Browser, BrowserContext
    from jinja2 import Template
    
    # Optional dependencies for enhanced features
    try:
        from PIL import Image, ImageDraw, ImageFont
        PIL_AVAILABLE = True
    except ImportError:
        PIL_AVAILABLE = False
        print("⚠️  PIL not available - basic screenshots will be used")
    
    try:
        from bs4 import BeautifulSoup
        BS4_AVAILABLE = True
    except ImportError:
        BS4_AVAILABLE = False
        print("⚠️  BeautifulSoup not available - basic parsing will be used")

except ImportError as e:
    print(f"❌ Missing required dependency: {e}")
    print("Please install: pip install playwright jinja2")
    print("For enhanced features: pip install Pillow beautifulsoup4")
    sys.exit(1)


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class ResponsiveIssue:
    """Data class to store information about responsive issues"""
    section: str
    issue_type: str
    description: str
    screenshot_path: str
    page_url: str
    timestamp: str
    severity: str = "medium"  # low, medium, high


@dataclass
class TestResult:
    """Data class to store test results"""
    url: str
    total_issues: int
    issues: List[ResponsiveIssue]
    pages_tested: int
    sections_tested: int
    test_duration: float
    timestamp: str
    full_page_screenshot: str = ""
    browser_type: str = "chromium"


# =============================================================================
# MAIN RESPONSIVE TESTING FRAMEWORK
# =============================================================================

class ResponsiveWebsiteTester:
    """Complete responsive website testing framework"""
    
    # iPhone 12 viewport dimensions
    IPHONE_VIEWPORT = {"width": 390, "height": 844}
    
    # Issue type colors for highlighting
    ISSUE_COLORS = {
        'horizontal_overflow': '#FF4444',        # Red
        'elements_beyond_viewport': '#FF6B35',   # Orange-Red
        'element_overlapping': '#FFA500',        # Orange
        'text_cutoff': '#FFD700',               # Gold
        'page_horizontal_scroll': '#FF1493',     # Deep Pink
        'horizontal_scrollable_elements': '#FF69B4', # Hot Pink
        'overview': '#007bff'                    # Blue
    }
    
    # Severity colors
    SEVERITY_COLORS = {
        'high': '#FF0000',      # Red
        'medium': '#FF8C00',    # Dark Orange  
        'low': '#32CD32'        # Lime Green
    }
    
    def __init__(self, base_url: str, output_dir: str = "test_results", browser_type: str = "chromium"):
        """Initialize the testing framework"""
        self.base_url = base_url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        self.screenshots_dir = self.output_dir / "screenshots"
        self.screenshots_dir.mkdir(exist_ok=True)
        
        self.issues: List[ResponsiveIssue] = []
        self.browser_type = browser_type.lower()  # Support 'chromium' or 'firefox'
        self.tested_pages: List[str] = []
        
        # Browser objects
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
        # Configuration
        self.max_pages_to_test = 10
        self.timeout = 30000  # 30 seconds
        self.headless = True
    
    # =========================================================================
    # BROWSER SETUP AND MANAGEMENT
    # =========================================================================
    
    async def setup_browser(self, headless: bool = True) -> None:
        """Initialize the browser with iPhone viewport"""
        self.headless = headless
        self.playwright = await async_playwright().start()
        
        # Browser-specific launch options
        if self.browser_type == "firefox":
            print(f"🦊 Launching Firefox browser (headless: {headless})")
            self.browser = await self.playwright.firefox.launch(
                headless=headless,
                # Firefox-specific args for better compatibility
                firefox_user_prefs={
                    "dom.webdriver.enabled": False,
                    "useAutomationExtension": False,
                    "dom.webnotifications.enabled": False
                }
            )
        else:  # Default to chromium
            print(f"🌐 Launching Chromium browser (headless: {headless})")
            self.browser = await self.playwright.chromium.launch(
                headless=headless,
                args=['--disable-web-security', '--disable-features=VizDisplayCompositor']
            )
        
        # Create browser context with browser-specific options
        if self.browser_type == "firefox":
            # Firefox doesn't support is_mobile and has_touch options
            self.context = await self.browser.new_context(
                viewport=self.IPHONE_VIEWPORT,
                user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1",
                device_scale_factor=3
            )
        else:
            # Chromium supports full mobile emulation
            self.context = await self.browser.new_context(
                viewport=self.IPHONE_VIEWPORT,
                user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1",
                device_scale_factor=3,
                is_mobile=True,
                has_touch=True
            )
        
        self.page = await self.context.new_page()
        self.page.set_default_timeout(self.timeout)
        self.page.set_default_navigation_timeout(self.timeout)
    
    async def cleanup_browser(self) -> None:
        """Clean up browser resources"""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def load_page(self, url: str) -> bool:
        """Load a page and wait for it to be ready, including loading spinners"""
        try:
            print(f"🔄 Loading page: {url}")
            
            # Navigate to page
            await self.page.goto(url, wait_until="domcontentloaded")
            
            # Wait for network to be mostly idle
            await self.page.wait_for_load_state("networkidle", timeout=self.timeout)
            
            # Wait for loading spinners and loaders to disappear
            print("⏳ Waiting for loading spinners to complete...")
            await self._wait_for_loaders_to_disappear()
            
            # Wait for main content to be visible
            print("👁️ Waiting for main content to be visible...")
            await self._wait_for_content_to_appear()
            
            # Additional buffer time for dynamic content
            await self.page.wait_for_timeout(3000)
            
            print("✅ Page fully loaded and ready for analysis")
            return True
            
        except Exception as e:
            print(f"❌ Error loading page {url}: {str(e)}")
            return False
    
    async def _wait_for_loaders_to_disappear(self) -> None:
        """Wait for common loading spinners and loaders to disappear"""
        try:
            # Common loading spinner selectors
            loader_selectors = [
                '.loader', '.loading', '.spinner', '.preloader',
                '[class*="load"]', '[class*="spin"]', '[id*="load"]',
                '.fa-spinner', '.fa-spin', '.loading-spinner',
                '.overlay', '.loading-overlay', '.page-loader'
            ]
            
            found_loaders = []
            
            # First, check which loaders actually exist
            for selector in loader_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        # Check if loader is currently visible
                        is_visible = await element.is_visible()
                        if is_visible:
                            found_loaders.append(selector)
                            print(f"🔄 Found active loader: {selector}")
                except:
                    continue
            
            # Wait for found loaders to disappear
            if found_loaders:
                print(f"⏳ Waiting for {len(found_loaders)} loader(s) to disappear...")
                for selector in found_loaders:
                    try:
                        # Wait for this specific loader to be hidden
                        await self.page.wait_for_selector(selector, state="hidden", timeout=15000)
                        print(f"✅ Loader disappeared: {selector}")
                    except Exception as e:
                        print(f"⚠️ Timeout waiting for loader {selector}: {str(e)}")
            else:
                print("ℹ️ No active loaders found")
            
            # Also wait for elements with loading/spinning animations to stop
            await self._wait_for_animations_to_stop()
            
        except Exception as e:
            # Don't fail the entire page load if loader detection fails
            print(f"⚠️ Loader detection had issues: {str(e)}")
    
    async def _wait_for_animations_to_stop(self) -> None:
        """Wait for CSS animations and transitions to complete"""
        try:
            # Wait for rotating/spinning elements to stabilize
            await self.page.evaluate("""
                () => {
                    return new Promise((resolve) => {
                        // Wait for CSS animations to complete
                        let animationCount = 0;
                        const elements = document.querySelectorAll('*');
                        
                        elements.forEach(el => {
                            const styles = getComputedStyle(el);
                            if (styles.animationName !== 'none' || styles.transform.includes('rotate')) {
                                animationCount++;
                            }
                        });
                        
                        // If many animations, wait a bit longer
                        const waitTime = animationCount > 5 ? 5000 : 2000;
                        setTimeout(resolve, waitTime);
                    });
                }
            """)
        except:
            # Fallback: just wait 2 seconds
            await self.page.wait_for_timeout(2000)
    
    async def _wait_for_content_to_appear(self) -> None:
        """Wait for main content to be visible on the page"""
        try:
            # Common content selectors - wait for at least one to be visible
            content_selectors = [
                'main', 'article', '.content', '.main-content', 
                '#content', '#main', 'section', '.container',
                'header', 'nav', 'footer', 'h1', 'h2', 'p'
            ]
            
            content_found = False
            
            # Wait for at least some content to be visible
            for selector in content_selectors:
                try:
                    await self.page.wait_for_selector(f"{selector}:visible", timeout=3000)
                    print(f"✅ Content appeared: {selector}")
                    content_found = True
                    break
                except:
                    continue
            
            if not content_found:
                print("⚠️ No standard content selectors found, checking for any visible elements...")
            
            # More flexible content check - wait for any significant content
            try:
                await self.page.wait_for_function("""
                    () => {
                        // Check for substantial text content OR substantial visible elements
                        const textLength = document.body.innerText.length;
                        const visibleElements = document.querySelectorAll('*').length;
                        const images = document.querySelectorAll('img').length;
                        const links = document.querySelectorAll('a').length;
                        
                        // Consider page loaded if any of these conditions are met:
                        return textLength > 50 || visibleElements > 20 || images > 3 || links > 5;
                    }
                """, timeout=15000)
                print("✅ Page content successfully loaded")
                
                # Log what we found for debugging
                content_stats = await self.page.evaluate("""
                    () => {
                        return {
                            textLength: document.body.innerText.length,
                            elements: document.querySelectorAll('*').length,
                            images: document.querySelectorAll('img').length,
                            links: document.querySelectorAll('a').length,
                            buttons: document.querySelectorAll('button, .btn, [role="button"]').length
                        };
                    }
                """)
                print(f"📊 Content stats: {content_stats['textLength']} chars, {content_stats['elements']} elements, {content_stats['images']} images, {content_stats['links']} links, {content_stats['buttons']} buttons")
                
            except Exception as timeout_error:
                print(f"⚠️ Content loading timeout - continuing anyway: {str(timeout_error)}")
            
        except Exception as e:
            print(f"⚠️ Content detection completed with warnings: {str(e)}")
            # Continue anyway - some pages might be very minimal
    
    # =========================================================================
    # ENHANCED SCREENSHOT SYSTEM WITH HIGHLIGHTING
    # =========================================================================
    
    async def capture_screenshot(self, name: str, element=None, issue_type: str = "", 
                                description: str = "", severity: str = "medium") -> str:
        """Capture enhanced screenshot with issue highlighting"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        filepath = self.screenshots_dir / filename
        
        try:
            if element and issue_type and PIL_AVAILABLE:
                # Enhanced screenshot with highlighting
                return await self._capture_enhanced_screenshot(
                    element, filepath, issue_type, description, severity
                )
            elif element:
                # Regular element screenshot with size safety
                return await self._capture_safe_element_screenshot(element, filepath)
            else:
                # Full page screenshot with size safety
                return await self._capture_safe_page_screenshot(filepath)
        except Exception as e:
            print(f"Error capturing screenshot {name}: {str(e)}")
            return ""
    
    async def _capture_enhanced_screenshot(self, element, filepath, issue_type: str, 
                                         description: str, severity: str) -> str:
        """Capture screenshot with highlighting and annotations"""
        try:
            # Capture element screenshot safely
            safe_screenshot = await self._capture_safe_element_screenshot(element, filepath)
            if not safe_screenshot:
                return ""
            
            if not PIL_AVAILABLE:
                return safe_screenshot
            
            # Add highlighting and annotations
            return await self._add_highlighting(safe_screenshot, issue_type, severity)
            
        except Exception as e:
            print(f"Error in enhanced screenshot: {str(e)}")
            # Fallback to basic safe screenshot
            return await self._capture_safe_element_screenshot(element, filepath)
    
    async def _add_highlighting(self, image_path: str, issue_type: str, severity: str) -> str:
        """Add highlighting and annotations to screenshot"""
        try:
            image = Image.open(image_path)
            draw = ImageDraw.Draw(image)
            
            # Get colors
            issue_color = self.ISSUE_COLORS.get(issue_type, '#FF4444')
            severity_color = self.SEVERITY_COLORS.get(severity, '#FF8C00')
            
            # Draw highlight border around entire image
            padding = 5
            draw.rectangle([
                padding, padding, 
                image.width - padding, image.height - padding
            ], outline=issue_color, width=3)
            
            # Add severity indicator corner
            corner_size = 15
            draw.rectangle([0, 0, corner_size, corner_size], fill=severity_color)
            
            # Add issue type label
            try:
                font = ImageFont.load_default()
                label = issue_type.replace('_', ' ').title()
                
                # Background for text
                try:
                    text_bbox = draw.textbbox((0, 0), label, font=font)
                    text_width = text_bbox[2] - text_bbox[0]
                    text_height = text_bbox[3] - text_bbox[1]
                except:
                    text_width, text_height = 100, 15  # Fallback
                
                bg_x = 5
                bg_y = image.height - text_height - 10
                draw.rectangle([
                    bg_x, bg_y, 
                    bg_x + text_width + 10, bg_y + text_height + 5
                ], fill='black', outline=issue_color)
                
                draw.text((bg_x + 5, bg_y + 2), label, fill='white', font=font)
                
            except Exception:
                pass  # Skip text if it fails
            
            # Save highlighted image
            highlighted_path = image_path.replace('.png', '_highlighted.png')
            image.save(highlighted_path)
            
            # Remove original
            if os.path.exists(image_path) and image_path != highlighted_path:
                os.remove(image_path)
            
            return highlighted_path
            
        except Exception as e:
            print(f"Error adding highlighting: {str(e)}")
            return image_path
    
    async def _capture_safe_element_screenshot(self, element, filepath) -> str:
        """Capture element screenshot with size safety checks"""
        try:
            # Check element size first
            bounding_box = await element.bounding_box()
            if not bounding_box:
                print("⚠️ Element has no bounding box, skipping screenshot")
                return ""
            
            # Limit screenshot dimensions to prevent browser errors
            max_width = 16000  # Safe limit well below 32767
            max_height = 16000
            
            if bounding_box["width"] > max_width or bounding_box["height"] > max_height:
                print(f"⚠️ Element too large for screenshot ({bounding_box['width']}x{bounding_box['height']}), using page screenshot instead")
                return await self._capture_safe_page_screenshot(filepath)
            
            # Capture element screenshot
            await element.screenshot(path=str(filepath))
            return str(filepath)
            
        except Exception as e:
            if "Cannot take screenshot larger than" in str(e):
                print(f"⚠️ Screenshot too large, using limited page screenshot: {str(e)}")
                return await self._capture_safe_page_screenshot(filepath)
            else:
                print(f"⚠️ Element screenshot failed: {str(e)}")
                return ""
    
    async def _capture_safe_page_screenshot(self, filepath) -> str:
        """Capture page screenshot with size limits and tiling for very tall pages"""
        try:
            # Try full page screenshot first
            await self.page.screenshot(path=str(filepath), full_page=True)
            return str(filepath)
            
        except Exception as e:
            if "Cannot take screenshot larger than" in str(e):
                print("⚠️ Full page too large, attempting tiled screenshot...")
                return await self._capture_tiled_screenshot(filepath)
            else:
                print(f"⚠️ Page screenshot failed: {str(e)}")
                return await self._capture_fallback_screenshot(filepath)

    async def _capture_tiled_screenshot(self, filepath) -> str:
        """Capture full page using tiled approach for very tall pages"""
        try:
            if not PIL_AVAILABLE:
                print("⚠️ PIL not available for tiled screenshot, using viewport screenshot")
                return await self._capture_fallback_screenshot(filepath)

            # Get page dimensions
            page_info = await self.page.evaluate("""
                () => ({
                    scrollHeight: document.documentElement.scrollHeight,
                    clientHeight: document.documentElement.clientHeight,
                    scrollWidth: document.documentElement.scrollWidth,
                    clientWidth: document.documentElement.clientWidth
                })
            """)
            
            viewport_height = self.IPHONE_VIEWPORT["height"]
            total_height = page_info["scrollHeight"]
            
            print(f"📏 Page dimensions: {page_info['scrollWidth']}x{total_height}px (viewport: {viewport_height}px)")
            
            # If page is reasonable size, try direct capture
            if total_height <= 20000:  # 20k pixels should be manageable
                try:
                    await self.page.screenshot(path=str(filepath), full_page=True)
                    return str(filepath)
                except:
                    pass  # Continue with tiling approach
            
            # Calculate number of tiles needed
            tiles_needed = max(1, int((total_height / viewport_height) + 0.5))
            tile_height = viewport_height
            
            if tiles_needed > 10:  # Limit to reasonable number of tiles
                print(f"⚠️ Page extremely tall ({tiles_needed} tiles needed), using summary screenshot")
                return await self._capture_summary_screenshot(filepath)
            
            print(f"🧩 Creating tiled screenshot with {tiles_needed} tiles...")
            
            # Create tiles
            tiles = []
            for i in range(tiles_needed):
                scroll_position = i * tile_height
                
                # Scroll to position
                await self.page.evaluate(f"window.scrollTo(0, {scroll_position})")
                await self.page.wait_for_timeout(200)  # Let content settle
                
                # Capture tile
                tile_path = str(filepath).replace('.png', f'_tile_{i}.png')
                await self.page.screenshot(path=tile_path, full_page=False)
                tiles.append(tile_path)
                
                print(f"📸 Captured tile {i+1}/{tiles_needed}")
            
            # Stitch tiles together
            final_image = await self._stitch_tiles(tiles, str(filepath))
            
            # Clean up temporary tiles
            for tile_path in tiles:
                try:
                    os.remove(tile_path)
                except:
                    pass
            
            # Reset scroll position
            await self.page.evaluate("window.scrollTo(0, 0)")
            
            return final_image
            
        except Exception as e:
            print(f"⚠️ Tiled screenshot failed: {str(e)}")
            return await self._capture_fallback_screenshot(filepath)

    async def _stitch_tiles(self, tile_paths: list, output_path: str) -> str:
        """Stitch multiple screenshot tiles into a single image"""
        try:
            from PIL import Image
            
            # Load all tiles
            tiles = [Image.open(path) for path in tile_paths]
            
            # Calculate dimensions
            width = tiles[0].width
            total_height = sum(tile.height for tile in tiles)
            
            # Create final image
            final_image = Image.new('RGB', (width, total_height))
            
            # Paste tiles
            y_offset = 0
            for tile in tiles:
                final_image.paste(tile, (0, y_offset))
                y_offset += tile.height
                tile.close()
            
            # Save final image
            final_image.save(output_path)
            final_image.close()
            
            print(f"✅ Stitched {len(tiles)} tiles into full page screenshot ({width}x{total_height}px)")
            return output_path
            
        except Exception as e:
            print(f"⚠️ Tile stitching failed: {str(e)}")
            return await self._capture_fallback_screenshot(output_path)

    async def _capture_summary_screenshot(self, filepath) -> str:
        """Capture a summary screenshot showing top, middle, and bottom of page"""
        try:
            if not PIL_AVAILABLE:
                return await self._capture_fallback_screenshot(filepath)

            from PIL import Image
            
            # Get page height
            total_height = await self.page.evaluate("document.documentElement.scrollHeight")
            viewport_height = self.IPHONE_VIEWPORT["height"]
            
            # Capture top, middle, and bottom sections
            sections = [
                ("top", 0),
                ("middle", total_height // 2 - viewport_height // 2),
                ("bottom", max(0, total_height - viewport_height))
            ]
            
            section_images = []
            
            for section_name, scroll_pos in sections:
                await self.page.evaluate(f"window.scrollTo(0, {scroll_pos})")
                await self.page.wait_for_timeout(300)
                
                section_path = str(filepath).replace('.png', f'_{section_name}.png')
                await self.page.screenshot(path=section_path, full_page=False)
                section_images.append(section_path)
                
                print(f"📸 Captured {section_name} section")
            
            # Combine sections vertically
            images = [Image.open(path) for path in section_images]
            
            width = images[0].width
            combined_height = sum(img.height for img in images) + 40  # Add spacing
            
            final_image = Image.new('RGB', (width, combined_height), color='white')
            
            # Paste sections with spacing
            y_offset = 0
            for i, img in enumerate(images):
                final_image.paste(img, (0, y_offset))
                y_offset += img.height + 20  # 20px spacing
                img.close()
            
            # Save final image
            final_image.save(filepath)
            final_image.close()
            
            # Clean up temp files
            for path in section_images:
                try:
                    os.remove(path)
                except:
                    pass
            
            # Reset scroll
            await self.page.evaluate("window.scrollTo(0, 0)")
            
            print(f"✅ Created summary screenshot showing key page sections")
            return str(filepath)
            
        except Exception as e:
            print(f"⚠️ Summary screenshot failed: {str(e)}")
            return await self._capture_fallback_screenshot(filepath)

    async def _capture_fallback_screenshot(self, filepath) -> str:
        """Fallback to simple viewport screenshot"""
        try:
            await self.page.screenshot(path=str(filepath), full_page=False)
            print("📸 Using viewport screenshot as fallback")
            return str(filepath)
        except Exception as e:
            print(f"⚠️ Even viewport screenshot failed: {str(e)}")
            return ""
    
    # =========================================================================
    # PAGE SECTION DETECTION
    # =========================================================================
    
    async def identify_page_sections(self) -> Dict[str, Any]:
        """Identify main sections of the page with enhanced detection for modern websites"""
        sections = {}
        
        # Enhanced selectors including more modern patterns
        section_selectors = {
            "header": [
                "header", "[role='banner']", ".header", "#header", 
                ".top-bar", ".site-header", ".main-header", ".page-header",
                "nav:first-of-type", ".navbar", "[class*='header']", "[id*='header']"
            ],
            "navigation": [
                "nav", "[role='navigation']", ".nav", ".menu", ".navigation", 
                "#nav", "#menu", ".main-nav", ".primary-nav", ".navbar-nav",
                "[class*='nav']", "[class*='menu']", ".menubar", ".topnav"
            ],
            "main_content": [
                "main", "[role='main']", ".main", ".content", "#main", "#content", 
                "article", ".container", ".main-content", ".page-content",
                ".site-content", "[class*='content']", ".wrapper", "#wrapper",
                "section", "div[class*='main']", ".primary"
            ],
            "sidebar": [
                "aside", "[role='complementary']", ".sidebar", ".aside", 
                "#sidebar", ".secondary", "[class*='sidebar']", ".widget-area"
            ],
            "footer": [
                "footer", "[role='contentinfo']", ".footer", "#footer",
                ".site-footer", ".page-footer", "[class*='footer']", "[id*='footer']"
            ]
        }
        
        print("🔍 Scanning for page sections...")
        
        for section_name, selectors in section_selectors.items():
            found_elements = []
            
            for selector in selectors:
                try:
                    elements = await self.page.query_selector_all(selector)
                    for element in elements:
                        # Check if element is visible and has meaningful size
                        is_visible = await element.is_visible()
                        bounding_box = await element.bounding_box()
                        
                        if (is_visible and bounding_box and 
                            bounding_box["width"] > 10 and bounding_box["height"] > 10):
                            
                            # Get some element info for debugging
                            element_info = await element.evaluate("""
                                (el) => ({
                                    tagName: el.tagName,
                                    className: el.className,
                                    id: el.id,
                                    textLength: el.innerText.length
                                })
                            """)
                            
                            found_elements.append({
                                "selector": selector,
                                "element": element,
                                "bounding_box": bounding_box,
                                "info": element_info
                            })
                            
                except Exception as e:
                    continue
            
            # Select the best element for this section (largest or most content)
            if found_elements:
                best_element = max(found_elements, 
                    key=lambda x: x["bounding_box"]["width"] * x["bounding_box"]["height"])
                
                sections[section_name] = {
                    "selector": best_element["selector"],
                    "element": best_element["element"],
                    "bounding_box": best_element["bounding_box"]
                }
                
                print(f"✅ Found {section_name}: {best_element['selector']} ({best_element['info']['tagName']}, {best_element['info']['textLength']} chars)")
        
        # If we found very few sections, do a more aggressive scan
        if len(sections) < 2:
            print("⚠️ Few sections found, doing aggressive scan...")
            await self._aggressive_section_scan(sections)
        
        print(f"📊 Total sections identified: {len(sections)}")
        return sections
    
    async def _aggressive_section_scan(self, sections: Dict[str, Any]) -> None:
        """More aggressive section detection for content-heavy sites"""
        try:
            # Look for any large, visible containers
            potential_sections = await self.page.evaluate("""
                () => {
                    const elements = Array.from(document.querySelectorAll('div, section, article, main, header, nav, footer, aside'));
                    return elements.map(el => {
                        const rect = el.getBoundingClientRect();
                        const style = getComputedStyle(el);
                        return {
                            selector: el.tagName + (el.id ? '#' + el.id : '') + (el.className ? '.' + el.className.split(' ')[0] : ''),
                            width: rect.width,
                            height: rect.height,
                            visible: style.display !== 'none' && style.visibility !== 'hidden',
                            textLength: el.innerText.length,
                            childCount: el.children.length
                        };
                    }).filter(item => 
                        item.visible && 
                        item.width > 100 && 
                        item.height > 50 && 
                        (item.textLength > 20 || item.childCount > 2)
                    ).slice(0, 10); // Top 10 candidates
                }
            """)
            
            print(f"🔍 Found {len(potential_sections)} potential content areas")
            
            # Add some of these as generic sections for testing
            for i, section_info in enumerate(potential_sections[:5]):  # Test top 5
                section_name = f"content_area_{i+1}"
                try:
                    # Find the actual element
                    element = await self.page.query_selector(section_info['selector'])
                    if element:
                        bounding_box = await element.bounding_box()
                        if bounding_box:
                            sections[section_name] = {
                                "selector": section_info['selector'],
                                "element": element,
                                "bounding_box": bounding_box
                            }
                            print(f"➕ Added {section_name}: {section_info['selector'][:50]}...")
                except:
                    continue
                    
        except Exception as e:
            print(f"⚠️ Aggressive scan failed: {str(e)}")
    
    # =========================================================================
    # RESPONSIVE ISSUE DETECTION
    # =========================================================================
    
    async def check_horizontal_overflow(self, section_name: str, element) -> List[ResponsiveIssue]:
        """Check for horizontal overflow issues"""
        issues = []
        
        try:
            scroll_width = await element.evaluate("el => el.scrollWidth")
            client_width = await element.evaluate("el => el.clientWidth")
            
            if scroll_width > client_width:
                has_horizontal_scrollbar = await element.evaluate("""
                    el => el.scrollWidth > el.clientWidth && 
                          getComputedStyle(el).overflowX !== 'hidden'
                """)
                
                severity = "high" if has_horizontal_scrollbar else "medium"
                description = f"Section has horizontal overflow. Content width ({scroll_width}px) exceeds container ({client_width}px)"
                
                if has_horizontal_scrollbar:
                    description += " - Horizontal scrollbar is visible on mobile!"
                else:
                    description += " - Content may be clipped or hidden."
                
                screenshot_path = await self.capture_screenshot(
                    f"{section_name}_horizontal_overflow",
                    element,
                    issue_type="horizontal_overflow",
                    description=description,
                    severity=severity
                )
                
                issue = ResponsiveIssue(
                    section=section_name,
                    issue_type="horizontal_overflow",
                    description=description,
                    screenshot_path=screenshot_path,
                    page_url=self.page.url,
                    timestamp=datetime.now().isoformat(),
                    severity=severity
                )
                issues.append(issue)
                
        except Exception as e:
            print(f"Error checking overflow for {section_name}: {str(e)}")
        
        return issues
    
    async def check_element_overlapping(self, section_name: str, element) -> List[ResponsiveIssue]:
        """Check for overlapping elements"""
        issues = []
        
        try:
            child_elements = await element.query_selector_all("*")
            element_boxes = []
            
            # Get bounding boxes for children
            for child in child_elements[:20]:  # Limit for performance
                try:
                    box = await child.bounding_box()
                    if box and box["width"] > 10 and box["height"] > 10:
                        element_boxes.append((child, box))
                except:
                    continue
            
            # Check for overlapping
            overlapping_pairs = []
            for i, (elem1, box1) in enumerate(element_boxes):
                for j, (elem2, box2) in enumerate(element_boxes[i+1:], i+1):
                    if self._boxes_overlap(box1, box2):
                        overlapping_pairs.append((i, j))
            
            if overlapping_pairs:
                description = f"Found {len(overlapping_pairs)} pairs of overlapping elements in section"
                
                screenshot_path = await self.capture_screenshot(
                    f"{section_name}_overlapping",
                    element,
                    issue_type="element_overlapping",
                    description=description,
                    severity="medium"
                )
                
                issue = ResponsiveIssue(
                    section=section_name,
                    issue_type="element_overlapping",
                    description=description,
                    screenshot_path=screenshot_path,
                    page_url=self.page.url,
                    timestamp=datetime.now().isoformat(),
                    severity="medium"
                )
                issues.append(issue)
                
        except Exception as e:
            print(f"Error checking overlapping elements for {section_name}: {str(e)}")
        
        return issues
    
    def _boxes_overlap(self, box1: Dict, box2: Dict) -> bool:
        """Check if two bounding boxes overlap"""
        return not (
            box1["x"] + box1["width"] <= box2["x"] or
            box2["x"] + box2["width"] <= box1["x"] or
            box1["y"] + box1["height"] <= box2["y"] or
            box2["y"] + box2["height"] <= box1["y"]
        )
    
    async def check_text_cutoff(self, section_name: str, element) -> List[ResponsiveIssue]:
        """Check for text cutoff issues"""
        issues = []
        
        try:
            text_elements = await element.query_selector_all("p, h1, h2, h3, h4, h5, h6, span, div")
            cutoff_elements = []
            
            for text_elem in text_elements[:15]:  # Limit for performance
                try:
                    scroll_height = await text_elem.evaluate("el => el.scrollHeight")
                    client_height = await text_elem.evaluate("el => el.clientHeight")
                    text_content = await text_elem.text_content()
                    
                    if text_content and text_content.strip() and scroll_height > client_height + 5:
                        cutoff_elements.append(text_elem)
                except:
                    continue
            
            if cutoff_elements:
                description = f"Found {len(cutoff_elements)} text elements that appear to be cut off"
                
                screenshot_path = await self.capture_screenshot(
                    f"{section_name}_text_cutoff",
                    element,
                    issue_type="text_cutoff",
                    description=description,
                    severity="medium"
                )
                
                issue = ResponsiveIssue(
                    section=section_name,
                    issue_type="text_cutoff",
                    description=description,
                    screenshot_path=screenshot_path,
                    page_url=self.page.url,
                    timestamp=datetime.now().isoformat(),
                    severity="medium"
                )
                issues.append(issue)
                
        except Exception as e:
            print(f"Error checking text cutoff for {section_name}: {str(e)}")
        
        return issues
    
    async def test_section_responsiveness(self, section_name: str, section_info: Dict) -> List[ResponsiveIssue]:
        """Test a section for responsive issues"""
        print(f"Testing {section_name} section...")
        
        element = section_info["element"]
        issues = []
        
        # Run all responsive checks
        overflow_issues = await self.check_horizontal_overflow(section_name, element)
        overlapping_issues = await self.check_element_overlapping(section_name, element)
        cutoff_issues = await self.check_text_cutoff(section_name, element)
        
        issues.extend(overflow_issues)
        issues.extend(overlapping_issues)
        issues.extend(cutoff_issues)
        
        return issues
    
    # =========================================================================
    # MENU NAVIGATION TESTING
    # =========================================================================
    
    async def find_menu_items(self, navigation_section: Dict = None) -> List[Dict[str, Any]]:
        """Find all clickable menu items"""
        menu_items = []
        
        try:
            if navigation_section:
                nav_element = navigation_section["element"]
                links = await nav_element.query_selector_all("a[href]")
            else:
                links = await self.page.query_selector_all("nav a[href], .menu a[href], .navigation a[href]")
            
            for link in links:
                try:
                    href = await link.get_attribute("href")
                    text = await link.text_content()
                    
                    if href and text and text.strip():
                        # Skip external links and anchors
                        if href.startswith(('http://', 'https://')) and not href.startswith(self.base_url):
                            continue
                        if href.startswith(('#', 'mailto:', 'tel:')):
                            continue
                        
                        menu_items.append({
                            "element": link,
                            "href": href,
                            "text": text.strip(),
                            "full_url": self._resolve_url(href)
                        })
                except Exception:
                    continue
        except Exception as e:
            print(f"Error finding menu items: {str(e)}")
        
        return menu_items
    
    def _resolve_url(self, href: str) -> str:
        """Resolve relative URLs to absolute URLs"""
        if href.startswith(('http://', 'https://')):
            return href
        elif href.startswith('/'):
            return f"{self.base_url.rstrip('/')}{href}"
        else:
            return f"{self.base_url.rstrip('/')}/{href}"
    
    async def test_menu_navigation(self, sections: Dict[str, Any]) -> List[ResponsiveIssue]:
        """Test menu navigation and linked pages"""
        print("Testing menu navigation...")
        
        issues = []
        navigation_section = sections.get("navigation")
        menu_items = await self.find_menu_items(navigation_section)
        
        if not menu_items:
            print("No menu items found for testing")
            return issues
        
        print(f"Found {len(menu_items)} menu items to test")
        items_to_test = menu_items[:self.max_pages_to_test]
        
        for item in items_to_test:
            try:
                url = item["full_url"]
                
                if url in self.tested_pages:
                    continue
                
                print(f"Testing menu item: {item['text']} -> {url}")
                
                if await self.load_page(url):
                    self.tested_pages.append(url)
                    page_sections = await self.identify_page_sections()
                    
                    for section_name, section_info in page_sections.items():
                        section_issues = await self.test_section_responsiveness(section_name, section_info)
                        issues.extend(section_issues)
                
                await self.page.wait_for_timeout(1000)  # Small delay
                
            except Exception as e:
                print(f"Error testing menu item {item.get('text', 'Unknown')}: {str(e)}")
                continue
        
        return issues
    
    # =========================================================================
    # MAIN TEST EXECUTION
    # =========================================================================
    
    async def run_test(self) -> TestResult:
        """Run the complete responsive test suite"""
        start_time = datetime.now()
        print(f"Starting responsive test for: {self.base_url}")
        
        try:
            # Setup browser if not already done
            if not self.page:
                await self.setup_browser(self.headless)
            
            # Load main page
            if not await self.load_page(self.base_url):
                raise Exception(f"Failed to load base URL: {self.base_url}")
            
            self.tested_pages.append(self.base_url)
            
            # Identify page sections
            sections = await self.identify_page_sections()
            print(f"Identified {len(sections)} page sections: {list(sections.keys())}")
            
            # Test each section for responsive issues
            for section_name, section_info in sections.items():
                section_issues = await self.test_section_responsiveness(section_name, section_info)
                self.issues.extend(section_issues)
            
            # Test menu navigation
            menu_issues = await self.test_menu_navigation(sections)
            self.issues.extend(menu_issues)
            
            # Capture full page overview screenshot
            print("📸 Capturing full page overview...")
            full_page_screenshot = await self.capture_screenshot(
                "full_page_overview", 
                None,
                issue_type="overview",
                description="Complete page overview",
                severity="low"
            )
            
            # Calculate test duration
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Create test result
            result = TestResult(
                url=self.base_url,
                total_issues=len(self.issues),
                issues=self.issues,
                pages_tested=len(self.tested_pages),
                sections_tested=len(sections),
                test_duration=duration,
                timestamp=start_time.isoformat(),
                full_page_screenshot=full_page_screenshot,
                browser_type=self.browser_type
            )
            
            print(f"Test completed! Found {len(self.issues)} issues across {len(self.tested_pages)} pages")
            return result
            
        finally:
            # Don't cleanup here - let the caller decide
            pass
    
    # =========================================================================
    # REPORT GENERATION
    # =========================================================================
    
    def _encode_image_to_base64(self, image_path: str) -> str:
        """Encode image to base64 for embedding in HTML"""
        try:
            with open(image_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode()
                return f"data:image/png;base64,{encoded_string}"
        except Exception as e:
            print(f"Error encoding image {image_path}: {str(e)}")
            return ""
    
    def _get_severity_color(self, severity: str) -> str:
        """Get color for severity level"""
        colors = {
            "low": "#28a745",
            "medium": "#ffc107",
            "high": "#dc3545"
        }
        return colors.get(severity.lower(), "#6c757d")
    
    def _get_severity_icon(self, severity: str) -> str:
        """Get icon for severity level"""
        icons = {
            "low": "ℹ️",
            "medium": "⚠️",
            "high": "🚨"
        }
        return icons.get(severity.lower(), "❓")
    
    def generate_html_report(self, test_result: TestResult) -> str:
        """Generate comprehensive HTML report"""
        
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>📱 Responsive Test Report - {{ test_result.url }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f8f9fa;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            border-bottom: 3px solid #007bff;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .header h1 {
            color: #007bff;
            margin: 0;
            font-size: 2.5em;
        }
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        .summary-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #007bff;
        }
        .summary-card h3 {
            margin: 0 0 10px 0;
            color: #007bff;
            font-size: 2em;
        }
        .issue {
            background: white;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            margin-bottom: 30px;
            overflow: hidden;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        .issue-header {
            padding: 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #dee2e6;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .issue-title {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .severity-badge {
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
            color: white;
        }
        .issue-content {
            padding: 20px;
        }
        .issue-meta {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
            font-size: 0.9em;
            color: #666;
        }
        .issue-meta div {
            background: #f8f9fa;
            padding: 10px;
            border-radius: 4px;
        }
        .screenshot {
            text-align: center;
            margin-top: 20px;
        }
        .screenshot img {
            max-width: 100%;
            height: auto;
            border: 1px solid #dee2e6;
            border-radius: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .no-issues {
            text-align: center;
            padding: 60px 20px;
            color: #28a745;
            font-size: 1.2em;
        }
        .no-issues .icon {
            font-size: 4em;
            margin-bottom: 20px;
        }
        .overview-section {
            margin-top: 50px;
            border-top: 2px solid #007bff;
            padding-top: 30px;
        }
        .overview-image {
            text-align: center;
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
        }
        .overview-image img {
            max-width: 100%;
            height: auto;
            border: 1px solid #dee2e6;
            border-radius: 4px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        @media (max-width: 768px) {
            body { padding: 10px; }
            .container { padding: 20px; }
            .summary { grid-template-columns: 1fr; }
            .issue-meta { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📱 Responsive Test Report</h1>
            <div style="color: #666; font-size: 1.2em; margin-top: 10px;">iPhone Viewport Testing Results</div>
        </div>
        
        <div class="summary">
            <div class="summary-card">
                <h3>{{ test_result.total_issues }}</h3>
                <p>Issues Found</p>
            </div>
            <div class="summary-card">
                <h3>{{ test_result.pages_tested }}</h3>
                <p>Pages Tested</p>
            </div>
            <div class="summary-card">
                <h3>{{ test_result.sections_tested }}</h3>
                <p>Sections Analyzed</p>
            </div>
            <div class="summary-card">
                <h3>{{ "%.1f"|format(test_result.test_duration) }}s</h3>
                <p>Test Duration</p>
            </div>
        </div>
        
        <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 30px;">
            <h3>🔗 Test Information</h3>
            <div class="issue-meta">
                <div><strong>Website URL:</strong> <a href="{{ test_result.url }}" target="_blank">{{ test_result.url }}</a></div>
                <div><strong>Test Date:</strong> {{ test_result.timestamp[:19].replace('T', ' ') }}</div>
                <div><strong>Viewport:</strong> iPhone 12 (390x844px)</div>
                <div><strong>User Agent:</strong> Mobile Safari iOS 15</div>
            </div>
        </div>
        
        {% if test_result.issues %}
        <div>
            <h2>🐛 Issues Found ({{ test_result.total_issues }})</h2>
            {% for issue in test_result.issues %}
            <div class="issue">
                <div class="issue-header">
                    <div class="issue-title">
                        <span>{{ get_severity_icon(issue.severity) }}</span>
                        <h3>{{ issue.section.title() }} - {{ issue.issue_type.replace('_', ' ').title() }}</h3>
                    </div>
                    <span class="severity-badge" style="background-color: {{ get_severity_color(issue.severity) }}">
                        {{ issue.severity.upper() }}
                    </span>
                </div>
                <div class="issue-content">
                    <div class="issue-meta">
                        <div><strong>Section:</strong> {{ issue.section }}</div>
                        <div><strong>Issue Type:</strong> {{ issue.issue_type.replace('_', ' ').title() }}</div>
                        <div><strong>Page URL:</strong> <a href="{{ issue.page_url }}" target="_blank">{{ issue.page_url }}</a></div>
                        <div><strong>Detected At:</strong> {{ issue.timestamp[:19].replace('T', ' ') }}</div>
                    </div>
                    <p><strong>Description:</strong> {{ issue.description }}</p>
                    {% if issue.screenshot_path and get_image_base64(issue.screenshot_path) %}
                    <div class="screenshot">
                        <h4>📸 Issue Screenshot</h4>
                        <div style="border: 2px solid #007bff; border-radius: 8px; padding: 10px; background: #f8f9fa;">
                            <img src="{{ get_image_base64(issue.screenshot_path) }}" alt="Highlighted {{ issue.section }} issue">
                            <p style="margin-top: 10px; font-size: 0.9em; color: #666;">
                                <strong>🎯 Focused view:</strong> Highlighted problem area with annotations
                            </p>
                        </div>
                    </div>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>
        {% else %}
        <div class="no-issues">
            <div class="icon">✅</div>
            <h2>No Responsive Issues Found!</h2>
            <p>The website appears to be well-optimized for iPhone viewport.</p>
        </div>
        {% endif %}
        
        {% if test_result.full_page_screenshot and get_image_base64(test_result.full_page_screenshot) %}
        <div class="overview-section">
            <h2>📸 Complete Website Screenshot</h2>
            <div style="background: #e3f2fd; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
                <p style="margin: 0; color: #1565c0; font-weight: 500;">
                    📱 <strong>Full Mobile View:</strong> This screenshot shows the complete website as it appears on an iPhone 12 viewport.
                    {% if test_result.full_page_screenshot.endswith('_highlighted.png') %}
                    The image uses advanced tiling technology to capture extremely tall pages that exceed browser limitations.
                    {% else %}
                    The image captures the entire scrollable content in mobile format.
                    {% endif %}
                </p>
            </div>
            <div class="overview-image">
                <img src="{{ get_image_base64(test_result.full_page_screenshot) }}" 
                     alt="Complete mobile view of {{ test_result.url }}"
                     style="width: 100%; max-width: 390px; height: auto; margin: 0 auto; display: block;">
                <div style="margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 8px; font-size: 0.9em; color: #666;">
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px;">
                        <div><strong>📐 Viewport:</strong> iPhone 12 (390×844px)</div>
                        <div><strong>🌐 Browser:</strong> {{ test_result.browser_type|default('Firefox')|title }}</div>
                        <div><strong>📱 User Agent:</strong> Mobile Safari iOS 15</div>
                        <div><strong>🕐 Captured:</strong> {{ test_result.timestamp[:19].replace('T', ' ') }}</div>
                    </div>
                    <div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid #dee2e6;">
                        <strong>ℹ️ Note:</strong> This screenshot represents the exact mobile experience your users will see. 
                        All responsive issues detected above are marked within their respective page sections.
                    </div>
                </div>
            </div>
        </div>
        {% endif %}
        
        <div style="margin-top: 50px; text-align: center; color: #666; font-size: 0.9em; border-top: 1px solid #dee2e6; padding-top: 20px;">
            <p>Report generated by Responsive Website Tester on {{ datetime.now().strftime('%Y-%m-%d %H:%M:%S') }}</p>
        </div>
    </div>
</body>
</html>
        """
        
        template = Template(html_template)
        html_content = template.render(
            test_result=test_result,
            get_severity_color=self._get_severity_color,
            get_severity_icon=self._get_severity_icon,
            get_image_base64=self._encode_image_to_base64,
            datetime=datetime
        )
        
        # Save report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"responsive_test_report_{timestamp}.html"
        report_path = self.output_dir / report_filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"HTML report generated: {report_path}")
        return str(report_path)


# =============================================================================
# INTERACTIVE INTERFACES
# =============================================================================

def print_banner():
    """Print application banner"""
    banner = """
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║           📱 Responsive Website Tester v2.0 📱                   ║
║                                                                  ║
║     Complete all-in-one solution for mobile testing!            ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def get_url_from_user() -> str:
    """Get URL from user with validation"""
    while True:
        print("=" * 50)
        url = input("🌐 Enter website URL: ").strip()
        
        if not url:
            print("❌ Please enter a URL!")
            continue
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            print(f"✅ Testing: {url}")
        
        # Basic validation
        if '.' in url and len(url) > 8:
            return url
        else:
            print("❌ Please enter a valid URL")


def get_test_preferences() -> Dict[str, Any]:
    """Get user testing preferences"""
    print("\n🔧 Testing Configuration:")
    
    # Test thoroughness
    print("\n📊 How thorough should the test be?")
    print("   1. Quick (2 pages, 20s timeout)")
    print("   2. Standard (5 pages, 30s timeout) - Recommended")
    print("   3. Comprehensive (10 pages, 45s timeout)")
    
    while True:
        choice = input("Choose option (1-3) [2]: ").strip() or "2"
        if choice in ['1', '2', '3']:
            break
        print("❌ Please enter 1, 2, or 3")
    
    settings = {
        '1': {'max_pages': 2, 'timeout': 20, 'name': 'Quick'},
        '2': {'max_pages': 5, 'timeout': 30, 'name': 'Standard'},
        '3': {'max_pages': 10, 'timeout': 45, 'name': 'Comprehensive'}
    }
    
    selected = settings[choice]
    
    # Browser visibility
    print(f"\n🖥️ Show browser window during testing?")
    print("   y - Yes (you can watch the testing)")
    print("   n - No (faster, headless mode)")
    
    while True:
        show_browser = input("Show browser? (y/n) [n]: ").strip().lower() or "n"
        if show_browser in ['y', 'n', 'yes', 'no']:
            break
        print("❌ Please enter y or n")
    
    headless = show_browser.startswith('n')
    
    # Browser selection
    print(f"\n🌐 Which browser should we use?")
    print("   1. Chromium (default, fastest)")
    print("   2. Firefox (better compatibility with some sites)")
    
    while True:
        browser_choice = input("Choose browser (1-2) [1]: ").strip() or "1"
        if browser_choice in ['1', '2']:
            break
        print("❌ Please enter 1 or 2")
    
    browser_type = 'chromium' if browser_choice == '1' else 'firefox'
    
    return {
        'max_pages': selected['max_pages'],
        'timeout': selected['timeout'],
        'test_type': selected['name'],
        'headless': headless,
        'browser': browser_type
    }


async def run_interactive_test() -> None:
    """Run interactive testing session"""
    print_banner()
    
    while True:
        try:
            # Get URL and preferences
            url = get_url_from_user()
            settings = get_test_preferences()
            
            print(f"\n🚀 STARTING RESPONSIVE TEST")
            print("=" * 50)
            print(f"🌐 Website: {url}")
            print(f"📱 Viewport: iPhone 12 (390x844px)")
            print(f"📊 Test Type: {settings['test_type']}")
            print(f"📄 Max Pages: {settings['max_pages']}")
            print(f"⏱️ Timeout: {settings['timeout']} seconds")
            print(f"🖥️ Browser Mode: {'Visible' if not settings['headless'] else 'Headless'}")
            print(f"🌐 Browser: {settings['browser'].title()}")
            print("=" * 50)
            
            input("\n📱 Press Enter to start testing...")
            
            # Create output directory
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            domain = url.replace('https://', '').replace('http://', '').replace('/', '_').split('?')[0]
            output_dir = f"interactive_tests/{domain}_{timestamp}"
            
            # Initialize tester
            tester = ResponsiveWebsiteTester(url, output_dir, settings['browser'])
            tester.max_pages_to_test = settings['max_pages']
            tester.timeout = settings['timeout'] * 1000
            
            try:
                # Setup browser
                await tester.setup_browser(settings['headless'])
                
                # Run test
                print("🔄 Running comprehensive responsive test...")
                result = await tester.run_test()
                
                # Generate report
                print("📄 Generating HTML report...")
                html_report = tester.generate_html_report(result)
                
                # Show results
                print("\n" + "=" * 50)
                print("📊 TEST RESULTS")
                print("=" * 50)
                
                if result.total_issues == 0:
                    print("🎉 PERFECT! No mobile issues found!")
                    print("✅ Your website works great on mobile devices!")
                else:
                    print(f"⚠️  Found {result.total_issues} responsiveness issues:")
                    
                    high_issues = len([i for i in result.issues if i.severity == 'high'])
                    medium_issues = len([i for i in result.issues if i.severity == 'medium'])
                    low_issues = len([i for i in result.issues if i.severity == 'low'])
                    
                    if high_issues > 0:
                        print(f"   🚨 {high_issues} high priority (fix immediately)")
                    if medium_issues > 0:
                        print(f"   ⚠️  {medium_issues} medium priority (should fix)")
                    if low_issues > 0:
                        print(f"   ℹ️  {low_issues} low priority (nice to fix)")
                    
                    # Show most common issues
                    issue_types = {}
                    for issue in result.issues:
                        issue_type = issue.issue_type.replace('_', ' ').title()
                        issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
                    
                    print(f"\n🔍 Most common issues:")
                    for issue_type, count in sorted(issue_types.items(), key=lambda x: x[1], reverse=True)[:3]:
                        print(f"   • {issue_type}: {count} instances")
                
                print(f"\n📄 Report: {html_report}")
                print(f"📁 Files: {os.path.abspath(output_dir)}/")
                
                # Open report
                choice = input(f"\n📱 Open HTML report in browser? (y/n) [y]: ").strip().lower() or "y"
                if choice.startswith('y'):
                    try:
                        webbrowser.open(f"file://{os.path.abspath(html_report)}")
                        print("🚀 Report opened in browser!")
                    except:
                        print("❌ Could not open browser automatically")
                
            finally:
                await tester.cleanup_browser()
            
            # Ask to continue
            print("\n" + "=" * 50)
            if not input("🔄 Test another website? (y/n) [n]: ").strip().lower().startswith('y'):
                break
                
        except KeyboardInterrupt:
            print("\n\n⚠️ Testing interrupted by user.")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            if not input("🔄 Try again? (y/n) [n]: ").strip().lower().startswith('y'):
                break
    
    print("\n👋 Thank you for using Responsive Website Tester!")
    print("🌟 Better mobile websites = happier users! ✨")


async def run_quick_test(url: str) -> None:
    """Run a quick test with minimal configuration"""
    print(f"\n🔍 Testing: {url}")
    print("📱 iPhone viewport • ⏱️ ~30 seconds • 📄 HTML report")
    print("\n⏳ Testing in progress...")
    
    # Create tester
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    domain = url.replace('https://', '').replace('http://', '').replace('/', '_').split('?')[0]
    output_dir = f"quick_tests/{domain}_{timestamp}"
    
    tester = ResponsiveWebsiteTester(url, output_dir, "chromium")  # Quick test uses chromium for speed
    tester.max_pages_to_test = 3
    tester.timeout = 30000
    
    try:
        await tester.setup_browser(headless=True)
        result = await tester.run_test()
        html_report = tester.generate_html_report(result)
        
        # Show results
        print(f"\n✅ Test Complete!")
        
        if result.total_issues == 0:
            print("🎉 PERFECT! No mobile issues found!")
        else:
            high = len([i for i in result.issues if i.severity == 'high'])
            med = len([i for i in result.issues if i.severity == 'medium'])
            
            print(f"⚠️  Found {result.total_issues} issues:")
            if high > 0: 
                print(f"   🚨 {high} high priority")
            if med > 0: 
                print(f"   ⚠️  {med} medium priority")
        
        print(f"\n📄 Report: {html_report}")
        
        # Auto-open report
        choice = input("\n📱 Open report? (Enter = Yes): ").strip()
        if choice == "" or choice.lower().startswith('y'):
            try:
                webbrowser.open(f"file://{os.path.abspath(html_report)}")
                print("🚀 Report opened!")
            except:
                print("❌ Could not open browser")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
    finally:
        await tester.cleanup_browser()


# =============================================================================
# COMMAND LINE INTERFACE
# =============================================================================

def setup_argument_parser():
    """Setup command line argument parser"""
    parser = argparse.ArgumentParser(
        description="🚀 Responsive Website Tester - Test websites on iPhone viewport",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python responsive_website_tester.py https://example.com
  python responsive_website_tester.py --interactive
  python responsive_website_tester.py --quick
  python responsive_website_tester.py https://example.com --max-pages 5 --timeout 60
        """
    )
    
    # URL (optional for interactive modes)
    parser.add_argument(
        'url',
        nargs='?',
        help='Website URL to test (e.g., https://example.com)'
    )
    
    # Mode selection
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Run in interactive mode with full configuration options'
    )
    
    parser.add_argument(
        '--quick', '-q',
        action='store_true',
        help='Run in quick mode (just enter URL and test)'
    )
    
    # Test configuration
    parser.add_argument(
        '--output-dir', '-o',
        default='test_results',
        help='Directory to save test results (default: test_results)'
    )
    
    parser.add_argument(
        '--max-pages', '-m',
        type=int,
        default=5,
        help='Maximum pages to test from menu navigation (default: 5)'
    )
    
    parser.add_argument(
        '--timeout', '-t',
        type=int,
        default=30,
        help='Page load timeout in seconds (default: 30)'
    )
    
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Run browser in headless mode (no visible window)'
    )
    
    parser.add_argument(
        '--browser', '-b',
        choices=['chromium', 'firefox'],
        default='chromium',
        help='Browser to use for testing (default: chromium). Firefox may have better compatibility with some sites.'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='Responsive Website Tester v2.0.0'
    )
    
    return parser


def validate_url(url: str) -> str:
    """Validate and normalize URL"""
    if not url:
        raise ValueError("URL cannot be empty")
    
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    import re
    url_pattern = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    if not url_pattern.match(url):
        raise ValueError(f"Invalid URL format: {url}")
    
    return url


async def run_cli_test(args) -> bool:
    """Run CLI test with arguments"""
    try:
        url = validate_url(args.url)
        
        print_banner()
        print(f"🌐 Testing: {url}")
        print(f"📱 Viewport: iPhone 12 (390x844px)")
        print(f"📄 Max Pages: {args.max_pages}")
        print(f"⏱️ Timeout: {args.timeout}s")
        print(f"🖥️ Browser: {args.browser.title()} ({'Headless' if args.headless else 'Visible'})")
        print()
        
        # Create tester
        tester = ResponsiveWebsiteTester(url, args.output_dir, args.browser)
        tester.max_pages_to_test = args.max_pages
        tester.timeout = args.timeout * 1000
        
        try:
            await tester.setup_browser(args.headless)
            result = await tester.run_test()
            html_report = tester.generate_html_report(result)
            
            # Show summary
            print("\n" + "=" * 50)
            print("📊 TEST SUMMARY")
            print("=" * 50)
            print(f"🌐 Website: {result.url}")
            print(f"⏱️ Duration: {result.test_duration:.1f} seconds")
            print(f"📄 Pages: {result.pages_tested}")
            print(f"🧩 Sections: {result.sections_tested}")
            
            if result.total_issues == 0:
                print(f"\n✅ PERFECT! No responsive issues found! 🎉")
            else:
                print(f"\n⚠️  Found {result.total_issues} responsive issues")
                high = len([i for i in result.issues if i.severity == 'high'])
                medium = len([i for i in result.issues if i.severity == 'medium'])
                if high > 0:
                    print(f"   🚨 High Priority: {high}")
                if medium > 0:
                    print(f"   ⚠️  Medium Priority: {medium}")
            
            print(f"\n📄 HTML Report: {html_report}")
            print(f"🌐 Open: file://{os.path.abspath(html_report)}")
            print("=" * 50)
            
            return True
            
        finally:
            await tester.cleanup_browser()
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return False


async def main():
    """Main entry point"""
    parser = setup_argument_parser()
    
    # Handle no arguments - show help
    if len(sys.argv) == 1:
        print_banner()
        print("💡 Choose your testing mode:")
        print("   🚀 Quick Mode:       python responsive_website_tester.py --quick")
        print("   🎮 Interactive:     python responsive_website_tester.py --interactive")  
        print("   🛠️  Command Line:    python responsive_website_tester.py https://example.com")
        print("\nFor help: python responsive_website_tester.py --help")
        return
    
    args = parser.parse_args()
    
    try:
        # Interactive mode
        if args.interactive:
            await run_interactive_test()
            return
        
        # Quick mode
        if args.quick:
            print_banner()
            print("⚡ Quick Test Mode - Just enter URL and go!")
            url = get_url_from_user()
            await run_quick_test(url)
            input("\n👋 Press Enter to exit...")
            return
        
        # CLI mode
        if not args.url:
            print("❌ URL required for CLI mode")
            print("Use --interactive or --quick for guided modes")
            return
        
        success = await run_cli_test(args)
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n👋 Testing interrupted. Goodbye!")
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}")
        sys.exit(1)
