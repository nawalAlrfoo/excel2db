CREATE TABLE `students` (
    `student_id` INTEGER NOT NULL,
    `الاسم` VARCHAR(50),
    `email` VARCHAR(50),
    PRIMARY KEY (`student_id`)
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE `courses` (
    `id` INTEGER NOT NULL,
    `course_name` VARCHAR(50) NOT NULL,
    `group` VARCHAR(50) NOT NULL,
    PRIMARY KEY (`id`)
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE `student_courses` (
    `student_id` INTEGER NOT NULL,
    `course_id` INTEGER NOT NULL,
    `grade` DECIMAL(10, 2),
    PRIMARY KEY (`student_id`, `course_id`),
    FOREIGN KEY (`student_id`) REFERENCES `students`(`student_id`),
    FOREIGN KEY (`course_id`) REFERENCES `courses`(`id`)
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE `order` (
    `id` INTEGER NOT NULL,
    `student_id` INTEGER,
    `total` DECIMAL(10, 2) NOT NULL,
    `date` DATE NOT NULL,
    PRIMARY KEY (`id`),
    FOREIGN KEY (`student_id`) REFERENCES `students`(`student_id`)
) DEFAULT CHARSET=utf8mb4;

INSERT INTO `students` (`student_id`, `الاسم`, `email`) VALUES
    (1, 'نوال', 'a@x.com'),
    (2, 'Sara O''Neil', NULL),
    (3, 'عمر', 'c@x.com'),
    (4, 'Lina', 'd@x.com'),
    (5, NULL, 'e@x.com');

INSERT INTO `courses` (`id`, `course_name`, `group`) VALUES
    (10, 'Python', 'A'),
    (20, 'Databases', 'B'),
    (30, 'Networks', 'A');

INSERT INTO `student_courses` (`student_id`, `course_id`, `grade`) VALUES
    (1, 10, 90.0),
    (1, 20, 85.5),
    (2, 10, 77.0),
    (3, 20, NULL),
    (3, 30, 88.0),
    (4, 30, 92.0);

INSERT INTO `order` (`id`, `student_id`, `total`, `date`) VALUES
    (1, 1, 5.0, '2026-01-11'),
    (2, NULL, 7.5, '2026-02-11'),
    (3, 3, 3.0, '2026-03-11'),
    (4, 2, 4.0, '2026-04-11');
