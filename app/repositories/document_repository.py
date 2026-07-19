import io
import os
import tempfile

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class DocumentRepository:
    def __init__(self) -> None:
        self._s3 = boto3.client("s3", **settings.boto3_kwargs)
        self._pdfs_bucket = settings.s3_pdfs_bucket
        self._indexes_bucket = settings.s3_indexes_bucket

    def upload_pdf(self, course_id: str, filename: str, content: bytes) -> str:
        key = f"courses/{course_id}/{filename}"
        self._s3.put_object(
            Bucket=self._pdfs_bucket,
            Key=key,
            Body=content,
            ContentType="application/pdf",
        )
        logger.info("pdf_uploaded", course_id=course_id, key=key)
        return key

    def download_pdf(self, s3_key: str) -> bytes:
        response = self._s3.get_object(Bucket=self._pdfs_bucket, Key=s3_key)
        return response["Body"].read()

    def upload_faiss_index(self, course_id: str, index_bytes: bytes, metadata_bytes: bytes) -> str:
        index_key = f"indexes/{course_id}/index.faiss"
        meta_key = f"indexes/{course_id}/index.pkl"
        self._s3.put_object(Bucket=self._indexes_bucket, Key=index_key, Body=index_bytes)
        self._s3.put_object(Bucket=self._indexes_bucket, Key=meta_key, Body=metadata_bytes)
        logger.info("faiss_index_uploaded", course_id=course_id)
        return index_key

    def download_faiss_index(self, course_id: str) -> tuple[bytes, bytes]:
        index_key = f"indexes/{course_id}/index.faiss"
        meta_key = f"indexes/{course_id}/index.pkl"
        index_bytes = self._s3.get_object(Bucket=self._indexes_bucket, Key=index_key)["Body"].read()
        meta_bytes = self._s3.get_object(Bucket=self._indexes_bucket, Key=meta_key)["Body"].read()
        return index_bytes, meta_bytes

    def delete_course_files(self, course_id: str) -> None:
        for bucket, prefix in [
            (self._pdfs_bucket, f"courses/{course_id}/"),
            (self._indexes_bucket, f"indexes/{course_id}/"),
        ]:
            paginator = self._s3.get_paginator("list_objects_v2")
            for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
                objects = [{"Key": obj["Key"]} for obj in page.get("Contents", [])]
                if objects:
                    self._s3.delete_objects(Bucket=bucket, Delete={"Objects": objects})
