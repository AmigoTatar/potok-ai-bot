-- One-time, after the APK is in the store. Then set AI_USER_ID in Node .env
-- to the id of potok_ai. Login as this user should stay unused.

INSERT INTO "User" (email, username, password)
SELECT
    'assistant@potokmessenger.ru',
    'potok_ai',
    '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy'
WHERE NOT EXISTS (
    SELECT 1 FROM "User" WHERE email = 'assistant@potokmessenger.ru'
);

INSERT INTO "Contact" ("userId", "contactId")
SELECT u.id, a.id
FROM "User" u
JOIN "User" a ON a.email = 'assistant@potokmessenger.ru'
WHERE u.id <> a.id
ON CONFLICT ("userId", "contactId") DO NOTHING;
