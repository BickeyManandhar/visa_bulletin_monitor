# Visa Bulletin Monitor - Quick Start Guide

Get monitoring in 5 minutes! ⚡

## ✅ What You Need

- [x] AWS Account
- [x] AWS CLI configured (`aws configure`)
- [x] Terraform installed
- [x] Python 3.11+
- [x] Your Priority Date: **October 3, 2024**

## 🚀 Setup (5 Minutes)

### Step 1: Configure Email (1 min)

```bash
cp terraform.tfvars.example terraform.tfvars
nano terraform.tfvars  # or use your editor
```

Change:
```hcl
notification_email = "your-email@example.com"  # ← Your email!
```

---

### Step 2: Build (1 min)

**Linux/Mac:**
```bash
chmod +x build.sh test_scraper_local.py trigger.sh trigger.py
./build.sh
```

**Windows:**
```cmd
build.bat
```

---

### Step 3: Test Locally (Optional - 1 min)

```bash
python3 test_scraper_local.py
```

This shows current bulletin and filing date.

---

### Step 4: Deploy (2 minutes)

```bash
terraform init
terraform apply  # Type 'yes'
```

---

### Step 5: Confirm Email

1. Check your email
2. Click "Confirm subscription" in SNS email

✅ **Done!** Monitoring active!

---

## 📧 What Happens Next?

### Automatic Checks

- **When**: Days 15-20 of each month at 9 AM ET
- **What**: Checks DOS Visa Bulletin
- **Notify**: Email on EVERY check

### You'll Get Emails For:

1. **Every check** (routine status)
2. **New bulletin** published
3. **Date moves** forward or backward
4. **YOUR DATE BECOMES CURRENT!** 🎉

---

## 🧪 Test It Now

```bash
# Trigger manually
./trigger.sh  # Linux/Mac
trigger.bat   # Windows
python3 trigger.py  # Any platform
```

**Check email** - you should get notification!

---

## 📊 Verify

```bash
# Check Lambda
aws lambda get-function --function-name Visa-Bulletin-Monitor

# Check DynamoDB
aws dynamodb scan --table-name VisaBulletinStatus

# Check logs
aws logs tail /aws/lambda/Visa-Bulletin-Monitor --since 30m

# Get API endpoint
terraform output api_endpoint
```

---

## 🎯 Your Setup

- **Priority Date**: October 3, 2024 (03OCT24)
- **Category**: EB-3 Other Workers
- **Check Schedule**: Days 15-20 at 9 AM ET
- **Next Check**: 15th of next month

---

## 🔧 Common Customizations

### Add More Emails

```hcl
# terraform.tfvars
additional_emails = ["spouse@example.com"]
```

Then: `terraform apply`

### Change Schedule

```hcl
# terraform.tfvars

# Check days 10-15 instead
check_cron = "cron(0 14 10-15 * ? *)"

# Check every day (not recommended - wastes resources)
check_cron = "cron(0 14 * * ? *)"
```

Then: `terraform apply`

### Update Priority Date

Edit `lambda_function.py`:
```python
MY_PRIORITY_DATE = "15NOV24"  # Your new date
```

Then:
```bash
./build.sh
terraform apply
```

---

## ❓ FAQ

**Q: When will it check?**  
A: Days 15-20 of each month at 9 AM ET

**Q: Why days 15-20?**  
A: New bulletins typically publish mid-month (around 10th-15th)

**Q: How do I test manually?**  
A: Run `./trigger.sh` or use API endpoint

**Q: What if I miss an email?**  
A: Check DynamoDB: `aws dynamodb scan --table-name VisaBulletinStatus`

**Q: How much does it cost?**  
A: < $1/month (usually $0 with free tier)

**Q: Can I check daily?**  
A: Yes, but unnecessary. Bulletins only update monthly.

**Q: What happens when my date is current?**  
A: 🎉 Big congratulations email! File I-485 ASAP!

---

## 🐛 Troubleshooting

### No email received?

```bash
# 1. Check spam
# 2. Confirm SNS subscription
# 3. Test manually
./trigger.sh

# 4. Check logs
aws logs tail /aws/lambda/Visa-Bulletin-Monitor
```

### Build errors?

```bash
# Check Python
python3 --version  # Need 3.11+

# Check pip
pip --version

# Install deps manually
pip install requests beautifulsoup4 python-dateutil
```

### Terraform errors?

```bash
# Check AWS credentials
aws sts get-caller-identity

# Reinitialize
terraform init -upgrade
```

---

## 📱 Mobile Access

**Get API endpoint:**
```bash
terraform output api_endpoint
```

**Add to phone:**
1. Save endpoint URL as bookmark
2. Tap bookmark to trigger check manually
3. Email arrives in 30 seconds!

---

## 🗑️ To Remove

```bash
terraform destroy  # Type 'yes'
```

---

## 📚 More Help

- Full docs: `README.md`
- AWS Console: https://console.aws.amazon.com
- DOS Visa Bulletin: https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html

---

## ✅ Success Checklist

After setup, verify:

- [ ] Email subscription confirmed
- [ ] Received "Monitor Started" email
- [ ] Lambda visible in AWS Console
- [ ] DynamoDB table exists
- [ ] Can trigger manually
- [ ] Logs show successful check

---

**Total Time**: ~5 minutes  
**Monthly Cost**: < $1  
**Maintenance**: None (unless DOS website changes)  

🎯 **Your priority date: October 3, 2024**  
📅 **Next check: 15th-20th of each month**  
📧 **Email on EVERY check**  

**Relax and let the monitor do the work!** 😊

---

🎉 **Good luck with your green card journey!**
