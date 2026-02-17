USE jnec;
select * from sentences;

truncate table sentences;

ALTER TABLE sentences MODIFY COLUMN ParagraphNo VARCHAR(10);
ALTER TABLE sentences MODIFY COLUMN ParagraphSentenceIdx INT;


DROP table table_merged;


CREATE TABLE table_merged AS
SELECT 
    t1.*, 
    t3.lenscore, t3.isoutlier,
    t4.locationscore,
    t5.numscore,
    t6.cuescore,
    t7.strongscore,
    t8.KeyPhraseScore,
    t9.TFScore,
    t10.TitleSimScore,
    t11.weak_score,

    ROUND(
        COALESCE(t3.lenscore, 0) +
        COALESCE(t3.isoutlier, 0) +
        COALESCE(t4.locationscore, 0) +
        COALESCE(t5.numscore, 0) +
        COALESCE(t6.cuescore, 0) +
        COALESCE(t7.strongscore, 0) +
        COALESCE(t8.KeyPhraseScore, 0) +
        COALESCE(t9.TFScore, 0) +
        COALESCE(t10.TitleSimScore, 0) +
        COALESCE(t11.`weak_score`, 0)
    , 3) AS sentence_score
	FROM table1 t1
	LEFT JOIN table2 t2 ON t1.id = t2.id
	LEFT JOIN table3 t3 ON t1.id = t3.id
	LEFT JOIN table4 t4 ON t1.id = t4.id
	LEFT JOIN table5 t5 ON t1.id = t5.id
	LEFT JOIN table6 t6 ON t1.id = t6.id
	LEFT JOIN table7 t7 ON t1.id = t7.id
	LEFT JOIN table8 t8 ON t1.id = t8.id
	LEFT JOIN table9 t9 ON t1.id = t9.id
	LEFT JOIN table10 t10 ON t1.id = t10.id
	LEFT JOIN table11 t11 ON t1.id = t11.id;
