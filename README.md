# DOS Visa Bulletin Monitor - EB-3 Other Workers

Automated monitoring system for Department of State (DOS) Visa Bulletin. Tracks Employment-Based "Other Workers" filing dates and sends email notifications on EVERY check.

## 🎯 What It Does

- **Monitors**: https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html
- **Tracks**: Table B - "DATES FOR FILING OF EMPLOYMENT-BASED VISA APPLICATIONS"
- **Category**: Other Workers (EB-3)
- **Column**: "All Chargeability Areas Except Those Listed"
- **Your Priority Date**: October 3, 2024 (03OCT24)
- **Checks**: Days 15-20 of each month at 9 AM ET
- **Notifies**: Email on EVERY check + special alerts

## 📋 Why Days 15-20?

New visa bulletins are typically published mid-month (usually around the 10th-15th). Checking days 15-20 ensures you catch the new bulletin shortly after publication without checking too frequently.

## 📁 Project Structure

```
visa_bulletin_monitor/
├── lambda_function.py          # Main scraper and notification logic
├── main.tf                     # Terraform infrastructure
├── variables.tf                # Terraform variables
├── outputs.tf                  # Terraform outputs
├── requirements.txt            # Python dependencies
├── build.sh                    # Build script (Linux/Mac)
├── build.bat                   # Build script (Windows)
├── trigger.sh                  # Manual trigger (Linux/Mac)
├── trigger.bat                 # Manual trigger (Windows)
├── trigger.py                  # Manual trigger (Python)
├── test_scraper_local.py       # Local testing script
├── terraform.tfvars.example    # Example configuration
├── .gitignore                  # Git ignore file
├── README.md                   # This file
└── QUICKSTART.md              # Quick setup guide
```

## 🚀 Quick Start

### 1. Prerequisites

- AWS Account with CLI configured
- Terraform installed (>= 1.0)
- Python 3.11+ with pip
- Your Priority Date: **October 3, 2024**

### 2. Configure

```bash
cd visa_bulletin_monitor

# Copy example config
cp terraform.tfvars.example terraform.tfvars

# Edit with your email
nano terraform.tfvars
```

### 3. Build

```bash
# Linux/Mac
chmod +x build.sh
./build.sh

# Windows
build.bat
```

### 4. Deploy

```bash
terraform init
terraform apply  # Type 'yes'
```

### 5. Confirm Email

Check email and **confirm SNS subscription**!

## 📧 Email Notifications

You'll receive emails for:

### 1. Every Check (Days 15-20)
```
Subject: Visa Bulletin Check - February 2026

Current Bulletin: February 2026
Filing Date: 22JUN22 (June 22, 2022)
Your Priority Date: October 3, 2024
Status: ⏳ Waiting

No changes since last check.
```

### 2. New Bulletin Published
```
Subject: 📊 New Visa Bulletin - March 2026

New Bulletin: March 2026
Previous: February 2026

Filing Date: 22JUN22 (June 22, 2022)
Your Priority Date: October 3, 2024
Status: ⏳ Still waiting
```

### 3. Date Moved Forward
```
Subject: 📊 New Visa Bulletin - Date Moved Forward

Filing Date Moved FORWARD:
   Previous: 22JUN22 (June 22, 2022)
   Current: 01AUG24 (August 1, 2024)
   ⬆️ Progress!

Your Priority Date: October 3, 2024
Status: ⏳ Getting closer!
```

### 4. Retrogression Detected
```
Subject: ⚠️ RETROGRESSION: Visa Filing Date Moved Backward

Filing Date RETROGRESSED:
   Previous: 01OCT24 (October 1, 2024)
   Current: 15SEP24 (September 15, 2024)
   ⬇️ Moved BACKWARD

Your Priority Date: October 3, 2024
Status: ⏳ Still waiting
```

