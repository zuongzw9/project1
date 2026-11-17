-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Profiles Table (Triggered by Supabase Auth)
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT,
    display_name TEXT,
    avatar_url TEXT,
    is_vip BOOLEAN DEFAULT false,
    is_admin BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Trigger for auto-creating profile when a user signs up
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email, display_name, avatar_url)
    VALUES (
        NEW.id,
        NEW.email,
        COALESCE(NEW.raw_user_meta_data->>'full_name', NEW.raw_user_meta_data->>'name', NEW.email),
        NEW.raw_user_meta_data->>'avatar_url'
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- 2. Wiki: Groups & Teams
CREATE TABLE IF NOT EXISTS public.wiki_groups (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE, -- SNH48, GNZ48, BEJ48, CKG48, CGT48
    city TEXT,
    debut_year INT
);

CREATE TABLE IF NOT EXISTS public.wiki_teams (
    id SERIAL PRIMARY KEY,
    group_id INT REFERENCES public.wiki_groups(id) ON DELETE CASCADE,
    name TEXT NOT NULL, -- Team SII, Team NII, etc.
    color_code TEXT
);

CREATE TABLE IF NOT EXISTS public.wiki_members (
    id SERIAL PRIMARY KEY,
    pocket48_member_id BIGINT UNIQUE,
    name_cn TEXT NOT NULL,
    name_vi TEXT,
    romaji TEXT,
    team_id INT REFERENCES public.wiki_teams(id),
    status TEXT DEFAULT 'active', -- active, graduated, hiatus
    birthdate DATE,
    avatar_url TEXT
);

-- 3. Alias Dictionary for Mentions OSINT
CREATE TABLE IF NOT EXISTS public.alias_dictionary (
    id SERIAL PRIMARY KEY,
    member_id INT REFERENCES public.wiki_members(id) ON DELETE CASCADE,
    alias TEXT NOT NULL,
    source TEXT DEFAULT 'fan_slang'
);

-- 4. Streams & VODs Archive
CREATE TABLE IF NOT EXISTS public.live_streams (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pocket48_live_id TEXT UNIQUE,
    member_id INT REFERENCES public.wiki_members(id),
    title TEXT,
    start_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    is_deleted_on_pocket BOOLEAN DEFAULT false,
    storage_vod_path TEXT,
    is_vip_only BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Row Level Security (RLS)
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.live_streams ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Public profiles are readable by everyone"
    ON public.profiles FOR SELECT USING (true);

CREATE POLICY "Users can update their own profile"
    ON public.profiles FOR UPDATE USING (auth.uid() = id);

-- Streams RLS: VIP or Admin can view VIP streams, non-VIP can only view free streams
CREATE POLICY "Public streams viewable by all authenticated users"
    ON public.live_streams FOR SELECT
    USING (
        NOT is_vip_only
        OR EXISTS (
            SELECT 1 FROM public.profiles
            WHERE profiles.id = auth.uid() AND (profiles.is_vip = true OR profiles.is_admin = true)
        )
    );

