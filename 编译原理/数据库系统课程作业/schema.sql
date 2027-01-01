CREATE TABLE IF NOT EXISTS department (
    department_id VARCHAR(10) PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS student (
    student_id VARCHAR(20) PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    birth_date DATE NOT NULL,
    id_card VARCHAR(30) NOT NULL UNIQUE,
    address VARCHAR(255) NOT NULL,
    department_id VARCHAR(10) NOT NULL,
    balance DECIMAL(14, 2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
    FOREIGN KEY (department_id) REFERENCES department(department_id)
);

CREATE TABLE IF NOT EXISTS course (
    course_id VARCHAR(20) PRIMARY KEY,
    course_name VARCHAR(100) NOT NULL,
    department_id VARCHAR(10) NOT NULL,
    credits DECIMAL(3, 1) NOT NULL CHECK (credits > 0),
    FOREIGN KEY (department_id) REFERENCES department(department_id)
);

CREATE TABLE IF NOT EXISTS enrollment (
    student_id VARCHAR(20) NOT NULL,
    course_id VARCHAR(20) NOT NULL,
    score DECIMAL(5, 2) CHECK (score BETWEEN 0 AND 100),
    enrolled_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id),
    FOREIGN KEY (course_id) REFERENCES course(course_id)
);

CREATE TABLE IF NOT EXISTS friendship (
    student_id_low VARCHAR(20) NOT NULL,
    student_id_high VARCHAR(20) NOT NULL,
    friends_since TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id_low, student_id_high),
    CHECK (student_id_low < student_id_high),
    FOREIGN KEY (student_id_low) REFERENCES student(student_id),
    FOREIGN KEY (student_id_high) REFERENCES student(student_id)
);

CREATE TABLE IF NOT EXISTS message (
    message_id BIGINT PRIMARY KEY,
    sender_id VARCHAR(20) NOT NULL,
    receiver_id VARCHAR(20) NOT NULL,
    content VARCHAR(2000) NOT NULL,
    sent_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (sender_id <> receiver_id),
    FOREIGN KEY (sender_id) REFERENCES student(student_id),
    FOREIGN KEY (receiver_id) REFERENCES student(student_id)
);

CREATE TABLE IF NOT EXISTS transfer (
    transfer_id BIGINT PRIMARY KEY,
    sender_id VARCHAR(20) NOT NULL,
    receiver_id VARCHAR(20) NOT NULL,
    amount DECIMAL(14, 2) NOT NULL CHECK (amount > 0),
    transferred_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    remark VARCHAR(255),
    CHECK (sender_id <> receiver_id),
    FOREIGN KEY (sender_id) REFERENCES student(student_id),
    FOREIGN KEY (receiver_id) REFERENCES student(student_id)
);

CREATE TABLE IF NOT EXISTS login_log (
    login_id BIGINT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    login_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student(student_id)
);

