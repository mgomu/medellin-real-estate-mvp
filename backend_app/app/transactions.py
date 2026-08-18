"""CRUD routes for transactions."""
from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.orm import Transaction, Property
from app.schemas import TransactionCreate, TransactionRead

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("/", response_model=list[TransactionRead])
async def list_transactions(
    property_id: Optional[UUID] = None,
    transaction_type: Optional[str] = None,
    min_date: Optional[str] = None,
    max_date: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    q = select(Transaction).order_by(Transaction.transaction_date.desc())
    if property_id:
        q = q.where(Transaction.property_id == property_id)
    if transaction_type:
        q = q.where(Transaction.transaction_type == transaction_type)
    if min_date:
        q = q.where(Transaction.transaction_date >= min_date)
    if max_date:
        q = q.where(Transaction.transaction_date <= max_date)
    result = await db.execute(q.offset(skip).limit(limit))
    return result.scalars().all()


@router.get("/{transaction_id}", response_model=TransactionRead)
async def get_transaction(transaction_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Transaction).where(Transaction.id == transaction_id))
    tx = result.scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.post("/", response_model=TransactionRead, status_code=201)
async def create_transaction(payload: TransactionCreate, db: AsyncSession = Depends(get_db)):
    # Verify property exists
    prop_result = await db.execute(select(Property).where(Property.id == payload.property_id))
    if not prop_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Property not found")

    tx = Transaction(**payload.model_dump())
    db.add(tx)
    await db.flush()
    await db.refresh(tx)
    return tx


@router.delete("/{transaction_id}", status_code=204)
async def delete_transaction(transaction_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Transaction).where(Transaction.id == transaction_id))
    tx = result.scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    await db.delete(tx)
