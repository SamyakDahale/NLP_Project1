CREATE DATABASE IF NOT EXISTS jnec;
USE jnec;
CREATE TABLE table1 (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sentence TEXT NOT NULL,
    parano INT NOT NULL,
    ParagraphSentenceId INT NOT NULL
);


CREATE TABLE table3 (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lenscore FLOAT
);

CREATE TABLE table4 (
    id INT AUTO_INCREMENT PRIMARY KEY,
    locationscore FLOAT
);


CREATE TABLE table5 (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numscore FLOAT
);

CREATE TABLE IF NOT EXISTS table6 (
    id INT PRIMARY KEY,
    cuescore FLOAT NOT NULL
);

CREATE TABLE IF NOT EXISTS table7 (
    id INT PRIMARY KEY,
    strongscore FLOAT NOT NULL
);

CREATE TABLE IF NOT EXISTS table8 (
    id INT PRIMARY KEY,
    KeyPhraseScore FLOAT
);

CREATE TABLE IF NOT EXISTS table9 (
    id INT PRIMARY KEY,
    TFScore FLOAT
);


CREATE TABLE IF NOT EXISTS table10 (
    id INT PRIMARY KEY,
    TitleSimScore FLOAT
);

CREATE TABLE IF NOT EXISTS table11 (
    id INT PRIMARY KEY,
    weak_score FLOAT NOT NULL
);



// for all 

CREATE TABLE table_allscores (
    id INT PRIMARY KEY,
    sentence TEXT,
    parano INT,
    ParagraphSentenceId INT,
    length_score FLOAT,
    length_is_outlier TINYINT,
    location_score FLOAT,
    number_score FLOAT,
    cue_score FLOAT,
    strong_score FLOAT,
    keyphrase_score FLOAT
);