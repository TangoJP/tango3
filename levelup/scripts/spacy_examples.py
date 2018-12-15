import spacy
import pandas

examples = {}

examples['which'] = [
    "This is the book which I borroed.",
    "This is the room in which the class takes place.",
    "The tools which were used for the construction are stored here",
    "It's snowing today, which is crazy.",
    "Which books do you like?",
    "It doesn't matter which plate you choose."
]

examples['that'] = [
    "It is the piano that the pianist played."
    "This is the room that the class will take place in.",
    "That is a pen.",
    "The tools that were used are stored there.",
    "Let's put in the freezer so that this will freeze.",
    "I want that cake!"
]

examples['what'] = [
    'What is happening is amazing.',
    'What happened was crazy.',
    'I don\'t know what it means.',
    'What happened?'
]

examples['when'] = [
    "It was the time when everybody was asleep.",
    "I just went into the room, when the timer rang.",
    "When is the lunch time?"
]

examples['who'] = [
    "He is the man who sold the world.",
    "Who is that person?"
]

examples['whom'] = [
    "He is the man to whom the letter was addressed.",
]

examples['why'] = [
    "This is the reason why I quit.",
    "Why are you still here?"
]

examples['how'] = [
    "This is the way how you are supposed to do it.",
    "How did you do it?"
]


for k, v in examples.items():
    print('='*10, k, '='*10)
    print("Sent# (POS, TAG, DEP):")
    nlp = spacy.load('en')
    doc = nlp(' '.join(v))
    for i, sent in enumerate(doc.sents):
        for token in sent:
            if token.text.lower() == k:
                print("Sent{} ({}, {}, {}): {}".format(
                    i+1, token.pos_, token.tag_, token.dep_, sent)
                )

    print('\n')