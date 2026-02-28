"""
DOS Visa Bulletin Monitor - EB-3 Other Workers Filing Dates
Monitors: https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html
Tracks: Employment-Based "Other Workers" filing dates (Table B - Filing Dates)

Checks days 15-20 of each month for new bulletin
Sends email notification on EVERY check
"""

import json
import boto3
import requests
from datetime import datetime
from bs4 import BeautifulSoup
import os
from zoneinfo import ZoneInfo
from datetime import timezone
import re
from dateutil import parser as date_parser

# AWS clients
sns_client = boto3.client('sns')
dynamodb = boto3.resource('dynamodb')

# Configuration from environment variables
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')
DYNAMODB_TABLE = os.environ.get('DYNAMODB_TABLE', 'VisaBulletinStatus')
VISA_BULLETIN_URL = 'https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html'

# Your Priority Date
MY_PRIORITY_DATE = os.environ.get('MY_PRIORITY_DATE', '03OCT24')  # October 3, 2024

ET = ZoneInfo("America/New_York")

def now_et():
    """Return current Eastern Time (EST/EDT)"""
    return datetime.now(timezone.utc).astimezone(ET)


def parse_visa_date(date_str):
    """
    Parse visa bulletin date to comparable format
    Handles formats: 03OCT24, 3OCT24, 03OCT2024, October 3, 2024, etc.
    Returns: (year, month, day) tuple for comparison
    """
    if not date_str or date_str.strip().upper() in ['C', 'U', 'CURRENT', 'UNAVAILABLE']:
        return None
    
    date_str = date_str.strip()
    
    # Pattern 1: DDMMMYY or DDMMMYYYY (e.g., 03OCT24, 22JUN22)
    match = re.match(r'(\d{1,2})([A-Z]{3})(\d{2,4})', date_str.upper())
    if match:
        day = int(match.group(1))
        month_str = match.group(2)
        year = int(match.group(3))
        
        # Convert 2-digit year to 4-digit
        if year < 100:
            year = 2000 + year if year < 50 else 1900 + year
        
        # Month name to number
        months = {
            'JAN': 1, 'FEB': 2, 'MAR': 3, 'APR': 4, 'MAY': 5, 'JUN': 6,
            'JUL': 7, 'AUG': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12
        }
        month = months.get(month_str, 0)
        
        return (year, month, day)
    
    # Pattern 2: Try dateutil parser for other formats
    try:
        parsed = date_parser.parse(date_str)
        return (parsed.year, parsed.month, parsed.day)
    except:
        return None


def compare_dates(date1_str, date2_str):
    """
    Compare two visa dates
    Returns: -1 if date1 < date2, 0 if equal, 1 if date1 > date2, None if can't parse
    """
    d1 = parse_visa_date(date1_str)
    d2 = parse_visa_date(date2_str)
    
    if d1 is None or d2 is None:
        return None
    
    if d1 < d2:
        return -1
    elif d1 == d2:
        return 0
    else:
        return 1


def is_date_current(bulletin_date_str, my_date_str):
    """
    Check if my priority date is current
    Returns True if bulletin_date >= my_date
    """
    result = compare_dates(bulletin_date_str, my_date_str)
    if result is None:
        return False
    return result >= 0  # bulletin_date >= my_date


def format_visa_date(date_str):
    """
    Format visa date nicely for display
    03OCT24 -> October 3, 2024
    """
    parsed = parse_visa_date(date_str)
    if not parsed:
        return date_str
    
    year, month, day = parsed
    months = ['', 'January', 'February', 'March', 'April', 'May', 'June',
              'July', 'August', 'September', 'October', 'November', 'December']
    
    return f"{months[month]} {day}, {year}"


