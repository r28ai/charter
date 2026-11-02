# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""A file, sent as one part of a ``multipart/form-data`` body.

A model cannot hold an audio recording, so a file is never something it fills
in. The host has the bytes — a user uploaded them, a pipeline produced them — and
passes them for the call, the way it passes whom the agent acts for::

    class Transcribe(PackModel):
        model_id: Annotated[str, Body()]
        file: Annotated[Upload, Body(), FromContext()]

    await transcribe.ainvoke(
        {"model_id": "scribe_v2"},
        context={"file": Upload(recording, "call.mp3", "audio/mpeg")},
    )

``FromContext()`` keeps the field out of the schema the model fills in, and the
egress map reports it withheld for that reason. The tool's factory says
``body_format="multipart"``; an ``Upload`` anywhere else is refused, because no
other body format has a place for a file.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Set

from pydantic import BaseModel

__all__ = ["Upload", "holds_upload", "upload_fields"]


@dataclass(frozen=True)
class Upload:
    """A file's bytes, the name it is sent under, and its media type.

    ``filename`` is what the server sees in ``Content-Disposition``. Many read
    the format off its extension, so ``call.mp3`` is worth more than ``file``.
    """

    content: bytes
    filename: str
    media_type: str = "application/octet-stream"

    def __repr__(self) -> str:
        # The bytes would fill a log line, and a debug log is where this lands.
        return f"Upload({self.filename!r}, {self.media_type!r}, {len(self.content)} bytes)"


def holds_upload(value: Any) -> bool:
    """Whether ``value`` is a file, or a list or mapping with one in it."""
    if isinstance(value, Upload):
        return True
    if isinstance(value, (list, tuple)):
        return any(holds_upload(item) for item in value)
    if isinstance(value, dict):
        return any(holds_upload(item) for item in value.values())
    return False


def upload_fields(model: BaseModel) -> Set[str]:
    """The top-level fields of ``model`` holding a file on this call.

    Anything that dumps a request to JSON — the transform pass, a debug log —
    leaves these out: ``mode="json"`` decodes bytes as UTF-8, which a recording
    is not, and a log line is no place for one anyway.
    """
    return {name for name in type(model).model_fields if holds_upload(getattr(model, name, None))}
