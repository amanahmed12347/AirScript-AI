from pathlib import Path

from django.core.exceptions import SuspiciousFileOperation
from django.core.files.storage import FileSystemStorage


class PrivateStorage(FileSystemStorage):
    def path(self, name):
        path = Path(super().path(name))
        if not path.resolve().is_relative_to(Path(self.location).resolve()):
            raise SuspiciousFileOperation("The private storage name leaves its root.")
        return str(path)

    def url(self, name):
        raise ValueError("Private files have no public URL.")
