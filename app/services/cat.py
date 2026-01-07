from sqlalchemy.orm import Session
from sqlalchemy import desc

from models.master_cat import MasterCat
from models.cat import Cat

def get_part_spec(db: Session, part_name: str):
    """고양이 정보 조회(고양이명으로 사양 조회)"""
    q = (
        db.query(
            MasterCat.cat_id,
            MasterCat.cat_name,
            MasterCat.cat_spec,
        )
        .filter(MasterCat.cat_name == cat_name)
        .first()
    )
    if not q:
        return None 
    
    return {
        "cat_id": str(q.cat_id),
        "cat_spec": q.cat_spec,
    }

def upload_part_file(db: Session, cat_id: str, cat_name: str, file_path: str, file_name: str):
    """고양이 업로드 정보 저장"""
    cat = Cats(
        master_cat_id = cat_id,
        cat_name = cat_name,
        file_path = file_path,
        file_name = file_name, 
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat