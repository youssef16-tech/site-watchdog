# Site Watchdog

Checks a website every minute, saves each result, and shows if it is up or down.

## Incident diary

### 1. The checker crashed at start

- **What broke:** the checker exited with code 1 right after starting.
- **How I noticed:** `docker compose ps -a` showed `Exited (1)`. Plain `ps` hides stopped containers.
- **Why:** a typo, `kimport` instead of `import`.
- **How I fixed it:** `docker compose logs checker` showed the error. I fixed the typo and rebuilt.
- **What I learned:** a successful Docker build doesn't guarantee the application will start. I need to check container exit codes and logs to identify runtime errors.

### 2. Stopping the checker took 10 seconds

- **What broke:** `docker compose stop checker` took 10.2 seconds, then Docker killed it.
- **Why:** Python was PID 1. Linux treats signals differently for PID 1, and Python wasn't handling SIGTERM properly.
- **How I fixed it:** `init: true` makes Tini PID 1. It passes SIGTERM to Python, which now stops in 0.1 seconds.
- **What I learned:** containers need to handle shutdown signals properly. Using an init process ensures signals reach the application so it can shut down gracefully instead of being forcefully killed.

### 3. The database went down and took the checker with it

- **What broke:** I stopped the database on purpose. The checker crashed with `Exited (1)`.
- **Why:** nothing in the code handled a failed database connection.
- **How I fixed it:** I put `try/except psycopg.Error` around the save.
- **How I proved it:** I stopped the database again. The checker stayed up, logged "could not save", and recovered by itself.
- **Still not solved:** checks made while the database is down are lost.
- **What I learned:** try/except keeps the checker alive, but it doesn't save the lost checks. For a watchdog a small gap is OK. If every row mattered, I'd need a queue.
