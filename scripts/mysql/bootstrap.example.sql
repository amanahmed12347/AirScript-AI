-- Replace both example passwords before running as a MySQL administrator.
CREATE DATABASE airscript_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE USER 'airscript_app'@'localhost' IDENTIFIED BY 'REPLACE_WITH_LOCAL_RANDOM_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
  ON airscript_ai.* TO 'airscript_app'@'localhost';

-- Use a dedicated test account for pytest-django's create/drop cycle.
CREATE DATABASE airscript_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE USER 'airscript_test'@'localhost' IDENTIFIED BY 'REPLACE_WITH_TEST_RANDOM_PASSWORD';
GRANT ALL PRIVILEGES ON airscript_test.* TO 'airscript_test'@'localhost';
