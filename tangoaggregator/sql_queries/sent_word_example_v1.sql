select
	appr.word_id,
	appr.sentence_id,
	sent.document_id,
	appr.date_appearance,
--	appr.row_num,
	sent.raw_text,
	row_number() OVER (ORDER BY appr.word_id, appr.sentence_id, sent.document_id) AS serial_id,
	null as "source",
	null as category,
	null as link
from (
	select
		*,
		row_number() OVER (PARTITION BY word_id ORDER BY date_appearance DESC) AS row_num
	from word_appearance t) as appr
left join sentences sent on appr.sentence_id = sent.sentence_id
where row_num <=3
order by appr.word_id;

