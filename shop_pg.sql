CREATE TABLE "customers" (
    "id" INTEGER NOT NULL,
    "name" VARCHAR(50) NOT NULL,
    "city" VARCHAR(50) NOT NULL,
    PRIMARY KEY ("id")
);

CREATE TABLE "products" (
    "id" INTEGER NOT NULL,
    "title" VARCHAR(50) NOT NULL,
    "price" DECIMAL(10, 2) NOT NULL,
    PRIMARY KEY ("id")
);

CREATE TABLE "orders" (
    "id" INTEGER NOT NULL,
    "customer_id" INTEGER NOT NULL,
    "product_id" INTEGER NOT NULL,
    "date" DATE NOT NULL,
    PRIMARY KEY ("id"),
    FOREIGN KEY ("customer_id") REFERENCES "customers"("id"),
    FOREIGN KEY ("product_id") REFERENCES "products"("id")
);

INSERT INTO "customers" ("id", "name", "city") VALUES
    (1, 'Ahmad', 'Amman'),
    (2, 'Sara', 'Tafila'),
    (3, 'Omar', 'Irbid'),
    (4, 'Lina', 'Amman'),
    (5, 'Yousef', 'Zarqa'),
    (6, 'Huda', 'Tafila');

INSERT INTO "products" ("id", "title", "price") VALUES
    (101, 'Notebook', 2.5),
    (102, 'Pen', 0.5),
    (103, 'Bag', 15.0),
    (104, 'Calculator', 12.0),
    (105, 'USB Drive', 7.75);

INSERT INTO "orders" ("id", "customer_id", "product_id", "date") VALUES
    (1001, 1, 101, '2026-11-01'),
    (1002, 2, 102, '2026-11-02'),
    (1003, 1, 103, '2026-11-03'),
    (1004, 3, 101, '2026-11-05'),
    (1005, 4, 104, '2026-11-06'),
    (1006, 2, 105, '2026-11-08'),
    (1007, 1, 102, '2026-11-10'),
    (1008, 5, 103, '2026-11-12'),
    (1009, 6, 101, '2026-11-15'),
    (1010, 3, 104, '2026-11-20');
