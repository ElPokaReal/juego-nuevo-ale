from typing import List, Optional
from sqlalchemy.orm import Session

from .models import SaveSlot, User
from .game_state import GameState


def ensure_default_slots(db: Session, user: User) -> List[SaveSlot]:
    slots = (
        db.query(SaveSlot)
        .filter(SaveSlot.user_id == user.id)
        .order_by(SaveSlot.slot_index)
        .all()
    )
    existing_indices = {s.slot_index for s in slots}
    created = []
    for i in (1, 2, 3):
        if i not in existing_indices:
            slot = SaveSlot(user_id=user.id, slot_index=i, data=None)
            db.add(slot)
            created.append(slot)
    if created:
        db.commit()
        for s in created:
            db.refresh(s)
        slots = (
            db.query(SaveSlot)
            .filter(SaveSlot.user_id == user.id)
            .order_by(SaveSlot.slot_index)
            .all()
        )
    return slots


def list_slots(db: Session, user: User) -> List[SaveSlot]:
    return (
        db.query(SaveSlot)
        .filter(SaveSlot.user_id == user.id)
        .order_by(SaveSlot.slot_index)
        .all()
    )


def save_slot(db: Session, user: User, slot_index: int, state: GameState) -> SaveSlot:
    slot = (
        db.query(SaveSlot)
        .filter(SaveSlot.user_id == user.id, SaveSlot.slot_index == slot_index)
        .one_or_none()
    )
    if slot is None:
        slot = SaveSlot(user_id=user.id, slot_index=slot_index)
        db.add(slot)
    slot.data = state.to_json()
    db.commit()
    db.refresh(slot)
    return slot


def load_slot(db: Session, user: User, slot_index: int) -> Optional[GameState]:
    slot = (
        db.query(SaveSlot)
        .filter(SaveSlot.user_id == user.id, SaveSlot.slot_index == slot_index)
        .one_or_none()
    )
    if slot is None or not slot.data:
        return None
    return GameState.from_json(slot.data)
