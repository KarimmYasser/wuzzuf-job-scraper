# Wuzzuf Engineering Jobs Scraper 🚀

A powerful web scraping tool built with Python and Selenium to extract engineering job listings from Wuzzuf.net, Egypt's leading job portal.

## 📋 Features

- **Engineering-Focused**: Automatically filters for engineering-related positions
- **Multi-Search Support**: Search for multiple job titles in a single run
- **Smart Pagination**: Automatically navigates through multiple pages of results
- **Comprehensive Data Extraction**: Captures job title, company, location, experience level, posting date, and more
- **Multiple Export Formats**: Saves data in both CSV and JSON formats
- **Robust Error Handling**: Handles network issues and page loading problems gracefully
- **Stealth Mode**: Uses anti-detection techniques to avoid being blocked
- **Real-time Logging**: Provides detailed feedback during the scraping process

## 🛠️ Technology Stack

- **Python 3.7+**
- **Selenium WebDriver** - For web automation
- **Pandas** - For data manipulation and export
- **Chrome WebDriver** - Browser automation

## 📦 Installation

### Prerequisites

1. **Python 3.7 or higher**
2. **Google Chrome browser**
3. **ChromeDriver** (will be managed automatically by Selenium)

### Setup Steps

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd web_scrap
   ```

2. **Install required packages**
   ```bash
   pip install selenium pandas
   ```

3. **Verify ChromeDriver**
   - Selenium will automatically download and manage ChromeDriver
   - Ensure Google Chrome is installed on your system

## 🚀 Usage

### Basic Usage

Run the scraper with default settings:

```bash
python main.py
```

### Interactive Mode

The scraper will prompt you for:
- Whether to show the browser window during scraping
- Custom search terms (or use defaults)

### Default Search Terms

- Mechanical Engineer
- Software Engineer  
- Civil Engineer

### Example Output

```
🚀 Starting Updated Wuzzuf Engineering Jobs Scraper!

--- Searching for: mechanical engineer ---
📄 Scraping page 1 for 'mechanical engineer'...
✅ Job 1: Senior Mechanical Engineer at ABC Engineering
✅ Job 2: Mechanical Design Engineer at XYZ Corp

Total engineering jobs found: 25

🎉 SCRAPING RESULTS 🎉
📊 Top companies:
ABC Engineering    3
XYZ Corp          2
Tech Solutions    2

🏠 Top locations:
Cairo             8
Alexandria        5
Remote            3

💼 Experience levels:
Mid Level         10
Senior Level      8
Entry Level       7
```

## 📊 Data Output

### CSV Format
- Timestamp-based filename: `wuzzuf_engineering_jobs_25_jobs_20241201_143022.csv`
- Columns: title, company, location, experience_level, posting_date, description, application_link, job_type, skills, scraped_at

### JSON Format
- Timestamp-based filename: `wuzzuf_engineering_jobs_25_jobs_20241201_143022.json`
- Structured JSON with all job details

## 🔧 Configuration

### Search Terms
Modify the search terms by editing the `search_terms` list in the `main()` function:

```python
search_terms = ["data engineer", "devops engineer", "python developer"]
```

### Engineering Keywords
Customize the engineering filter by modifying the `engineering_keywords` list:

```python
self.engineering_keywords = [
    'software', 'mechanical', 'civil', 'electrical', 'computer',
    'developer', 'programmer', 'ai', 'machine learning'
    # Add your keywords here
]
```

### Maximum Pages
Adjust the number of pages to scrape:

```python
max_pages = 5  # Scrape 5 pages per search term
```

## 🛡️ Anti-Detection Features

- **Realistic User Agent**: Mimics real browser behavior
- **Random Delays**: Prevents pattern detection
- **Stealth Options**: Disables automation detection
- **Headless Mode**: Optional invisible browsing

## 🐛 Troubleshooting

### Common Issues

1. **ChromeDriver Issues**
   ```
   Error: ChromeDriver not found
   ```
   **Solution**: Update Chrome browser or reinstall selenium

2. **No Jobs Found**
   - Check the generated `page_debug.html` file
   - Verify your internet connection
   - Try different search terms

3. **Slow Performance**
   - Reduce `max_pages` parameter
   - Enable headless mode
   - Check your internet connection

### Debug Mode

If no jobs are found, the scraper automatically saves the page source to `page_debug.html` for manual inspection.

## 📁 Project Structure

```
web_scrap/
├── main.py              # Main scraper script
├── README.md           # This file
├── requirements.txt    # Package dependencies (create this)
└── output/            # Generated data files (created automatically)
    ├── *.csv          # CSV exports
    ├── *.json         # JSON exports
    └── page_debug.html # Debug file (when needed)
```

## 🤝 Contributing

1. Fork the project
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## ⚖️ Legal Notice

- This tool is for educational and research purposes
- Respect Wuzzuf.net's robots.txt and terms of service
- Don't overload their servers with too many requests
- Use responsibly and ethically

## 🔮 Future Enhancements

- [ ] Support for other job portals
- [ ] Email notifications for new jobs
- [ ] Database integration
- [ ] Advanced filtering options
- [ ] GUI interface
- [ ] Salary information extraction
- [ ] Job alert scheduling

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section
2. Review the generated log files
3. Examine the `page_debug.html` file
4. Create an issue with detailed error information

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

**Happy Job Hunting! 🎯**

*Built with ❤️ for the engineering community*