def scrape_visa_bulletin():
    """
    Scrape DOS Visa Bulletin using the ACTUAL website structure
    1. Find "Current Visa Bulletin" and "Upcoming Visa Bulletin" headings
    2. Extract the link immediately after each heading
    3. Navigate to bulletin page and extract EB-3 Other Workers date
    
    Returns: dict with 'bulletin_month', 'filing_date', 'bulletin_url', or None if error
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        print("DEBUG: Fetching main visa bulletin page...")
        response = requests.get(VISA_BULLETIN_URL, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        current_bulletin = None
        upcoming_bulletin = None
        
        # Find headings
        headings = soup.find_all(['h1', 'h2', 'h3'])
        
        for heading in headings:
            heading_text = heading.get_text(strip=True)
            
            if 'Current Visa Bulletin' in heading_text:
                print(f"DEBUG: Found heading: {heading_text}")
                next_link = heading.find_next('a', href=True)
                if next_link:
                    link_text = next_link.get_text(strip=True)
                    link_href = next_link.get('href', '')
                    
                    # Regex WITHOUT space requirement (handles "March2026")
                    month_match = re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December)(\d{4})', link_text, re.IGNORECASE)
                    
                    if month_match:
                        month_year = month_match.group(0)
                        full_url = link_href if link_href.startswith('http') else f"https://travel.state.gov{link_href}"
                        current_bulletin = {'month': month_year, 'url': full_url}
                        print(f"DEBUG: Found Current Bulletin: {month_year}")
            
            elif 'Upcoming Visa Bulletin' in heading_text:
                print(f"DEBUG: Found heading: {heading_text}")
                next_link = heading.find_next('a', href=True)
                if next_link:
                    link_text = next_link.get_text(strip=True)
                    link_href = next_link.get('href', '')
                    
                    # Regex WITHOUT space requirement (handles "March2026")
                    month_match = re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December)(\d{4})', link_text, re.IGNORECASE)
                    
                    if month_match:
                        month_year = month_match.group(0)
                        full_url = link_href if link_href.startswith('http') else f"https://travel.state.gov{link_href}"
                        upcoming_bulletin = {'month': month_year, 'url': full_url}
                        print(f"DEBUG: Found Upcoming Bulletin: {month_year}")
        
        # Prefer upcoming bulletin if available
        target_bulletin = upcoming_bulletin if upcoming_bulletin else current_bulletin
        
        if not target_bulletin:
            print("ERROR: Could not find current or upcoming bulletin")
            return None
        
        print(f"DEBUG: Using bulletin: {target_bulletin['month']}")
        print(f"DEBUG: Bulletin URL: {target_bulletin['url']}")
        
        # Fetch the actual bulletin page
        print("DEBUG: Fetching bulletin details page...")
        bulletin_response = requests.get(target_bulletin['url'], headers=headers, timeout=10)
        bulletin_response.raise_for_status()
        
        bulletin_soup = BeautifulSoup(bulletin_response.content, 'html.parser')
        
        # Find section "B. DATES FOR FILING OF EMPLOYMENT-BASED VISA APPLICATIONS"
        filing_date = None
        headings = bulletin_soup.find_all(['h2', 'h3', 'h4', 'strong', 'b'])
        target_section = None
        
        for heading in headings:
            text = heading.get_text(strip=True)
            if 'DATES FOR FILING' in text.upper() and 'EMPLOYMENT' in text.upper():
                print(f"DEBUG: Found section: {text}")
                target_section = heading
                break
        
        if not target_section:
            print("WARNING: Could not find 'DATES FOR FILING' section")
            return None
        
        # Find the table after this section
        table = target_section.find_next('table')
        
        if not table:
            print("ERROR: Could not find table after 'DATES FOR FILING' section")
            return None
        
        print("DEBUG: Found table, searching for 'Other Workers' row...")
        
        # Find the "Other Workers" row
        rows = table.find_all('tr')
        
        for row in rows:
            cells = row.find_all(['td', 'th'])
            if len(cells) >= 2:
                first_cell = cells[0].get_text(strip=True)
                
                if 'Other Workers' in first_cell or 'Other Worker' in first_cell:
                    filing_date = cells[1].get_text(strip=True)
                    print(f"DEBUG: Found Other Workers filing date: {filing_date}")
                    break
        
        if not filing_date:
            print("ERROR: Could not find 'Other Workers' filing date")
            return None
        
        result = {
            'bulletin_month': target_bulletin['month'],
            'filing_date': filing_date,
            'bulletin_url': target_bulletin['url'],
            'is_upcoming': bool(upcoming_bulletin),
            'checked_at': now_et().isoformat()
        }
        
        print(f"RESULT: Scraped data: {result}")
        return result
        
    except Exception as e:
        print(f"ERROR: Exception during scraping: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def get_previous_data():
    """Get the previously stored data from DynamoDB"""
    try:
        table = dynamodb.Table(DYNAMODB_TABLE)
        response = table.get_item(Key={'id': 'eb3_other_workers'})
        
        if 'Item' in response:
            return {
                'bulletin_month': response['Item'].get('bulletin_month'),
                'filing_date': response['Item'].get('filing_date'),
                'bulletin_url': response['Item'].get('bulletin_url'),
                'checked_at': response['Item'].get('checked_at')
            }
        return None
    except Exception as e:
        print(f"Error reading from DynamoDB: {str(e)}")
        return None


def save_current_data(data):
    """Save the current bulletin data to DynamoDB"""
    try:
        table = dynamodb.Table(DYNAMODB_TABLE)
        is_current = is_date_current(data['filing_date'], MY_PRIORITY_DATE)
        
        table.put_item(
            Item={
                'id': 'eb3_other_workers',
                'bulletin_month': data['bulletin_month'],
                'filing_date': data['filing_date'],
                'bulletin_url': data['bulletin_url'],
                'is_current': is_current,
                'my_priority_date': MY_PRIORITY_DATE,
                'checked_at': data['checked_at'],
                'last_updated': now_et().isoformat()
            }
        )
        return True
    except Exception as e:
        print(f"Error saving to DynamoDB: {str(e)}")
        return False


def send_notification(subject, message):
    """Send notification via SNS"""
    try:
        response = sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=subject,
            Message=message
        )
        print(f"Notification sent: {response['MessageId']}")
        return True
    except Exception as e:
        print(f"Error sending notification: {str(e)}")
        return False


def lambda_handler(event, context):
    """Main Lambda handler - checks DOS Visa Bulletin and sends notifications"""
    
    print(f"Starting Visa Bulletin check at {now_et().isoformat()}")
    
    current_data = scrape_visa_bulletin()
    
    if not current_data:
        error_msg = "❌ ERROR: Unable to scrape DOS Visa Bulletin website"
        print(error_msg)
        send_notification("Visa Bulletin Monitor Error", error_msg)
        return {'statusCode': 500, 'body': json.dumps({'error': 'Failed to scrape website'})}
    
    print(f"Current data: {current_data}")
    
    previous_data = get_previous_data()
    my_date_is_current = is_date_current(current_data['filing_date'], MY_PRIORITY_DATE)
    
    new_bulletin = False
    date_moved_forward = False
    date_moved_backward = False
    
    if previous_data:
        new_bulletin = previous_data['bulletin_month'] != current_data['bulletin_month']
        if previous_data['filing_date'] != current_data['filing_date']:
            comparison = compare_dates(current_data['filing_date'], previous_data['filing_date'])
            if comparison == 1:
                date_moved_forward = True
            elif comparison == -1:
                date_moved_backward = True
    
    # Handle different scenarios
    if not previous_data:
        subject = "Visa Bulletin Monitor Started"
        message = f"""DOS Visa Bulletin Monitor is now active!

