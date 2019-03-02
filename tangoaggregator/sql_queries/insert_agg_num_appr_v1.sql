-- this query does not work. May need Python to mediate the interaction between django server and backend server
USE django_test_copy
go

insert into django_test_copy.single_word_word_frequency (word_id, num_appr_7days, num_appr_30days, num_appr_1year)
	select
		distinct(base.word_id),
	--	one_day.num_appr_1day,
		seven_day.num_appr_7days,
		thirty_day.num_appr_30days,
		one_year.num_appr_1year
	from word_appearance base
	--left join 
	--	(select 
	--		word_id, 
	--		count(sentence_id) as num_appr_1day
	--	from word_appearance
	--	where date_appearance >= NOW() - interval '1 day'
	--	group by word_id) one_day
	--on base.word_id = one_day.word_id
	left join 
		(select 
			word_id, 
			count(sentence_id) as num_appr_7days
		from word_appearance
		where date_appearance >= NOW() - interval '7 days'
		group by word_id) seven_day
	on base.word_id = seven_day.word_id
	left join 
		(select 
			word_id, 
			count(sentence_id) as num_appr_30days
		from word_appearance
		where date_appearance >= NOW() - interval '30 days'
		group by word_id) thirty_day
	on base.word_id = thirty_day.word_id
	left join 
		(select 
			word_id, 
			count(sentence_id) as num_appr_1year
		from word_appearance
		where date_appearance >= NOW() - interval '1 year'
		group by word_id) one_year
	on base.word_id = one_year.word_id
--order by 1;
