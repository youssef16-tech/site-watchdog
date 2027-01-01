# Site Watchdog

Checks a website every minute, saves each result, and shows if it is up or down.

## How it works

```
browser ──https:8443──► proxy ──http:5000──► web ──SQL──► db
                       (nginx)             (Flask)    (Postgres)
                                                          ▲
                        example.com ◄── checker ──saves───┘
                                     (every 60 seconds)
```

- **proxy** is the only container with public ports. It handles HTTPS and sends HTTP visitors to HTTPS.
- **web** reads the newest check and shows it.
- **checker** visits the site every minute and saves the result.
- **db** stores the checks in a Docker volume, so they survive a restart.

| Page shows | Meaning |
|---|---|
| 🟢 | the last check got a 200 |
| 🔴 | the last check got another code, or no answer |
| 🟡 | no check was saved in the last 3 minutes |

## How to run it

You need Docker with Compose, and openssl.

1. Clone the project:

   ```
   git clone https://github.com/youssef16-tech/site-watchdog.git
   cd site-watchdog
   ```

2. Create your settings file, then set your own password in it:

   ```
   cp .env.example .env
   nano .env
   ```

3. Make a self-signed certificate:

   ```
   openssl req -x509 -newkey rsa:2048 -nodes -days 365 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost" -keyout proxy/key.pem -out proxy/cert.pem
   ```

4. Start it:

   ```
   docker compose up -d --build
   ```

5. Open https://localhost:8443. The browser warns you because the certificate is self-signed.

## Troubleshooting

| You see | Who sent it | Where to look |
|---|---|---|
| Can't connect | nobody | `docker compose ps -a`: is `proxy` running? |
| `502 Bad Gateway` | nginx (`proxy`) | is `web` running? Then `docker compose logs proxy` |
| `500 Internal Server Error` | Flask (`web`) | `docker compose logs web`, then check `db` |
| 🟡 no fresh data | Flask (`web`) | `docker compose logs checker` |

I caused each of these on purpose to check the table.


## Known limits

- It watches one site, and the URL is written in `checker/checker.py`.
- Checks made while the database is down are lost.
- The page shows an error if the database is down.
- It uses Flask's development server, which is not made for real traffic.

## Incident diary

### 1. The checker crashed at start

- **What broke:** the checker exited with code 1 right after starting.
- **How I noticed:** `docker compose ps -a` showed `Exited (1)`. Plain `ps` hides stopped containers.
- **Why:** a typo, `kimport` instead of `import`.
- **How I fixed it:** `docker compose logs checker` showed the error. I fixed the typo and rebuilt.
- **What I learned:** a successful build doesn't mean the app will start. I check exit codes and logs.

### 2. Stopping the checker took 10 seconds

- **What broke:** `docker compose stop checker` took 10.2 seconds, then Docker killed it.
- **Why:** Python was PID 1. Linux ignores SIGTERM for PID 1 when it has no handler.
- **How I fixed it:** `init: true` makes tini PID 1. It passes SIGTERM to Python, which now stops in 0.1 seconds.
- **What I learned:** Python was PID 1, so it ignored SIGTERM, and after 10 seconds Docker killed it with SIGKILL. Now `docker-init` is PID 1 and passes SIGTERM to Python, so it stops right away.

### 3. The database went down and took the checker with it

- **What broke:** I stopped the database on purpose. The checker crashed with `Exited (1)`.
- **Why:** nothing in the code handled a failed database connection.
- **How I fixed it:** I put `try/except psycopg.Error` around the save.
- **How I proved it:** I stopped the database again. The checker stayed up, logged "could not save", and recovered by itself.
- **What I learned:** the checker keeps knocking while the database is down, but those results are lost, because there is no place to save them.

### 4. The page could stay green with no new checks

- **What was wrong:** if the checker stopped saving, the page kept showing the last result, even an old 🟢.
- **How I found it:** I pointed the checker at `localhost` on purpose. It stayed `Up` but saved nothing.
- **Why:** the page never looked at how old the last check was.
- **How I fixed it:** the page now shows 🟡 when the last check is older than 3 minutes.
- **How I proved it:** I stopped the checker for 200 seconds and saw 🟡. I started it again and saw 🟢.
- **What I learned:** if the checker stops, the page just repeats the last row, even if the site went down after that. So old news has to show 🟡, not 🟢.

### 5. A second copy used my real database

- **What was wrong:** I cloned the project to test the README, and the copy used the original's volume.
- **How I noticed:** the output had no `Volume ... Created` line, and the container names were the same.
- **Why:** Compose names a project after its folder, and both folders were called `site-watchdog`.
- **How I fixed it:** I ran the copy with `docker compose -p readme-test`, so it got its own volume.
- **What I learned:** check the project name before running `down -v`.
