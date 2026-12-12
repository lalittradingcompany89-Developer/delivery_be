import logging

import cloudinary.exceptions
import cloudinary.uploader
from rest_framework import status
from rest_framework.exceptions import APIException

logger = logging.getLogger(__name__)


class ImageUploadFailed(APIException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "Image upload failed. Please try again, or try a different image."
    default_code = "image_upload_failed"


def upload_image(file, folder="products"):
    """Upload an image file to Cloudinary and return its secure_url.

    `file` is anything cloudinary's SDK accepts directly (a Django
    UploadedFile works fine). Only the returned URL gets persisted in our
    DB — Product.main_image_url / ProductImage.image_url are plain
    URLFields, no local media storage involved.

    Signed with the account's API key/secret, so it doesn't depend on an
    unsigned upload preset existing in whichever Cloudinary account is
    configured. The key needs upload ("create") permission.
    """
    try:
        result = cloudinary.uploader.upload(file, folder=folder)
    except cloudinary.exceptions.Error as exc:
        logger.exception("Cloudinary upload failed")
        raise ImageUploadFailed() from exc
    return result["secure_url"]
