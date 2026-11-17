-- Sample Seed Data for SNH48 Group

-- 1. Groups
INSERT INTO public.wiki_groups (name, city, debut_year) VALUES
('SNH48', 'Shanghai', 2012),
('GNZ48', 'Guangzhou', 2016),
('BEJ48', 'Beijing', 2016),
('CKG48', 'Chongqing', 2017),
('CGT48', 'Chengdu', 2023)
ON CONFLICT (name) DO NOTHING;

-- 2. Teams (SNH48)
INSERT INTO public.wiki_teams (group_id, name, color_code)
SELECT id, 'Team SII', '#009fe8' FROM public.wiki_groups WHERE name = 'SNH48';

INSERT INTO public.wiki_teams (group_id, name, color_code)
SELECT id, 'Team NII', '#ae1987' FROM public.wiki_groups WHERE name = 'SNH48';

INSERT INTO public.wiki_teams (group_id, name, color_code)
SELECT id, 'Team HII', '#f39800' FROM public.wiki_groups WHERE name = 'SNH48';

INSERT INTO public.wiki_teams (group_id, name, color_code)
SELECT id, 'Team X', '#b2cb00' FROM public.wiki_groups WHERE name = 'SNH48';

-- 3. Sample Member
INSERT INTO public.wiki_members (pocket48_member_id, name_cn, name_vi, romaji, team_id, status)
SELECT 677838, '宋昕冉', 'Tống Hân Nhiễm', 'Song XinRan', id, 'active'
FROM public.wiki_teams WHERE name = 'Team X' LIMIT 1;

-- 4. Alias Dictionary
INSERT INTO public.alias_dictionary (member_id, alias, source)
SELECT id, 'RanRan', 'fan_slang' FROM public.wiki_members WHERE name_cn = '宋昕冉';

INSERT INTO public.alias_dictionary (member_id, alias, source)
SELECT id, 'Nhiễm Nhiễm', 'viet_trans' FROM public.wiki_members WHERE name_cn = '宋昕冉';

