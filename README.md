# 📱 Responsive Website Tester

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Playwright](https://img.shields.io/badge/Playwright-🎭-green.svg)](https://playwright.dev/)

> **Complete automated testing framework for responsive web design on mobile devices**

Test any website's mobile responsiveness with our comprehensive iPhone viewport testing tool. Automatically detects layout issues, captures screenshots, and generates detailed HTML reports.

![Responsive Website Tester Demo](https://via.placeholder.com/800x400/007bff/ffffff?text=Responsive+Website+Tester+Demo)

## ✨ Features

### 🔍 **Comprehensive Analysis**
- **Automatic Section Detection** - Identifies headers, navigation, content, sidebars, and footers
- **Smart Layout Testing** - Detects horizontal overflow, element overlapping, and text cutoff
- **Menu Navigation Testing** - Automatically clicks through navigation items and tests sub-pages
- **Enhanced Loading Detection** - Waits for spinners, animations, and dynamic content

### 📸 **Advanced Screenshot Technology**
- **Intelligent Screenshot Capture** - Handles pages of any size, including extremely tall ones
- **Tiled Screenshot Stitching** - Automatically combines multiple screenshots for very tall pages
- **Smart Summary Mode** - Captures top/middle/bottom sections for massive pages
- **Issue Highlighting** - Visual annotations mark problem areas with color-coded severity

### 🌐 **Multi-Browser Support**
- **Firefox & Chromium** - Choose the best browser for website compatibility
- **Mobile Emulation** - Perfect iPhone 12 viewport simulation (390×844px)
- **Headless & Visible Modes** - Watch tests run or run silently in background

### 📊 **Professional Reporting**
- **Beautiful HTML Reports** - Comprehensive, mobile-friendly test results
- **Embedded Screenshots** - Full-page website views with issue annotations  
- **Detailed Analytics** - Performance metrics, content statistics, and technical details
- **Multiple Export Formats** - HTML, Markdown, and JSON report options

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/responsive-website-tester.git
cd responsive-website-tester

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install firefox chromium
```

### Basic Usage

```bash
# Test any website (Firefox recommended for better compatibility)
python responsive_website_tester.py https://example.com --browser firefox

# Interactive mode with guided setup
python responsive_website_tester.py --interactive

# Quick test mode
python responsive_website_tester.py --quick

# Visible browser window (watch the testing process)
python responsive_website_tester.py https://example.com --browser firefox --max-pages 3
```

### Advanced Options

```bash
# Comprehensive test with custom settings
python responsive_website_tester.py https://your-website.com \
  --browser firefox \
  --max-pages 10 \
  --timeout 60 \
  --output-dir my_test_results

# Headless mode for CI/CD pipelines
python responsive_website_tester.py https://your-website.com \
  --browser chromium \
  --headless \
  --max-pages 5
```

## 📖 Usage Modes

### 🎮 Interactive Mode
Perfect for beginners - guided setup with browser selection and test configuration:
```bash
python responsive_website_tester.py --interactive
```

### ⚡ Quick Mode
Fastest testing - just enter URL and go:
```bash
python responsive_website_tester.py --quick
```

### 🛠️ Command Line Mode
Full control over all testing parameters:
```bash
python responsive_website_tester.py <URL> [OPTIONS]
```

## 🔧 Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--browser` | Browser to use (`chromium` or `firefox`) | `chromium` |
| `--max-pages` | Maximum pages to test from navigation | `5` |
| `--timeout` | Page load timeout in seconds | `30` |
| `--headless` | Run browser without visible window | `False` |
| `--output-dir` | Directory for test results | `test_results` |
| `--interactive` | Run in interactive mode | `False` |
| `--quick` | Run in quick mode | `False` |
| `--verbose` | Enable detailed output | `False` |

## 📊 Test Results

### HTML Report Features
- **📱 Mobile Viewport Preview** - See exactly how your site appears on iPhone 12
- **🎯 Issue Detection** - Color-coded responsive problems with severity levels
- **📸 Complete Screenshots** - Full-page captures using advanced tiling technology  
- **📈 Performance Metrics** - Load times, content statistics, and technical details
- **🔍 Section Analysis** - Detailed breakdown of each page section

### Sample Report Output
```
📊 TEST SUMMARY
🌐 Website: https://example.com
⏱️ Duration: 25.6 seconds  
📄 Pages: 3
🧩 Sections: 8

⚠️ Found 2 responsive issues
   🚨 High Priority: 0
   ⚠️ Medium Priority: 2  
   ℹ️ Low Priority: 0

📄 HTML Report: test_results/responsive_test_report.html
```

## 🎯 Detected Issues

### Layout Problems
- **Horizontal Overflow** - Content extends beyond mobile viewport
- **Element Overlapping** - UI components positioned on top of each other
- **Text Cutoff** - Text content truncated or not fully visible
- **Images Beyond Viewport** - Images extending outside the screen boundaries

### Navigation Issues  
- **Menu Functionality** - Navigation items not working on mobile
- **Touch Target Size** - Buttons too small for touch interaction
- **Scrolling Problems** - Horizontal scroll bars on mobile

### Performance Concerns
- **Large Screenshots** - Pages too big for standard capture (handled automatically)
- **Loading Issues** - Content not loading properly on mobile browsers
- **Animation Problems** - CSS animations causing layout issues

## 🌟 Why Choose This Tool?

### 🎯 **Accuracy**
- Real browser testing (not just CSS simulation)
- Actual iPhone viewport dimensions and user agent
- Tests real user interactions and navigation flows

### 🚀 **Comprehensive**  
- Tests entire websites, not just individual pages
- Follows navigation links automatically
- Captures both visual and functional issues

### 🛠️ **Easy to Use**
- Multiple usage modes for different skill levels
- Clear, actionable reports with visual examples
- Works with any website (no setup required)

### 🔧 **Flexible**
- Multiple browser options for compatibility  
- Configurable test depth and timeout settings
- Various output formats and report styles

## 📝 Examples

### Test E-commerce Site
```bash
# Comprehensive e-commerce testing
python responsive_website_tester.py https://shop.example.com \
  --browser firefox \
  --max-pages 8 \
  --timeout 45
```

### CI/CD Integration
```bash
# Automated testing in deployment pipeline  
python responsive_website_tester.py https://staging.example.com \
  --headless \
  --browser chromium \
  --max-pages 5 \
  --output-dir ci_reports
```

### Development Testing
```bash
# Local development testing with visible browser
python responsive_website_tester.py http://localhost:3000 \
  --browser firefox \
  --max-pages 3
```

## 🎨 Sample Screenshots

### Issue Detection
The tool automatically highlights responsive issues:
- 🔴 **High Priority**: Critical layout breaks  
- 🟠 **Medium Priority**: Usability issues
- 🔵 **Low Priority**: Minor improvements

### Full-Page Capture
Advanced screenshot technology handles any page size:
- **Regular Pages**: Single full-page screenshot
- **Tall Pages**: Tiled screenshots stitched together  
- **Massive Pages**: Smart summary (top/middle/bottom sections)

## 🔧 Technical Requirements

### System Requirements
- **Python 3.8+**
- **Windows, macOS, or Linux**
- **2GB RAM minimum (4GB recommended)**
- **Internet connection** for testing external websites

### Dependencies
- **Playwright** - Browser automation
- **Pillow (PIL)** - Image processing and highlighting
- **BeautifulSoup4** - HTML parsing  
- **Jinja2** - Report template rendering

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### 🐛 Report Bugs
- Use GitHub Issues to report problems
- Include website URL, browser type, and error messages
- Attach generated reports if possible

### 💡 Suggest Features
- Open Feature Request issues
- Describe the use case and expected behavior  
- Consider contributing implementation if possible

### 🔧 Submit Pull Requests
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Playwright Team** - Excellent browser automation framework
- **Python Community** - Amazing libraries and ecosystem
- **Open Source Contributors** - Inspiration and code examples

## 📞 Support

### 📚 Documentation
- **GitHub Wiki** - Detailed guides and tutorials
- **Issues** - Bug reports and feature requests
- **Discussions** - Community support and questions

### 💬 Community
- **GitHub Discussions** - Ask questions and share experiences
- **Issue Tracker** - Report bugs and request features  

### 🔗 Links
- **Repository**: https://github.com/yourusername/responsive-website-tester
- **Documentation**: https://github.com/yourusername/responsive-website-tester/wiki
- **Issue Tracker**: https://github.com/yourusername/responsive-website-tester/issues

---

<div align="center">

**⭐ Star this repository if it helped you! ⭐**

*Made with ❤️ for responsive web development*

</div>