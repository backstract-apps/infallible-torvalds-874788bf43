

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-129567e4421f4e009937ac6266a01544-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzA5ODQxNzYsInAiOnsicm9hIjp7Im5zIjpbIjk1NTZjZWVmLTZkMjgtNDBhZS04NmFjLTc3ZmVhMmU2YTRhZiJdfSwicnciOnsibnMiOlsiOTU1NmNlZWYtNmQyOC00MGFlLTg2YWMtNzdmZWEyZTZhNGFmIl19fSwicmlkIjoiYmIxODM0YjEtZDgxOC00YmM4LTllMjItZjU4YjU4ZDkzYTFjIn0.3dRb0AfgDHnkKukY1rFvZBuzDmqkYT1fmCVV3HrghXiShSK5Bam0r0vFSN_HdjbbeKoI9Iwb3Yq5p21UjnWGCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

