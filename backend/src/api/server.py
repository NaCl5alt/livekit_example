from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from livekit import api
from pydantic import BaseModel

app = FastAPI(title="LiveKit Token API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TokenRequest(BaseModel):
    room_name: str
    participant_name: str


class TokenResponse(BaseModel):
    token: str
    room_name: str
    participant_name: str


@app.post("/api/token", response_model=TokenResponse)
async def generate_token(request: TokenRequest):
    """Generate a LiveKit access token for the specified room and participant."""
    import uuid

    try:
        token = (
            api.AccessToken()
            .with_identity(request.participant_name + str(uuid.uuid4()))
            .with_name(request.participant_name)
            .with_grants(
                api.VideoGrants(
                    room_join=True,
                    room=request.room_name,
                )
            )
            .with_room_config(
                api.RoomConfiguration(
                    agents=[
                        api.RoomAgentDispatch(
                            agent_name="livekit-example-agent",
                            metadata='{"avatar_image": "avatar.png"}'
                            if request.participant_name == "test"
                            else '{"avatar_image": "avatar2.jpeg"}',
                        )
                    ]
                )
            )
        )

        return TokenResponse(
            token=token.to_jwt(),
            room_name=request.room_name,
            participant_name=request.participant_name,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to generate token: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
