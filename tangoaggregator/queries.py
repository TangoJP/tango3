wordbase_backend = '''
select
	word_id,
	lemmatized_word as word,
	pos_tag as word_pos,
	null as word_dictionary_link,
	null as word_wikipedia_link
from words
order by word_id;
'''

wordbase_existing = '''
select
	word_id
from single_word_wordbase;
'''


word_num_appr = '''
SELECT
	distinct(base.word_id),
	seven_day.num_appr_7days,
	thirty_day.num_appr_30days,
	one_year.num_appr_1year
FROM word_appearance base
LEFT JOIN 
	(SELECT 
		word_id, 
		count(sentence_id) as num_appr_7days
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '7 days'
	GROUP BY word_id) seven_day
ON base.word_id = seven_day.word_id
LEFT JOIN 
	(SELECT 
		word_id, 
		count(sentence_id) as num_appr_30days
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '30 days'
	GROUP BY word_id) thirty_day
ON base.word_id = thirty_day.word_id
LEFT JOIN 
	(SELECT 
		word_id, 
		count(sentence_id) as num_appr_1year
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '1 year'
	GROUP BY word_id) one_year
ON base.word_id = one_year.word_id
ORDER BY 1;
'''

word_ranking = '''
SELECT
	distinct(base.word_id),
	seven_day.rank_7days,
	thirty_day.rank_30days,
	one_year.rank_1year
FROM word_appearance base
LEFT JOIN 
	(SELECT 
		word_id, 
		row_number() over (ORDER BY count(sentence_id) desc) as rank_7days
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '7 days'
	GROUP BY word_id) seven_day
ON base.word_id = seven_day.word_id
LEFT JOIN 
	(SELECT 
		word_id, 
		row_number() over (ORDER BY count(sentence_id) desc) as rank_30days
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '30 days'
	GROUP BY word_id) thirty_day
ON base.word_id = thirty_day.word_id
LEFT JOIN 
	(SELECT 
		word_id, 
		row_number() over (ORDER BY count(sentence_id) desc) as rank_1year
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '1 year'
	GROUP BY word_id) one_year
ON base.word_id = one_year.word_id
ORDER BY 1;
'''

sent_word_example = '''
select
	row_number() OVER (ORDER BY appr.word_id, appr.sentence_id, sent.document_id) AS serial_id,
	appr.word_id,
	appr.sentence_id,
	sent.document_id,
	appr.date_appearance,
	sent.raw_text as text,
	sent.categories as category,
	sent.source,
	sent.document_url as link
from (
	select
		*,
		row_number() OVER (PARTITION BY word_id ORDER BY date_appearance DESC) AS row_num
	from word_appearance t) as appr
left join (
	select
		s.sentence_id,
		s.raw_text,
		d.document_id,
		d.categories,
		d."source",
		d.document_url
	from sentences s
	left join documents d
	on s.document_id = d.document_id
	) sent 
on appr.sentence_id = sent.sentence_id
where row_num <=3
order by appr.word_id;
'''
# sent_word_example = '''
# SELECT
# 	appr.word_id,
# 	appr.sentence_id,
# 	sent.document_id,
# 	sent.raw_text as text,
#     row_number() OVER (ORDER BY appr.word_id, appr.sentence_id, sent.document_id) AS serial_id,
#     null as "source",
# 	null as category,
# 	null as link
# FROM (
# 	SELECT
# 		*,
# 		row_number() OVER (PARTITION BY word_id ORDER BY date_appearance DESC) AS row_num
# 	FROM word_appearance t) as appr
# LEFT JOIN sentences sent ON appr.sentence_id = sent.sentence_id
# WHERE row_num <=3
# ORDER BY appr.word_id;
# '''



nchunk_num_appr = '''
SELECT
	distinct(base.noun_chunk_id) as nchunk_id,
	seven_day.num_appr_7days,
	thirty_day.num_appr_30days,
	one_year.num_appr_1year
FROM noun_chunk_appearance base
LEFT JOIN 
	(SELECT 
		noun_chunk_id, 
		count(sentence_id) as num_appr_7days
	FROM noun_chunk_appearance
	WHERE date_appearance >= NOW() - interval '7 days'
	GROUP BY noun_chunk_id) seven_day
ON base.noun_chunk_id = seven_day.noun_chunk_id
LEFT JOIN 
	(SELECT 
		noun_chunk_id, 
		count(sentence_id) as num_appr_30days
	FROM noun_chunk_appearance
	WHERE date_appearance >= NOW() - interval '30 days'
	GROUP BY noun_chunk_id) thirty_day
ON base.noun_chunk_id = thirty_day.noun_chunk_id
LEFT JOIN 
	(SELECT 
		noun_chunk_id, 
		count(sentence_id) as num_appr_1year
	FROM noun_chunk_appearance
	WHERE date_appearance >= NOW() - interval '1 year'
	GROUP BY noun_chunk_id) one_year
ON base.noun_chunk_id = one_year.noun_chunk_id
ORDER BY 1;
'''

nchunk_ranking = '''
SELECT
	distinct(base.noun_chunk_id) as nchunk_id,
	seven_day.rank_7days,
	thirty_day.rank_30days,
	one_year.rank_1year
FROM noun_chunk_appearance base
LEFT JOIN 
	(SELECT 
		noun_chunk_id, 
		row_number() over (ORDER BY count(sentence_id) desc) as rank_7days
	FROM noun_chunk_appearance
	WHERE date_appearance >= NOW() - interval '7 days'
	GROUP BY noun_chunk_id) seven_day
ON base.noun_chunk_id = seven_day.noun_chunk_id
LEFT JOIN 
	(SELECT 
		noun_chunk_id, 
		row_number() over (ORDER BY count(sentence_id) desc) as rank_30days
	FROM noun_chunk_appearance
	WHERE date_appearance >= NOW() - interval '30 days'
	GROUP BY noun_chunk_id) thirty_day
ON base.noun_chunk_id = thirty_day.noun_chunk_id
LEFT JOIN 
	(SELECT 
		noun_chunk_id, 
		row_number() over (ORDER BY count(sentence_id) desc) as rank_1year
	FROM noun_chunk_appearance
	WHERE date_appearance >= NOW() - interval '1 year'
	GROUP BY noun_chunk_id) one_year
ON base.noun_chunk_id = one_year.noun_chunk_id
ORDER BY 1;
'''

sent_nchunk_example = '''
select
	appr.noun_chunk_id as nchunk_id,
	appr.sentence_id,
	sent.document_id,
	sent.raw_text as text,
    row_number() OVER (ORDER BY appr.noun_chunk_id, appr.sentence_id, sent.document_id) AS serial_id,
    null as "source",
	null as category,
	null as link
from (
	select
		*,
		row_number() OVER (PARTITION BY noun_chunk_id ORDER BY date_appearance DESC) AS row_num
	from noun_chunk_appearance t) as appr
left join sentences sent on appr.sentence_id = sent.sentence_id
where row_num <=3
order by appr.noun_chunk_id;
'''
