from pydantic import BaseModel, Field


class AgentResponse(BaseModel):

    answer: str = Field(
        description="The final answer to the user's request."
    )