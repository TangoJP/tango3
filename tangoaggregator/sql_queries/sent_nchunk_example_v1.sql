select
	appr.noun_chunk_id,
	appr.sentence_id,
	sent.document_id,
	appr.date_appearance,
	appr.row_num,
	sent.raw_text
from (
	select
		*,
		row_number() OVER (PARTITION BY noun_chunk_id ORDER BY date_appearance DESC) AS row_num
	from noun_chunk_appearance t) as appr
left join sentences sent on appr.sentence_id = sent.sentence_id
where row_num <=3
order by appr.noun_chunk_id, appr.row_num;

