select
	distinct(base.word_id),
	one_day.rank_1day,
	seven_day.rank_7days,
	thirty_day.rank_30days,
	one_year.rank_1year
from word_appearance base
left join 
	(select 
		word_id, 
		row_number() over (order by count(sentence_id) desc) as rank_1day
	from word_appearance
	where date_appearance >= NOW() - interval '1 day'
	group by word_id) one_day
on base.word_id = one_day.word_id
left join 
	(select 
		word_id, 
		row_number() over (order by count(sentence_id) desc) as rank_7days
	from word_appearance
	where date_appearance >= NOW() - interval '7 days'
	group by word_id) seven_day
on base.word_id = seven_day.word_id
left join 
	(select 
		word_id, 
		row_number() over (order by count(sentence_id) desc) as rank_30days
	from word_appearance
	where date_appearance >= NOW() - interval '30 days'
	group by word_id) thirty_day
on base.word_id = thirty_day.word_id
left join 
	(select 
		word_id, 
		row_number() over (order by count(sentence_id) desc) as rank_1year
	from word_appearance
	where date_appearance >= NOW() - interval '1 year'
	group by word_id) one_year
on base.word_id = one_year.word_id
order by 2;
