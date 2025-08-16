include .env

build:
	docker compose build

up:
	docker compose up

down:
	docker compose down

clean:
	docker compose down --rmi all --volumes --remove-orphans

lk-room-list:
	lk room list --api-key $(LIVEKIT_API_KEY) --api-secret $(LIVEKIT_API_SECRET) --url $(LIVEKIT_URL)

lk-room-delete:
	lk room delete $(ARGS) --api-key $(LIVEKIT_API_KEY) --api-secret $(LIVEKIT_API_SECRET) --url $(LIVEKIT_URL)