### 5. YOUR DATE BECOMES CURRENT! 🎉
```
Subject: 🎉🎊 YOUR PRIORITY DATE IS NOW CURRENT!

╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🎉🎉🎉 CONGRATULATIONS! 🎉🎉🎉                            ║
║                                                              ║
║   YOUR PRIORITY DATE IS NOW CURRENT!                         ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

Filing Date: 03OCT24 (October 3, 2024)
Your Priority Date: October 3, 2024

🚀 YOU CAN NOW FILE YOUR I-485!

NEXT STEPS:
1. Coordinate with your immigration attorney
2. Prepare I-485 application packet
3. File as soon as possible
```

## 🧪 Testing

### Test Locally (Before Deploying)

```bash
python3 test_scraper_local.py
```

This shows:
- Current and Upcoming bulletins
- Filing date for Other Workers
- Whether your date is current

### Test After Deployment

```bash
# Via API Gateway
./trigger.sh  # Linux/Mac
trigger.bat   # Windows
python3 trigger.py  # Cross-platform

# Via AWS CLI
aws lambda invoke \
  --function-name Visa-Bulletin-Monitor \
  response.json

cat response.json
```

### Check Logs

```bash
aws logs tail /aws/lambda/Visa-Bulletin-Monitor --follow
```

## 🔧 Configuration

### Change Your Priority Date

Edit `lambda_function.py`:
```python
MY_PRIORITY_DATE = "03OCT24"  # Your date here
```

### Add More Emails

Edit `terraform.tfvars`:
```hcl
notification_email = "primary@example.com"
additional_emails = ["spouse@example.com", "attorney@example.com"]
```

### Change Check Schedule

Edit `terraform.tfvars`:
```hcl
# Check days 10-15 instead
check_cron = "cron(0 14 10-15 * ? *)"

# Check every day
check_cron = "cron(0 14 * * ? *)"

# Check twice per month (10th and 20th)
check_cron = "cron(0 14 10,20 * ? *)"
```

## 📊 Monitoring

### Check Status

```bash
# View DynamoDB data
aws dynamodb scan --table-name VisaBulletinStatus

# Recent logs
aws logs tail /aws/lambda/Visa-Bulletin-Monitor --since 1h

# Manual trigger
curl "$(terraform output -raw api_endpoint)"
```

### What's Stored in DynamoDB

```json
{
  "id": "eb3_other_workers",
  "bulletin_month": "February 2026",
  "filing_date": "22JUN22",
  "bulletin_url": "https://travel.state.gov/...",
  "is_current": false,
  "my_priority_date": "03OCT24",
  "checked_at": "2026-02-15T09:00:00-05:00"
}
```

## 🔍 How It Works

### Step 1: Check for New Bulletin
- Scrapes main visa bulletin page
- Looks for "Upcoming Visa Bulletin" section
- If found → new bulletin available
- If not → uses "Current Visa Bulletin"

### Step 2: Extract Filing Date
- Navigates to bulletin page
- Finds section: "B. DATES FOR FILING OF EMPLOYMENT-BASED VISA APPLICATIONS"
- Locates "Other Workers" row
- Extracts date from "All Chargeability" column

### Step 3: Compare & Notify
- Compares with previous bulletin (from DynamoDB)
- Compares filing date with your priority date
- Sends appropriate email notification
- Saves new data to DynamoDB

## 📅 Date Parsing

The scraper handles multiple date formats:
- `03OCT24` (standard visa bulletin format)
- `3OCT24` (without leading zero)
- `03OCT2024` (4-digit year)
- `October 3, 2024` (full text)
- `10/03/2024` (numeric)

## 💰 AWS Costs

**Estimated: < $1/month** (usually $0 with free tier)

- **Lambda**: ~$0.10/month (6 days × 12 months = 72 invocations/year)
- **DynamoDB**: $0 (free tier: 25 GB, 25 WCU, 25 RCU)
- **SNS**: $0 (free tier: 1,000 emails/month)
- **API Gateway**: $0 (minimal manual triggers)
- **CloudWatch**: $0 (free tier: 5 GB logs)

## 🔒 Security

