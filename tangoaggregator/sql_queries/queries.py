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