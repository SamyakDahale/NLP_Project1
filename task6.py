#Cue Phrase scores  2.5
import pymysql as mysql

# 1. Cue Phrase Dictionary
cue_phrases = {
    "adding_accumulation": [
        "and", "also", "in addition", "additionally", "furthermore", "moreover",
        "besides", "as well as", "further", "plus", "in fact", "not only",
        "on top of that", "what is more", "equally important", "likewise",
        "similarly", "too", "together with", "coupled with", "next", "then",
        "a second point", "in the same way", "another", "another thing",
        "to say nothing of", "equally", "by the same token", "what's more",
        "supplemental", "the addition of", "along with", "including the following",
        "not to mention", "plus more", "conjointly", "in conjunction with",
        "not simply", "and also", "as a matter of fact", "to boot", "besides this",
        "beyond this", "in like fashion", "concurringly", "accompanying",
        "extra", "added to", "simultaneously", "both...and", "neither...nor",
        "simultaneously", "jointly", "to this end", "with the addition of",
        "alongside", "in sequence", "subsequently", "thereafter", "following that",
        "in turn", "to continue", "and then", "after that"
    ],
    "contrasting_opposition": [
        "however", "nevertheless", "nonetheless", "on the other hand",
        "in contrast", "but", "yet", "still", "even so", "alternatively",
        "instead", "on the contrary", "though", "whereas", "despite this",
        "unlike", "conversely", "diametrically opposed", "opposing", "while",
        "notwithstanding", "in opposition", "different from", "otherwise",
        "contrasted with", "differing", "far from", "even though", "in spite of",
        "different to", "although", "regardless of", "at the same time",
        "alternately", "in opposition to", "against", "oppositely", "rather",
        "in place of", "in lieu of", "as opposed to", "notwithstanding that",
        "be that as it may", "even under these circumstances", "per contra",
        "against this", "in rebuttal", "in defiance of", "disagreeing with",
        "the reverse is true", "the opposite is true", "just the opposite",
        "on the flip side", "in a different light", "in another perspective",
        "in a contradictory manner", "on the other side", "despite the fact that"
    ],
    "examples_illustration": [
        "for example", "for instance", "such as", "including",
        "to illustrate", "like", "in particular", "especially",
        "specifically", "as an illustration", "an example of this is",
        "to demonstrate", "in this case", "proved by", "shown by",
        "think of", "witness", "namely", "e.g.", "i.e.", "particularly",
        "notably", "characteristically", "represented by", "take the case of",
        "for one thing", "to show what I mean", "as demonstrated by",
        "by way of illustration", "exemplified by", "to clarify the point",
        "to give an example", "consider the following", "let's consider",
        "as evident in", "as shown", "as follows", "that is to say",
        "a case in point", "one notable example is", "to be precise",
        "in detail", "in essence", "in simple terms", "to elaborate",
        "in other words", "to rephrase", "for elucidation"
    ],
    "cause_effect_result": [
        "therefore", "thus", "hence", "consequently", "as a result",
        "so", "because", "due to", "owing to", "for this reason",
        "accordingly", "in consequence", "that is why", "since", "as",
        "results in", "is caused by", "leads to", "resulting in",
        "thereupon", "for", "given that", "thereby", "forthwith",
        "is the reason for", "is contingent upon", "stems from",
        "brings about", "produces", "causes", "ultimately resulting in",
        "flowing from", "if...then", "in order that", "so that",
        "consequently", "ergo", "necessarily", "on account of",
        "forasmuch as", "in view of", "when", "whenever", "wherefore",
        "the effect is", "the outcome is", "it follows that",
        "as a consequence", "is why", "the main reason is", "the implication is",
        "the upshot is", "a necessary result"
    ],
    "time_sequence": [
        "first", "second", "third", "next", "then", "finally",
        "before", "after", "meanwhile", "subsequently", "eventually",
        "at the same time", "simultaneously", "earlier", "later",
        "initially", "prior to", "ultimately", "formerly", "presently",
        "forthwith", "immediately", "previously", "concurrently",
        "following", "preceding", "until", "now", "soon", "afterward",
        "in the future", "from now on", "henceforth", "when", "as",
        "during", "as soon as", "at length", "in the beginning",
        "until now", "up to the present time", "subsequent to",
        "in the interim", "thereafter", "in due time", "at once",
        "presently", "momentarily", "since", "afterward", "presently",
        "upon", "when suddenly", "a moment later", "in the past",
        "currently", "at this time", "since then", "once", "beforehand",
        "as soon as possible", "not long after", "in a short while"
    ],
    "summary_conclusion": [
        "in conclusion", "to conclude", "to summarize", "in summary",
        "overall", "all in all", "on the whole", "finally",
        "in short", "to sum up", "ultimately", "briefly", "in brief",
        "in essence", "to recap", "to recapitulate", "in a nutshell",
        "therefore", "thus", "hence", "by and large",
        "taking everything into account", "as a result", "as has been noted",
        "considering all this", "lastly", "to review", "given these points",
        "putting it briefly", "after all", "in total", "in sum",
        "to wrap up", "in final analysis", "all things considered",
        "as stated", "it is clear that", "it is apparent that", "in fine",
        "the long and short of it is", "we can conclude that", "in retrospect",
        "to finalize", "at the end of the day", "the bottom line is",
        "the main point is", "in view of this"
    ],
    "emphasis_clarification": [
        "indeed", "in fact", "clearly", "obviously", "certainly",
        "importantly", "notably", "undoubtedly", "significantly",
        "specifically", "that is", "in other words", "in essence",
        "to be precise", "to clarify", "as a matter of fact",
        "above all", "truly", "primarily", "especially", "to repeat",
        "without a doubt", "definitely", "essentially", "in simple terms",
        "chiefly", "mostly", "absolutely", "particularly", "assuredly",
        "crucially", "naturally", "plainly", "strikingly", "to emphasize",
        "to detail", "what's important is", "put another way",
        "by all means", "I mean", "to put it differently", "to reiterate",
        "by far", "even more", "for emphasis", "as I said", "the key is",
        "the point is", "most important", "I should say", "without reservation",
        "it must be stressed that", "it is worth noting that"
    ],
    "comparison_similarity": [
        "similarly", "likewise", "in the same way", "just as", "equally",
        "comparable to", "like", "correspondingly", "as with",
        "in like manner", "analogously", "parallel to", "equal to",
        "to the same extent", "much like", "mirroring", "resembling",
        "near", "alike", "on par with", "relative to", "similar to",
        "consistent with", "not unlike", "as though", "by analogy",
        "both...and", "just as...so too", "in an analogous manner",
        "by comparison", "in the manner of", "along the same lines",
        "the same holds true for", "in identical fashion", "is the same as",
        "is similar to", "equitable to", "in a corresponding way"
    ],
    "concession": [
        "admittedly", "even though", "granted", "of course",
        "while it is true that", "though", "although", "it must be granted",
        "to be sure", "despite the fact that", "naturally",
        "I concede that", "even if", "notwithstanding", "I accept that",
        "I agree that", "granted that", "certainly", "undoubtedly",
        "conceding that", "for all that", "in spite of", "albeit",
        "needless to say", "it is true that", "surely", "without question",
        "while recognizing", "allowing for", "it is important to note",
        "we must acknowledge that", "to accept this point"
    ],
    "general_transition_referencing": [
        "regarding", "concerning", "with respect to", "in reference to",
        "in relation to", "as for", "turning now to", "as to",
        "with regard to", "on the subject of", "in terms of",
        "pertaining to", "related to", "about", "concerning the matter of",
        "in this connection", "focusing on", "to digress", "to reiterate",
        "incidentally", "by the way", "to return to the topic",
        "speaking of", "moving on", "on another note", "with reference to",
        "in respect of", "concerning the topic of", "in light of",
        "coming back to", "to get back to the point", "while on the topic",
        "on that note", "for your information", "let me explain"
    ],
    "location_space": [
        "here", "there", "over there", "where", "beyond", "nearby",
        "next to", "opposite", "adjacent to", "in the front", "in the back",
        "in the background", "in the foreground", "in the distance",
        "far away", "elsewhere", "to the right", "to the left",
        "inside", "outside", "close by", "above", "below", "on top",
        "underneath", "surrounding", "at the top", "at the bottom",
        "in the middle", "to the side", "over here", "yonder",
        "within", "without", "hither", "thither", "across", "along",
        "around", "amidst", "between", "among", "in front of", "behind",
        "beyond this point", "further down", "upward", "downward"
    ]
}


# Flatten cue phrase list
flat_cue_phrases = [p.lower() for group in cue_phrases.values() for p in group]
TOTAL_CUE_PHRASES = len(flat_cue_phrases)


def compute_cue_count(sentence):
    s = sentence.lower()
    count = 0

    for phrase in flat_cue_phrases:
        if phrase in s:
            count += 1

    return count

conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

truncate_sql = "TRUNCATE TABLE table6"
cur.execute(truncate_sql)

# Fetch all sentences from table1
cur.execute("SELECT id, sentence FROM table1 ORDER BY id ASC")
rows = cur.fetchall()

insert_sql = "INSERT INTO table6 (id, cuescore) VALUES (%s, %s)"
count =0
for row in rows:
    sid, sentence = row
    cue_count = compute_cue_count(sentence)

    cuescore = cue_count / TOTAL_CUE_PHRASES

    cur.execute(insert_sql, (sid, round(cuescore,4)))
    count +=1

conn.commit()
cur.close()
conn.close()

print(f"Finished inserting {count} Cue Scores into table6.")


