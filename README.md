# TechStore Docker Student Project
Three-tier product management app: Nginx frontend, Flask REST API and PostgreSQL.
## Run
1. Copy `.env.example` to `.env`.
2. Change `POSTGRES_PASSWORD` in `.env` to a strong local password.
3. Run `docker compose up -d --build`.
4. Open http://localhost:8080.
## API endpoints
- GET `/api/products`
- GET `/api/products/<id>`
- POST `/api/products`
- PUT `/api/products/<id>`
- DELETE `/api/products/<id>`
Example:
```bash
curl -X POST http://localhost:8080/api/products -H 'Content-Type: application/json' -d '{"name":"USB
Cable","description":"USB-C cable","price":299,"quantity":30}'
```
## Useful commands
```bash
docker compose ps
docker compose logs -f backend
docker compose exec database psql -U techstore_user -d techstore
docker network inspect techstore-network
docker volume inspect techstore-db-data
docker stats
```
## Persistence test
Add a product, run `docker compose down`, then `docker compose up -d`. Confirm the product remains. Do not use
`docker compose down -v` for this test because it deletes the named volume.
## Docker Hub
Replace `YOUR_USERNAME`:
```bash
docker login
docker tag techstore-frontend:v1 YOUR_USERNAME/techstore-frontend:v1
docker tag techstore-backend:v1 YOUR_USERNAME/techstore-backend:v1
docker push YOUR_USERNAME/techstore-frontend:v1
docker push YOUR_USERNAME/techstore-backend:v1 
