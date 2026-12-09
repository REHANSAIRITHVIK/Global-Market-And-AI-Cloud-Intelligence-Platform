-- 1. Watchlist & Portfolio Assets Table
CREATE TABLE IF NOT EXISTS watchlist_assets (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE,
    asset_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    target_price NUMERIC(12, 2) NOT NULL,
    current_price NUMERIC(12, 2) NOT NULL,
    change_percent NUMERIC(6, 2) DEFAULT 0.00,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Live Telemetry Logs Table
CREATE TABLE IF NOT EXISTS telemetry_logs (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value NUMERIC(14, 4) NOT NULL,
    status VARCHAR(30) DEFAULT 'OPTIMAL',
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Automated Alert Rules Table
CREATE TABLE IF NOT EXISTS alert_rules (
    id SERIAL PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL,
    condition_text VARCHAR(150) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. AI Reports & Notes Table
CREATE TABLE IF NOT EXISTS ai_notes (
    id SERIAL PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    summary TEXT NOT NULL,
    tag VARCHAR(40) DEFAULT 'INTELLIGENCE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed Initial Data
INSERT INTO watchlist_assets (symbol, asset_name, category, target_price, current_price, change_percent)
VALUES 
    ('GOOGL', 'Alphabet Inc. (Google)', 'AI & Cloud', 215.00, 198.45, 2.34),
    ('NVDA', 'NVIDIA Corporation', 'AI Semiconductors', 165.00, 148.90, 4.12),
    ('MSFT', 'Microsoft Corporation', 'Enterprise AI', 480.00, 452.10, 1.18),
    ('BTC-USD', 'Bitcoin Spot Index', 'Digital Assets', 105000.00, 96420.50, -0.85),
    ('NIFTY50', 'NSE Nifty 50 Index', 'Global Indices', 26000.00, 24890.75, 0.94)
ON CONFLICT (symbol) DO NOTHING;

INSERT INTO alert_rules (rule_name, condition_text, severity, is_active)
VALUES 
    ('Google Trend Surge', 'AI Search Velocity > 85/100', 'HIGH', TRUE),
    ('GPU Cluster Latency', 'Inference Latency > 45ms', 'CRITICAL', TRUE),
    ('GOOGL Breakout Alert', 'Price crosses $200.00 USD', 'MEDIUM', TRUE);

INSERT INTO ai_notes (title, summary, tag)
VALUES 
    ('Q4 AI Infrastructure Surge', 'Global cloud inference demand increased by 34% across Asia-Pacific and North America nodes.', 'CLOUD'),
    ('Search Trend Correlation', 'Real-time Google search spikes for Generative AI agents strongly correlate with semiconductor volume.', 'MARKET');