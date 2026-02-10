# ERD

```mermaid
erDiagram
    USERS ||--o{ TASKS : creates
    USERS ||--o{ TASKS : assigned

    USERS {
        int id PK
        string username UK
        string full_name
        string hashed_password
    }

    TASKS {
        int id PK
        string title
        text description
        string topic
        enum status
        int created_by FK
        int assigned_to FK
        datetime created_at
        datetime updated_at
    }
```

## Связи

- `tasks.created_by -> users.id` (обязательная связь, кто создал задачу)
- `tasks.assigned_to -> users.id` (опциональная связь, кому назначена задача)
