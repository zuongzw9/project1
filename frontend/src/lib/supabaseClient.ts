import { createClient, SupabaseClient } from '@supabase/supabase-js';

const rawUrl = import.meta.env.VITE_SUPABASE_URL || '';
const rawKey = import.meta.env.VITE_SUPABASE_ANON_KEY || '';

// Check if a real Supabase project is configured
export const isSupabaseConfigured = Boolean(
  rawUrl &&
  rawKey &&
  rawUrl.startsWith('http') &&
  !rawUrl.includes('your-project')
);

// Fallback to a valid dummy URL to prevent createClient from throwing uncaught errors
const validUrl = isSupabaseConfigured ? rawUrl : 'https://placeholder.supabase.co';
const validKey = isSupabaseConfigured ? rawKey : 'placeholder-anon-key-prevent-crash';

export const supabase: SupabaseClient = createClient(validUrl, validKey, {
  auth: {
    persistSession: isSupabaseConfigured,
    autoRefreshToken: isSupabaseConfigured,
  },
});
