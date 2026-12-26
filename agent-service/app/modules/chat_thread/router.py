from typing import Annotated
from uuid import UUID

from fastapi import APIRouter,Request
from fastapi.params import Header, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session
from app.modules.chat_thread.schemas import ChatThreadResponse, ChatThreadCreate
from app.modules.chat_thread.service import ChatTreadService
from app.modules.chat_thread.schemas import ChatHistoryResponse

router=APIRouter(prefix="/api/v1/chat-threads",tags=["会话管理的接口"])

def get_service(request:Request,session:AsyncSession=Depends(get_session)):
    return ChatTreadService(session,request.app.state.agent)

@router.post("",response_model=ChatThreadResponse)
async def create_chat_thread(
    request:ChatThreadCreate,
    user_id:Annotated[int,Header(alias="x-user-id")],
    service:ChatTreadService=Depends(get_service)
):
    return await service.add(user_id=user_id,title=request.title)
@router.get("",response_model=list[ChatThreadResponse])
async def list_chat_threads(
    user_id:Annotated[int,Header(alias="x-user-id")],
    service:ChatTreadService=Depends(get_service)
):
    return await service.select_by_user_id(user_id=user_id)

@router.patch("/{thread_id}", response_model=ChatThreadResponse)
async def rename(
    thread_id: UUID,
    request: ChatThreadCreate,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatTreadService=Depends(get_service)
):
    """重命名会话"""

    return await service.rename(thread_id, user_id, request.title)

@router.delete("/{thread_id}")
async def rename(
    thread_id: UUID,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatTreadService=Depends(get_service)
):
    """重命名会话"""

    await service.delete(thread_id, user_id)

@router.get("/{thread_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_history(
    thread_id: UUID,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatTreadService = Depends(get_service),
):
    """查询指定会话的历史消息"""

    return await service.get_history(thread_id, user_id)