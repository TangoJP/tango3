select
	word_id,
	lemmatized_word as word,
	pos_tag as word_pos,
	null as word_dictionary_link,
	null as word_wikipedia_link
from words
order by word_id;
