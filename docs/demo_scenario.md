# Demo-сценарий

1. Зарегистрируйте двух пользователей через `POST /auth/register`.
2. Авторизуйтесь первым пользователем через `POST /auth/token`.
3. Создайте 3-5 задач через `POST /tasks` с разными `topic` и `status`.
4. Отфильтруйте задачи через `GET /tasks?status=in_progress`.
5. Измените статус одной задачи через `PATCH /tasks/{task_id}/status`.
6. Получите агрегаты через `GET /analytics/summary`.
7. Скачайте график через `GET /analytics/status-chart`.
