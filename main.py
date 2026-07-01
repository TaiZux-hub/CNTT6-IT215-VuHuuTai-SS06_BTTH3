from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

VALID_ROOM_STATUS = ["AVAILABLE", "IN_USE", "MAINTENANCE"]
VALID_SLOTS = ["MORNING", "AFTERNOON", "EVENING"]


class RoomCreate(BaseModel):
    code: str
    name: str
    capacity: int
    status: str


class RoomUpdate(BaseModel):
    code: str
    name: str
    capacity: int
    status: str


class RoomBookingCreate(BaseModel):
    room_id: int
    class_name: str
    student_count: int
    date: str
    slot: str


def find_room_by_id(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room
    return None


def validate_room(data, room_id=None):
    if data.name.strip() == "":
        raise HTTPException(status_code=400, detail="Name cannot be empty")

    if data.capacity <= 0:
        raise HTTPException(status_code=400, detail="Capacity must be greater than 0")

    if data.status not in VALID_ROOM_STATUS:
        raise HTTPException(
            status_code=400,
            detail="Status must be AVAILABLE, IN_USE or MAINTENANCE"
        )

    for room in rooms:
        if room["code"] == data.code and room["id"] != room_id:
            raise HTTPException(status_code=400, detail="Code already exists")


def validate_room_booking(data):
    room = find_room_by_id(data.room_id)

    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Room is not available")

    if data.class_name.strip() == "":
        raise HTTPException(status_code=400, detail="Class name cannot be empty")

    if data.student_count <= 0:
        raise HTTPException(status_code=400, detail="Student count must be greater than 0")

    if data.student_count > room["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Student count cannot exceed room capacity"
        )

    if data.slot not in VALID_SLOTS:
        raise HTTPException(
            status_code=400,
            detail="Slot must be MORNING, AFTERNOON or EVENING"
        )

    for booking in room_bookings:
        if (
            booking["room_id"] == data.room_id
            and booking["date"] == data.date
            and booking["slot"] == data.slot
        ):
            raise HTTPException(
                status_code=400,
                detail="Room is already booked at this date and slot"
            )


@app.get("/")
def home():
    return {"message": "Room Management API"}


@app.get("/rooms")
def get_rooms(
    keyword: str | None = None,
    status: str | None = None,
    min_capacity: int | None = None
):
    result = rooms

    if keyword is not None:
        keyword = keyword.lower()
        result = [
            room for room in result
            if keyword in room["code"].lower()
            or keyword in room["name"].lower()
        ]

    if status is not None:
        result = [
            room for room in result
            if room["status"] == status
        ]

    if min_capacity is not None:
        result = [
            room for room in result
            if room["capacity"] >= min_capacity
        ]

    return result


@app.get("/rooms/{room_id}")
def get_room_detail(room_id: int):
    room = find_room_by_id(room_id)

    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    return room


@app.post("/rooms")
def create_room(room: RoomCreate):
    validate_room(room)

    new_id = max(item["id"] for item in rooms) + 1

    new_room = {
        "id": new_id,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status
    }

    rooms.append(new_room)

    return {
        "message": "Create room successfully",
        "room": new_room
    }


@app.put("/rooms/{room_id}")
def update_room(room_id: int, data: RoomUpdate):
    room = find_room_by_id(room_id)

    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    validate_room(data, room_id)

    room["code"] = data.code
    room["name"] = data.name
    room["capacity"] = data.capacity
    room["status"] = data.status

    return {
        "message": "Update room successfully",
        "room": room
    }


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    room = find_room_by_id(room_id)

    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    rooms.remove(room)

    return {
        "message": "Delete room successfully",
        "room": room
    }


@app.get("/room-bookings")
def get_room_bookings():
    return room_bookings


@app.post("/room-bookings")
def create_room_booking(booking: RoomBookingCreate):
    validate_room_booking(booking)

    new_id = max(item["id"] for item in room_bookings) + 1

    new_booking = {
        "id": new_id,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot
    }

    room_bookings.append(new_booking)

    return {
        "message": "Create room booking successfully",
        "booking": new_booking
    }