-- Smoke Test Automation - Database Schema
-- Platform: Supabase (PostgreSQL)
-- Execute this in your Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- TABLES
-- ============================================

-- Sites Table
CREATE TABLE IF NOT EXISTS sites (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    site_name VARCHAR(255) NOT NULL,
    base_url VARCHAR(500) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Test Scenarios Table
CREATE TABLE IF NOT EXISTS test_scenarios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    site_id UUID NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
    step_name VARCHAR(255) NOT NULL,
    action_type VARCHAR(50) NOT NULL CHECK (action_type IN (
        'navigate', 'click', 'fill', 'wait', 
        'check_text', 'check_element', 'screenshot'
    )),
    selector VARCHAR(500),
    value TEXT,
    step_order INTEGER NOT NULL CHECK (step_order > 0),
    is_active BOOLEAN DEFAULT true,
    timeout INTEGER DEFAULT 30000 CHECK (timeout >= 1000 AND timeout <= 120000),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Test Runs Table
CREATE TABLE IF NOT EXISTS test_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    site_id UUID NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
    status VARCHAR(50) NOT NULL CHECK (status IN ('success', 'failed', 'partial', 'running')),
    total_steps INTEGER NOT NULL DEFAULT 0,
    completed_steps INTEGER NOT NULL DEFAULT 0,
    failed_step VARCHAR(255),
    error_message TEXT,
    duration_seconds DECIMAL(10, 3),
    screenshot_url TEXT,
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================
-- INDEXES
-- ============================================

-- Sites indexes
CREATE INDEX IF NOT EXISTS idx_sites_is_active ON sites(is_active);
CREATE INDEX IF NOT EXISTS idx_sites_created_at ON sites(created_at DESC);

-- Test Scenarios indexes
CREATE INDEX IF NOT EXISTS idx_scenarios_site_id ON test_scenarios(site_id);
CREATE INDEX IF NOT EXISTS idx_scenarios_site_active ON test_scenarios(site_id, is_active);
CREATE INDEX IF NOT EXISTS idx_scenarios_step_order ON test_scenarios(site_id, step_order);

-- Test Runs indexes
CREATE INDEX IF NOT EXISTS idx_runs_site_id ON test_runs(site_id);
CREATE INDEX IF NOT EXISTS idx_runs_executed_at ON test_runs(executed_at DESC);
CREATE INDEX IF NOT EXISTS idx_runs_status ON test_runs(status);
CREATE INDEX IF NOT EXISTS idx_runs_site_date ON test_runs(site_id, executed_at DESC);

-- ============================================
-- TRIGGERS (Auto-update timestamps)
-- ============================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for sites table
DROP TRIGGER IF EXISTS update_sites_updated_at ON sites;
CREATE TRIGGER update_sites_updated_at
    BEFORE UPDATE ON sites
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for test_scenarios table
DROP TRIGGER IF EXISTS update_scenarios_updated_at ON test_scenarios;
CREATE TRIGGER update_scenarios_updated_at
    BEFORE UPDATE ON test_scenarios
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- ROW LEVEL SECURITY (Optional - for multi-tenancy)
-- ============================================

-- Enable RLS
ALTER TABLE sites ENABLE ROW LEVEL SECURITY;
ALTER TABLE test_scenarios ENABLE ROW LEVEL SECURITY;
ALTER TABLE test_runs ENABLE ROW LEVEL SECURITY;

-- Public access policy (modify as needed for your security requirements)
CREATE POLICY "Public access to sites" ON sites
    FOR ALL USING (true);

CREATE POLICY "Public access to scenarios" ON test_scenarios
    FOR ALL USING (true);

CREATE POLICY "Public access to test_runs" ON test_runs
    FOR ALL USING (true);

-- ============================================
-- STORAGE BUCKET FOR SCREENSHOTS
-- ============================================

-- Create storage bucket (run this in Supabase SQL Editor)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
    'test-screenshots',
    'test-screenshots',
    true,
    5242880, -- 5MB limit
    ARRAY['image/png', 'image/jpeg']
)
ON CONFLICT (id) DO NOTHING;

