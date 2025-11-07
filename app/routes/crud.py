from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from ..database import collection
from ..auth import get_current_user  # 👈 Import authentication dependency

router = APIRouter(prefix="/records", tags=["CRUD"])

# 🟨 READ all records — requires authentication
@router.get("/", dependencies=[Depends(get_current_user)])
def get_all_records():
    """
    Fetch all attendance records (authenticated route).
    Returns only ID, Employee Name, and Department for quick overview.
    """
    data = list(collection.find({}, {"_id": 1, "Employee Name": 1, "Department": 1}))
    for d in data:
        d["_id"] = str(d["_id"])
    return data


# 🟨 READ one record — requires authentication
@router.get("/{record_id}")
def get_record(record_id: str, user: str = Depends(get_current_user)):
    """
    Fetch a single record by ID (authenticated route).
    """
    record = collection.find_one({"_id": ObjectId(record_id)})
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    record["_id"] = str(record["_id"])
    record["accessed_by"] = user  # Optional: log which user viewed this
    return record


# 🟦 UPDATE — requires authentication
@router.put("/{record_id}")
def update_record(record_id: str, updates: dict, user: str = Depends(get_current_user)):
    """
    Update an existing record (authenticated route).
    """
    result = collection.update_one({"_id": ObjectId(record_id)}, {"$set": updates})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Record not found or no changes made")

    return {"message": "Record updated successfully", "updated_by": user}


# 🟥 DELETE — requires authentication
@router.delete("/{record_id}")
def delete_record(record_id: str, user: str = Depends(get_current_user)):
    """
    Delete a record (authenticated route).
    """
    result = collection.delete_one({"_id": ObjectId(record_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Record not found")

    return {"message": "Record deleted successfully", "deleted_by": user}
