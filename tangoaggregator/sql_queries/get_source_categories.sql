select
	s.sentence_id,
	d.document_id,
	d.categories,
	d."source"
from sentences s
left join documents d
on s.document_id = d.document_id
order by sentence_id;
