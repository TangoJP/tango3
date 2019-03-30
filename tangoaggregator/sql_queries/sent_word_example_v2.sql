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