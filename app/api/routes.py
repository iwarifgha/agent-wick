from fastapi import APIRouter, HTTPException

from app.agent.agent import MyAgent
from app.services.conversation import ConversationManager
from app.api.models import ChatRequest, ChatResponse, ToolResponse
from app.mcp.connection import mcp_manager

router = APIRouter()

agent = MyAgent()
conversation_manager = ConversationManager()


@router.get("/tools", response_model=list[ToolResponse])
async def get_tools():

    try:
        client = mcp_manager.get_client()

        result = await client.list_tools()

        return [
            ToolResponse(
                name=tool.name,
                description=tool.description or "",
            )
            for tool in result.tools
        ]

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        )


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:
        client = mcp_manager.get_client()

        messages = conversation_manager.get_or_create(request.session_id)

        previous_count = len(messages)

        response = await agent.run(
            user_message=request.message,
            messages=messages,
            mcp_client=client,
        )

        new_messages = messages[previous_count:]

        for message in new_messages:
            conversation_manager.save_message(
                request.session_id,
                message,
            )

        return ChatResponse(
            session_id=request.session_id,
            response=response,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="AgentWick could not process your request.",
        )
