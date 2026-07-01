from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI()

rooms = [
    {
        "id": 1,
        "code": "R101",
        "name": "Room 101",
        "capacity": 30,
        "status": "AVAILABLE",
    },
    {
        "id": 2,
        "code": "R102",
        "name": "Room 102",
        "capacity": 20,
        "status": "AVAILABLE",
    },
    {
        "id": 3,
        "code": "R103",
        "name": "Room 103",
        "capacity": 40,
        "status": "MAINTENANCE",
    },
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING",
    }
]


class RoomSchema(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"]


class RoomBookingSchema(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str
    slot: Literal["MORNING", "AFTERNOON", "EVENING"]


@app.post("/rooms")
def create_room(room: RoomSchema):
    for item in rooms:
        if item["code"] == room.code:
            raise HTTPException(status_code=400, detail="Room code already exists")

    new_room = {
        "id": len(rooms) + 1,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status,
    }

    rooms.append(new_room)

    return {"message": "Create room successfully", "data": new_room}


@app.get("/rooms")
def get_rooms(keyword: str = None, status: str = None, min_capacity: int = None):
    result = rooms

    if keyword:
        result = [
            room
            for room in result
            if keyword.lower() in room["code"].lower()
            or keyword.lower() in room["name"].lower()
        ]

    if status:
        result = [room for room in result if room["status"] == status]

    if min_capacity:
        result = [room for room in result if room["capacity"] >= min_capacity]

    return {"message": "Room list", "data": result}


@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return {"message": "Room detail", "data": room}

    raise HTTPException(status_code=404, detail="Room not found")


@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: RoomSchema):

    room_update = None

    for item in rooms:
        if item["id"] == room_id:
            room_update = item
            break

    if room_update is None:
        raise HTTPException(status_code=404, detail="Room not found")

    for item in rooms:
        if item["code"] == room.code and item["id"] != room_id:
            raise HTTPException(status_code=400, detail="Room code already exists")

    room_update["code"] = room.code
    room_update["name"] = room.name
    room_update["capacity"] = room.capacity
    room_update["status"] = room.status

    return {"message": "Update room successfully", "data": room_update}


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):

    for room in rooms:
        if room["id"] == room_id:
            rooms.remove(room)

            return {"message": "Delete room successfully"}

    raise HTTPException(status_code=404, detail="Room not found")


@app.post("/room-bookings")
def create_booking(booking: RoomBookingSchema):

    room = None

    # Kiểm tra room tồn tại
    for item in rooms:
        if item["id"] == booking.room_id:
            room = item
            break

    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    # Kiểm tra trạng thái phòng
    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Room is not available")

    # Kiểm tra sức chứa
    if booking.student_count > room["capacity"]:
        raise HTTPException(
            status_code=400, detail="Student count exceeds room capacity"
        )

    # Kiểm tra trùng lịch
    for item in room_bookings:
        if (
            item["room_id"] == booking.room_id
            and item["date"] == booking.date
            and item["slot"] == booking.slot
        ):
            raise HTTPException(status_code=400, detail="Room already booked")

    new_booking = {
        "id": len(room_bookings) + 1,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot,
    }

    room_bookings.append(new_booking)

    return {"message": "Booking created successfully", "data": new_booking}

@app.get("/room-bookings")
def get_room_bookings():
    return {"message": "Room booking list", "data": room_bookings}