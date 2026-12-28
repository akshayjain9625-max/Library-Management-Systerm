CREATE DATABASE IF NOT EXISTS library;
USE library;

CREATE TABLE members (
    member_id INT PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    grade     VARCHAR(20),
    section   VARCHAR(20),
    rollno    VARCHAR(20)
) ENGINE=InnoDB;

CREATE TABLE books (
    book_id          INT PRIMARY KEY,
    title            VARCHAR(200) NOT NULL,
    author           VARCHAR(100),
    category         VARCHAR(100),
    total_copies     INT NOT NULL,
    available_copies INT NOT NULL
) ENGINE=InnoDB;

CREATE TABLE issues (
    issue_id    INT PRIMARY KEY,
    book_id     INT NOT NULL,
    member_id   INT NOT NULL,
    issue_date  DATE NOT NULL,
    due_date    DATE NOT NULL,
    return_date DATE NULL,
    fine        INT DEFAULT 0,
    FOREIGN KEY (book_id)   REFERENCES books(book_id),
    FOREIGN KEY (member_id) REFERENCES members(member_id)
) ENGINE=InnoDB;