📅 Monitoring: EB-3 Other Workers (All Chargeability)
🎯 Your Priority Date: {format_visa_date(MY_PRIORITY_DATE)}

Current Status:
📊 Bulletin Month: {current_data['bulletin_month']}
📆 Filing Date: {current_data['filing_date']} ({format_visa_date(current_data['filing_date'])})
🔗 URL: {current_data['bulletin_url']}

Your Status: {"✅ CURRENT!" if my_date_is_current else "⏳ Waiting"}

You will receive an email on EVERY check (days 15-20 of each month)
Special notifications when:
- New bulletin is published
- Filing date moves forward or backward
- Your priority date becomes CURRENT!

Next check: Between 15th-20th of next month

Timestamp: {now_et().strftime('%Y-%m-%d %I:%M %p %Z')}"""
        
        save_current_data(current_data)
        send_notification(subject, message)
        
        return {'statusCode': 200, 'body': json.dumps({'message': 'First run - data stored', 'data': current_data, 'my_priority_date': MY_PRIORITY_DATE, 'is_current': my_date_is_current})}
    
    elif new_bulletin and my_date_is_current and not is_date_current(previous_data['filing_date'], MY_PRIORITY_DATE):
        subject = "🎉🎊 YOUR PRIORITY DATE IS NOW CURRENT!"
        message = f"""╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🎉🎉🎉 CONGRATULATIONS! 🎉🎉🎉                            ║
║                                                              ║
║   YOUR PRIORITY DATE IS NOW CURRENT!                         ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

✅ New bulletin published AND your priority date is NOW CURRENT!

📊 New Bulletin: {current_data['bulletin_month']}
   Previous: {previous_data['bulletin_month']}

📆 Filing Date:
   Previous: {previous_data['filing_date']} ({format_visa_date(previous_data['filing_date'])})
   Current: {current_data['filing_date']} ({format_visa_date(current_data['filing_date'])})

🎯 Your Priority Date: {format_visa_date(MY_PRIORITY_DATE)}

🚀 YOU CAN NOW FILE YOUR I-485!

NEXT STEPS:
1. Coordinate with your immigration attorney
2. Prepare I-485 application packet
3. File as soon as possible (dates can retrogress)

🔗 View Bulletin: {current_data['bulletin_url']}

Timestamp: {now_et().strftime('%Y-%m-%d %I:%M %p %Z')}

🎊 Best of luck with your green card application! 🎊"""
        
        save_current_data(current_data)
        send_notification(subject, message)
        
        return {'statusCode': 200, 'body': json.dumps({'message': 'Priority date became current', 'previous': previous_data, 'current': current_data, 'my_priority_date': MY_PRIORITY_DATE, 'is_current': True})}
    
    elif date_moved_backward:
        subject = "⚠️ RETROGRESSION: Visa Filing Date Moved Backward"
        message = f"""⚠️⚠️ RETROGRESSION ALERT ⚠️⚠️

