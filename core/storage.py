
import posixpath
from urllib.request import urlopen

import cloudinary
from cloudinary import api, uploader
from django.core.files.base import ContentFile
from django.core.files.storage import Storage


class CloudinaryMediaStorage(Storage):
    """
    Django storage backend for persistent Cloudinary image uploads.
    """

    def _public_id(self, name):
        name = name.replace("\\", "/").lstrip("/")
        return posixpath.splitext(name)[0]

    def _save(self, name, content):
        public_id = self._public_id(name)

        if hasattr(content, "seek"):
            content.seek(0)

        result = uploader.upload(
            content,
            public_id=public_id,
            resource_type="image",
            overwrite=False,
            unique_filename=False,
        )

        extension = result.get("format", "")
        saved_name = result["public_id"]

        if extension:
            saved_name = f"{saved_name}.{extension}"

        return saved_name

    def _open(self, name, mode="rb"):
        if mode not in ("rb", "r"):
            raise ValueError("Cloudinary storage supports read-only access.")

        with urlopen(self.url(name)) as response:
            content = ContentFile(response.read())

        content.name = name
        return content

    def exists(self, name):
        try:
            api.resource(
                self._public_id(name),
                resource_type="image",
                type="upload",
            )
            return True
        except cloudinary.exceptions.Error as exc:
            if getattr(exc, "http_code", None) == 404:
                return False
            raise

    def delete(self, name):
        uploader.destroy(
            self._public_id(name),
            resource_type="image",
            invalidate=True,
        )

    def url(self, name):
        public_id = self._public_id(name)
        extension = posixpath.splitext(name)[1].lstrip(".")

        return cloudinary.CloudinaryImage(public_id).build_url(
            secure=True,
            format=extension or None,
        )
