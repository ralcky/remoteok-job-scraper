"""
Add UTF-8 BOM to CSV for Excel compatibility
"""

import codecs

print("Fixing CSV encoding for Excel...")

# Read current CSV
with open('output/remoteok_tech_jobs.csv', 'r', encoding='utf-8') as f:
    content = f.read()

# Write with UTF-8 BOM (Excel-friendly)
with open('output/remoteok_tech_jobs.csv', 'w', encoding='utf-8-sig') as f:
    f.write(content)

print("✅ Fixed! CSV now has UTF-8 BOM")
print("Close Excel and reopen the CSV file")