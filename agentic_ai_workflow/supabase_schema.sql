-- Supabase schema for Agentic AI Workflow

-- Create memory_records table
CREATE TABLE IF NOT EXISTS memory_records (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    memory_type VARCHAR(50) NOT NULL,
    content JSONB NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_memory_user_id ON memory_records(user_id);
CREATE INDEX idx_memory_session_id ON memory_records(session_id);
CREATE INDEX idx_memory_type ON memory_records(memory_type);
CREATE INDEX idx_memory_created_at ON memory_records(created_at DESC);

-- Create user_data table (example)
CREATE TABLE IF NOT EXISTS user_data (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    data_type VARCHAR(100),
    data_content JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for user_data
CREATE INDEX idx_user_data_user_id ON user_data(user_id);

-- Create RLS policies (adjust based on your authentication setup)
ALTER TABLE memory_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_data ENABLE ROW LEVEL SECURITY;

-- Example RLS policy (adjust based on your needs)
CREATE POLICY "Users can view their own memory records" ON memory_records
    FOR SELECT USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own memory records" ON memory_records
    FOR INSERT WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can view their own data" ON user_data
    FOR SELECT USING (auth.uid()::text = user_id);