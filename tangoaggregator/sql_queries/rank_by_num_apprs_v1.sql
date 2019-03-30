select 
	word_id, 
	count(sentence_id) as num_appr,
	row_number() over (order by count(sentence_id) desc) as rank_
from word_appearance
where date_appearance >= NOW() - interval '7 days'
group by word_id
order by 2 desc;

select 
	noun_chunk_id, 
	count(sentence_id) as num_appr,
	row_number() over (order by count(sentence_id) desc) as rank_
from noun_chunk_appearance
where date_appearance >= NOW() - interval '7 days'
group by noun_chunk_id
order by 2 desc;