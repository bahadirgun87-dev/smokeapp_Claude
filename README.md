# 🧪 Smoke Test Automation

Production-ready smoke test automation system for e-commerce websites. Built with Python, FastAPI, Playwright, and Streamlit.

## 🌟 Features

- ✅ **Automated Testing**: Run smoke tests on critical user flows
- 🎯 **Dynamic Scenarios**: Configure test steps via database
- 📊 **Beautiful Dashboard**: Real-time monitoring with Streamlit
- 🔔 **Slack Notifications**: Get alerted on test failures
- ⏰ **Scheduled Tests**: Run tests automatically at intervals
- 📸 **Screenshots**: Capture and store failure screenshots
- 🐳 **Docker Ready**: Easy deployment with Docker/docker-compose
- 🆓 **Zero Cost**: Uses free tiers (Supabase, Render)

## 🏗️ Architecture

```
├── app/                    # FastAPI Backend
│   ├── api/               # REST API endpoints
│   ├── core/              # Config, database, logging
│   ├── models/            # Pydantic schemas
│   └── services/          # Business logic (Playwright, notifications)
├── dashboard/             # Streamlit Dashboard
├── Dockerfile             # Container image
├── docker-compose.yml     # Local development
└── render.yaml           # Render.com deployment
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Supabase account (free tier)
- Optional: Slack webhook for notifications

### 1. Database Setup

Create tables in Supabase:

```sql
-- Sites table
CREATE TABLE sites (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    site_name VARCHAR(255) NOT NULL,
    base_url VARCHAR(500) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Test Scenarios table
CREATE TABLE test_scenarios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    site_id UUID REFERENCES sites(id) ON DELETE CASCADE,
    step_name VARCHAR(255) NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    selector VARCHAR(500),
    value TEXT,
    step_order INTEGER NOT NULL,
    is_active BOOLEAN DEFAULT true,
    timeout INTEGER DEFAULT 30000,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Test Results table
CREATE TABLE test_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    site_id UUID REFERENCES sites(id),
    status VARCHAR(50),
    total_steps INTEGER,
    completed_steps INTEGER DEFAULT 0,
    failed_step VARCHAR(255),
    error_message TEXT,
    duration_seconds DECIMAL,
    screenshot_url TEXT,
    executed_at TIMESTAMP DEFAULT NOW()
);

-- Create storage bucket for screenshots
INSERT INTO storage.buckets (id, name, public) 
VALUES ('test-screenshots', 'test-screenshots', true);
```

### 2. Local Development

```bash
# Clone repository
git clone https://github.com/bahadirgun87-dev/smokeapp.git
cd smokeapp

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Configure environment
cp .env.example .env
# Edit .env with your Supabase credentials

# Run API
uvicorn app.main:app --reload --port 8000

# Run Dashboard (in another terminal)
streamlit run dashboard/app.py --server.port 8501
```

### 3. Docker Development

```bash
# Start all services
docker-compose up --build

# API: http://localhost:8000
# Dashboard: http://localhost:8501
# API Docs: http://localhost:8000/docs
```

### 4. Deploy to Render

1. Fork this repository
2. Create Supabase project and get credentials
3. Go to [Render Dashboard](https://render.com)
4. Click "New" → "Blueprint"
5. Connect your repository
6. Set environment variables:
   - `SUPABASE_URL`
   - `SUPABASE_KEY`
   - `SLACK_WEBHOOK_URL` (optional)
7. Deploy!

## 📖 Usage

### Adding a Site

Via API:
```bash
curl -X POST http://localhost:8000/api/sites/ \
  -H "Content-Type: application/json" \
  -d '{
    "site_name": "My Store",
    "base_url": "https://example.com",
    "is_active": true
  }'