- Least-privilege IAM role
- Only accesses:
  - VisaBulletinStatus DynamoDB table
  - Visa-Bulletin-Notifications SNS topic
  - CloudWatch Logs
- API Gateway optional (can be removed)

## 🐛 Troubleshooting

### No Email Received?

1. Check spam folder
2. Confirm SNS subscription (check email)
3. Verify email in `terraform.tfvars`
4. Check logs: `aws logs tail /aws/lambda/Visa-Bulletin-Monitor`

### Wrong Date Detected?

Run local test:
```bash
python3 test_scraper_local.py
```

Check what's actually on the website vs what scraper found.

### Website Structure Changed?

DOS may change their website HTML. If scraper breaks:

1. Run: `python3 test_scraper_local.py`
2. Check error messages
3. Update `lambda_function.py` scraping logic
4. Rebuild: `./build.sh`
5. Deploy: `terraform apply`

### Lambda Errors?

```bash
# Recent logs
aws logs tail /aws/lambda/Visa-Bulletin-Monitor --since 30m

# Common issues:
# - Timeout: Increase in main.tf (currently 30 sec)
# - Network: Check VPC settings if applicable
# - Permissions: Verify IAM role
```

## 🔄 Updates

### Update Priority Date

```bash
# Edit lambda_function.py
nano lambda_function.py  # Change MY_PRIORITY_DATE

# Rebuild and deploy
./build.sh
terraform apply
```

### Update Check Schedule

```bash
# Edit terraform.tfvars
nano terraform.tfvars  # Change check_cron

# Apply changes
terraform apply
```

## 🗑️ Cleanup

To remove all AWS resources:

```bash
terraform destroy  # Type 'yes'
```

This deletes:
- Lambda function and layer
- DynamoDB table (and all data)
- SNS topic and subscriptions
- EventBridge rule
- API Gateway
- IAM roles and policies
- CloudWatch logs

## 📚 Understanding Visa Bulletin Tables

The visa bulletin has TWO tables:

### Table A: Final Action Dates
- For immigrants already in the US
- Determines when USCIS will approve I-485

### Table B: Dates for Filing (**This is what we track!**)
- For filing I-485 applications
- Usually more current than Table A
- What you need to watch to know when to file

We track **Table B** because that's what determines when you can **submit** your I-485.

## 🎯 Next Steps After Your Date Becomes Current

1. **Don't delay!** Dates can retrogress
2. **Contact your attorney** immediately
3. **Prepare I-485 packet**:
   - Form I-485 (Adjustment of Status)
   - Form I-765 (Work Authorization)
   - Form I-131 (Travel Document)
   - Medical exam (I-693)
   - Supporting documents
4. **File as soon as possible**
5. **Keep monitoring** - even after filing

## 📖 Additional Resources

- [DOS Visa Bulletin](https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html)
- [USCIS I-485 Instructions](https://www.uscis.gov/i-485)
- [Visa Bulletin Explained](https://www.uscis.gov/visabulletininfo)
- [AWS Lambda Docs](https://docs.aws.amazon.com/lambda/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)

## 🆘 Support

If issues persist:

1. Check logs: `aws logs tail /aws/lambda/Visa-Bulletin-Monitor`
2. Test locally: `python3 test_scraper_local.py`
3. Verify config: `terraform output`
4. Review DynamoDB: `aws dynamodb scan --table-name VisaBulletinStatus`

## 📝 License

This project is provided as-is for personal use.

## ⚠️ Disclaimer

- This monitor scrapes a public government website
- Website structure may change, requiring code updates
- Not affiliated with DOS or USCIS
- For informational purposes only
- Consult immigration attorney for legal advice

---

**Built with:** AWS Lambda, Python, Terraform, BeautifulSoup4

**Deployment time:** ~5 minutes

**Maintenance:** Minimal (only if DOS website structure changes)

**Priority Date:** October 3, 2024 (03OCT24)

**Category:** EB-3 Other Workers (All Chargeability)
