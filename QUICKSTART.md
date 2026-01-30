# 🚀 Quick Start Guide

Get your smoke test automation running in 5 minutes!

## Step 1: Supabase Setup (2 minutes)

1. Go to [Supabase](https://supabase.com) and create a free account
2. Create a new project
3. Go to **SQL Editor** and run the entire `database_schema.sql` file
4. Go to **Project Settings > API** and copy:
   - Project URL (SUPABASE_URL)
   - anon/public key (SUPABASE_KEY)

## Step 2: Local Setup (2 minutes)

```bash
# Clone repository
git clone https://github.com/bahadirgun87-dev/smokeapp.git
cd smokeapp

# Create .env file
cp .env.example .env

# Edit .env and add your Supabase credentials
nano .env  # or use your favorite editor
```

Your `.env` should look like:
```env
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
ENVIRONMENT=development
```

## Step 3: Run with Docker (1 minute)

```bash
# Start everything
docker-compose up --build

# Wait for services to start...
# API will be ready at: http://localhost:8000
# Dashboard will be ready at: http://localhost:8501
```

## Step 4: Create Your First Test

1. Open Dashboard: http://localhost:8501

2. **Add a Site:**
   - Click "Sites" in sidebar
   - Click "Add New Site"
   - Enter:
     - Site Name: "My Test Site"
     - Base URL: "https://example.com" (use your actual site)
   - Click "Create Site"

3. **Add Test Scenarios:**
   - Click "Scenarios" in sidebar
   - Select your site
   - Click "Add New Scenario"
   - Example scenario:
     ```
     Step Name: Navigate to homepage
     Action Type: navigate
     Value: https://example.com
     Step Order: 1
     ```
   - Add more steps (search, click, fill, etc.)

4. **Run Your First Test:**
   - Click "Run Test" in sidebar
   - Select your site
   - Click "Run Test Now"
   - Watch the magic happen! ✨

## Example: E-commerce Checkout Flow

Here's a complete test flow you can copy:

| Order | Step Name | Action Type | Selector | Value |
|-------|-----------|-------------|----------|-------|
| 1 | Navigate to homepage | navigate | - | https://yoursite.com |
| 2 | Click search | click | #search-icon | - |
| 3 | Type search term | fill | #search-input | laptop |
| 4 | Submit search | click | button[type="submit"] | - |
| 5 | Wait for results | wait | - | 2000 |
| 6 | Check results loaded | check_text | - | Search Results |
| 7 | Click first product | click | .product:first-child | - |
| 8 | Verify add to cart | check_element | #add-to-cart | - |

## Troubleshooting

**"Connection refused" error:**
- Wait 30 seconds for services to fully start
- Check logs: `docker-compose logs api`

**"Site not found" error:**
- Make sure you created a site in the dashboard first

**"No scenarios" error:**
- Add at least one scenario for your site

**Dashboard not loading:**
- Wait for services to start
- Try: `docker-compose restart dashboard`

## What's Next?

✅ **Enable Slack Notifications:**
1. Create Slack webhook: https://api.slack.com/messaging/webhooks
2. Add to `.env`: `SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...`
3. Restart: `docker-compose restart`

✅ **Enable Scheduled Tests:**
1. Edit `.env`:
   ```env
   ENABLE_SCHEDULED_TESTS=true
   SCHEDULE_INTERVAL_MINUTES=15
   ```
2. Restart: `docker-compose restart api`

✅ **Deploy to Production:**
- Follow main README.md for Render deployment
- Free tier available!

## Need Help?

- 📖 Read full README.md
- 🐛 Open a GitHub issue
- 📧 Contact support

Happy Testing! 🧪