```

Via Dashboard:
1. Go to "Sites" page
2. Click "Add New Site"
3. Fill in details and submit

### Creating Test Scenarios

Example: E-commerce checkout flow

```json
[
  {
    "site_id": "your-site-id",
    "step_name": "Navigate to homepage",
    "action_type": "navigate",
    "value": "https://example.com",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Search for product",
    "action_type": "fill",
    "selector": "#search-input",
    "value": "laptop",
    "step_order": 2
  },
  {
    "step_name": "Click search button",
    "action_type": "click",
    "selector": "button[type='submit']",
    "step_order": 3
  },
  {
    "step_name": "Verify results",
    "action_type": "check_text",
    "value": "Search Results",
    "step_order": 4
  },
  {
    "step_name": "Click first product",
    "action_type": "click",
    "selector": ".product-card:first-child",
    "step_order": 5
  },
  {
    "step_name": "Check add to cart button",
    "action_type": "check_element",
    "selector": "#add-to-cart",
    "step_order": 6
  }
]
```

### Running Tests

**Manual (Dashboard):**
1. Go to "Run Test" page
2. Select site
3. Click "Run Test Now"

**Manual (API):**
```bash
curl -X POST http://localhost:8000/api/tests/run/{site_id}
```

**Scheduled (Automatic):**
Set in `.env`:
```env
ENABLE_SCHEDULED_TESTS=true
SCHEDULE_INTERVAL_MINUTES=15
```

## 🎯 Action Types

| Action | Description | Requires Selector | Requires Value |
|--------|-------------|-------------------|----------------|
| `navigate` | Go to URL | ❌ | ✅ (URL) |
| `click` | Click element | ✅ | ❌ |
| `fill` | Fill input field | ✅ | ✅ (text) |
| `wait` | Wait for milliseconds | ❌ | ✅ (ms) |
| `check_text` | Verify text exists | ❌ | ✅ (text) |
| `check_element` | Verify element visible | ✅ | ❌ |
| `screenshot` | Take screenshot | ❌ | ✅ (filename) |

## 🔧 Configuration

### Environment Variables

```env
# Supabase (Required)
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJhbGc...

# Application
ENVIRONMENT=production
LOG_LEVEL=INFO

# Scheduler
ENABLE_SCHEDULED_TESTS=true
SCHEDULE_INTERVAL_MINUTES=15

# Notifications (Optional)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxx

# Security (Optional)
API_TOKEN=your-secret-token
```

## 📊 API Endpoints

### Sites
- `POST /api/sites/` - Create site
- `GET /api/sites/` - List sites
- `GET /api/sites/{id}` - Get site
- `PATCH /api/sites/{id}` - Update site
- `DELETE /api/sites/{id}` - Delete site

### Scenarios
- `POST /api/scenarios/` - Create scenario
- `GET /api/scenarios/site/{site_id}` - List scenarios for site
- `POST /api/scenarios/bulk` - Bulk create scenarios
- `PATCH /api/scenarios/{id}` - Update scenario
- `DELETE /api/scenarios/{id}` - Delete scenario

### Tests
- `POST /api/tests/run/{site_id}` - Run test for site
- `POST /api/tests/run-all` - Run tests for all active sites
- `GET /api/tests/runs` - Get test history
- `GET /api/tests/latest-status` - Get latest status for all sites

### Health
- `GET /health` - Health check

Full API documentation: `http://localhost:8000/docs`

## 🐛 Troubleshooting

**Playwright browser not found:**
```bash
playwright install chromium
playwright install-deps chromium
```

**Database connection error:**
- Verify Supabase credentials in `.env`
- Check if tables are created
- Ensure network connectivity

**Memory issues on Render free tier:**
- Tests run sequentially (not parallel) to save memory
- Consider upgrading to paid tier for high-frequency testing

## 📝 License

MIT License - feel free to use for commercial projects!

## 🤝 Contributing

Contributions welcome! Please open issues or PRs.

## 📧 Support

For questions or issues, please open a GitHub issue.

---

Built with ❤️ for E-commerce Teams