📊 Bulletin: {current_data['bulletin_month']}
{"   (New bulletin published)" if new_bulletin else "   (Same bulletin)"}

📆 Filing Date RETROGRESSED:
   Previous: {previous_data['filing_date']} ({format_visa_date(previous_data['filing_date'])})
   Current: {current_data['filing_date']} ({format_visa_date(current_data['filing_date'])})
   ⬇️ Moved BACKWARD

🎯 Your Priority Date: {format_visa_date(MY_PRIORITY_DATE)}
   Status: {"⏳ Still waiting" if not my_date_is_current else "✅ Still current (for now)"}

This means:
- Visa demand exceeded supply
- Filing dates moved backward

🔗 View Bulletin: {current_data['bulletin_url']}

Timestamp: {now_et().strftime('%Y-%m-%d %I:%M %p %Z')}"""
        
        save_current_data(current_data)
        send_notification(subject, message)
        
        return {'statusCode': 200, 'body': json.dumps({'message': 'Retrogression detected', 'previous': previous_data, 'current': current_data, 'my_priority_date': MY_PRIORITY_DATE, 'is_current': my_date_is_current})}
    
    elif new_bulletin and date_moved_forward:
        subject = f"📊 New Visa Bulletin - Date Moved Forward"
        message = f"""DOS Visa Bulletin - New Bulletin Published

📊 New Bulletin: {current_data['bulletin_month']}
   Previous: {previous_data['bulletin_month']}

📆 Filing Date Moved FORWARD:
   Previous: {previous_data['filing_date']} ({format_visa_date(previous_data['filing_date'])})
   Current: {current_data['filing_date']} ({format_visa_date(current_data['filing_date'])})
   ⬆️ Progress!

🎯 Your Priority Date: {format_visa_date(MY_PRIORITY_DATE)}
   Status: {"✅ CURRENT!" if my_date_is_current else "⏳ Getting closer!"}

{"🎉 You can now file I-485!" if my_date_is_current else "Keep waiting - date is moving in the right direction!"}

🔗 View Bulletin: {current_data['bulletin_url']}

Timestamp: {now_et().strftime('%Y-%m-%d %I:%M %p %Z')}"""
        
        save_current_data(current_data)
        send_notification(subject, message)
        
        return {'statusCode': 200, 'body': json.dumps({'message': 'New bulletin, date moved forward', 'previous': previous_data, 'current': current_data, 'my_priority_date': MY_PRIORITY_DATE, 'is_current': my_date_is_current})}
    
    elif new_bulletin:
        subject = f"📊 New Visa Bulletin - {current_data['bulletin_month']}"
        message = f"""DOS Visa Bulletin - New Bulletin Published

📊 New Bulletin: {current_data['bulletin_month']}
   Previous: {previous_data['bulletin_month']}

📆 Filing Date (unchanged):
   Still: {current_data['filing_date']} ({format_visa_date(current_data['filing_date'])})

🎯 Your Priority Date: {format_visa_date(MY_PRIORITY_DATE)}
   Status: {"✅ CURRENT!" if my_date_is_current else "⏳ Still waiting"}

🔗 View Bulletin: {current_data['bulletin_url']}

Timestamp: {now_et().strftime('%Y-%m-%d %I:%M %p %Z')}"""
        
        save_current_data(current_data)
        send_notification(subject, message)
        
        return {'statusCode': 200, 'body': json.dumps({'message': 'New bulletin, date unchanged', 'previous': previous_data, 'current': current_data, 'my_priority_date': MY_PRIORITY_DATE, 'is_current': my_date_is_current})}
    
    else:
        subject = f"Visa Bulletin Check - {current_data['bulletin_month']}"
        message = f"""DOS Visa Bulletin - Routine Check

📊 Current Bulletin: {current_data['bulletin_month']}
   (No new bulletin yet)

📆 Filing Date: {current_data['filing_date']} ({format_visa_date(current_data['filing_date'])})

🎯 Your Priority Date: {format_visa_date(MY_PRIORITY_DATE)}
   Status: {"✅ CURRENT!" if my_date_is_current else "⏳ Waiting"}

No changes since last check.

Next check: Between 15th-20th of next month

🔗 View Bulletin: {current_data['bulletin_url']}

Timestamp: {now_et().strftime('%Y-%m-%d %I:%M %p %Z')}"""
        
        save_current_data(current_data)
        send_notification(subject, message)
        
        return {'statusCode': 200, 'body': json.dumps({'message': 'No changes', 'current': current_data, 'my_priority_date': MY_PRIORITY_DATE, 'is_current': my_date_is_current})}