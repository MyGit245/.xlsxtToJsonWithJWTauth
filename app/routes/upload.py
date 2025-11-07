from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from ..database import collection
from ..utils import clean_excel
from ..auth import get_current_user  # 👈 Import authentication dependency

router = APIRouter(prefix="/upload", tags=["Upload"])

@router.post("/")
async def upload_excel(
    file: UploadFile = File(...),
    user: str = Depends(get_current_user)  # 👈 Require valid JWT token
):
    """
    Upload an Excel (.xlsx) file and insert its records into MongoDB.
    Only authenticated users can perform this action.
    """

    # Validate file type
    if not file.filename.endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Only .xlsx files are supported")

    # Read the uploaded file
    contents = await file.read()

    # Clean and process Excel data
    try:
        df = clean_excel(contents)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error parsing Excel: {str(e)}")

    # Convert to list of dictionaries
    records = df.to_dict(orient="records")

    # Insert into MongoDB
    if records:
        result = collection.insert_many(records)
        return {
            "inserted_count": len(result.inserted_ids),
            "uploaded_by": user  # 👈 Include username from JWT
        }

    return {"message": "No records found in Excel file"}
