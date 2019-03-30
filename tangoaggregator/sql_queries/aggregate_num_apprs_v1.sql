select 
--	*
	word_id, 
	count(sentence_id) as num_appr
from word_appearance
where date_appearance >= NOW() - interval '7 days'
group by word_id
order by 2 desc;
--order by date_appearance desc;

select 
--	*
	noun_chunk_id, 
	count(sentence_id) as num_appr
from noun_chunk_appearance
where date_appearance >= NOW() - interval '7 days'
group by noun_chunk_id
order by 2 desc;
--order by date_appearance desc;