-- Storage policy for public read
CREATE POLICY "Public read access" ON storage.objects
    FOR SELECT USING (bucket_id = 'test-screenshots');

-- Storage policy for authenticated upload
CREATE POLICY "Authenticated upload access" ON storage.objects
    FOR INSERT WITH CHECK (bucket_id = 'test-screenshots');

-- ============================================
-- SAMPLE DATA (Optional)
-- ============================================

-- Insert sample site
INSERT INTO sites (site_name, base_url, is_active)
VALUES ('Demo E-commerce', 'https://demo.example.com', true)
ON CONFLICT DO NOTHING;

-- Insert sample scenarios (update site_id with actual UUID)
-- Get site_id first: SELECT id FROM sites WHERE site_name = 'Demo E-commerce';

-- Example scenarios for an e-commerce checkout flow:
/*
INSERT INTO test_scenarios (site_id, step_name, action_type, selector, value, step_order, timeout)
VALUES 
    ('YOUR-SITE-ID-HERE', 'Navigate to homepage', 'navigate', NULL, 'https://demo.example.com', 1, 30000),
    ('YOUR-SITE-ID-HERE', 'Search for laptop', 'fill', '#search-input', 'laptop', 2, 30000),
    ('YOUR-SITE-ID-HERE', 'Click search button', 'click', 'button[type="submit"]', NULL, 3, 30000),
    ('YOUR-SITE-ID-HERE', 'Wait for results', 'wait', NULL, '2000', 4, 30000),
    ('YOUR-SITE-ID-HERE', 'Verify results text', 'check_text', NULL, 'Search Results', 5, 30000),
    ('YOUR-SITE-ID-HERE', 'Click first product', 'click', '.product-card:first-child a', NULL, 6, 30000),
    ('YOUR-SITE-ID-HERE', 'Check add to cart button', 'check_element', '#add-to-cart', NULL, 7, 30000);
*/

-- ============================================
-- USEFUL QUERIES
-- ============================================

-- Get all sites with scenario count
/*
SELECT 
    s.id,
    s.site_name,
    s.base_url,
    s.is_active,
    COUNT(ts.id) as scenario_count
FROM sites s
LEFT JOIN test_scenarios ts ON s.id = ts.site_id AND ts.is_active = true
GROUP BY s.id, s.site_name, s.base_url, s.is_active
ORDER BY s.created_at DESC;
*/

-- Get latest test results for all sites
/*
SELECT DISTINCT ON (site_id)
    s.site_name,
    tr.status,
    tr.completed_steps,
    tr.total_steps,
    tr.duration_seconds,
    tr.executed_at,
    tr.error_message
FROM test_runs tr
JOIN sites s ON tr.site_id = s.id
ORDER BY site_id, executed_at DESC;
*/

-- Get failure rate by site (last 30 days)
/*
SELECT 
    s.site_name,
    COUNT(*) as total_runs,
    SUM(CASE WHEN tr.status = 'success' THEN 1 ELSE 0 END) as successful_runs,
    SUM(CASE WHEN tr.status = 'failed' THEN 1 ELSE 0 END) as failed_runs,
    ROUND(
        (SUM(CASE WHEN tr.status = 'failed' THEN 1 ELSE 0 END)::numeric / COUNT(*)::numeric) * 100, 
        2
    ) as failure_rate_percent
FROM test_runs tr
JOIN sites s ON tr.site_id = s.id
WHERE tr.executed_at >= NOW() - INTERVAL '30 days'
GROUP BY s.site_name
ORDER BY failure_rate_percent DESC;
*/

-- ============================================
-- CLEANUP QUERIES (Use with caution)
-- ============================================

-- Delete old test runs (keep last 90 days)
/*
DELETE FROM test_runs 
WHERE executed_at < NOW() - INTERVAL '90 days';
*/

-- Delete inactive scenarios older than 30 days
/*
DELETE FROM test_scenarios 
WHERE is_active = false 
AND created_at < NOW() - INTERVAL '30 days';
*/

-- ============================================
-- SCHEMA COMPLETE
-- ============================================
-- Run this entire file in Supabase SQL Editor to set up your database
-- Remember to replace 'YOUR-SITE-ID-HERE' in sample data with actual UUIDs
