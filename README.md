# 🔗 LinkedIn Employee Scraper

A robust automation tool built with Selenium to gather company employee counts from LinkedIn pages and export them to organized Excel files.

## 🛠️ Installation & Setup

1. **Navigate** to this directory:
   ```bash
   cd linkedin-employee-scraper

2. Install only the required dependencies for this tool:
   ```bash
   pip install -r requirements.txt

3. Run the scraper:
   ```bash
   python linkedin-employee-scraper.py input.xlsx output.xlsx

📋 Features <br>
Smart Column Detection: Automatically identifies the LinkedIn URL column in your input Excel.

Data Normalization: Cleans and formats raw LinkedIn strings (e.g., converts "501-1,000 employees" to "501+").

Reliable Error Handling: Logs status (Success/Not Found/Error) for every URL processed.

