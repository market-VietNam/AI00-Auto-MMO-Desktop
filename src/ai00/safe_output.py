"""Publish a complete local fixture without overwriting existing files."""
import os
import tempfile
from pathlib import Path

def save_video(target, video, fence=lambda: None):
    target = Path(target)
    if type(video) is not bytes or not video or len(video)>64*1024*1024:
        raise ValueError('invalid video')
    fd, name = tempfile.mkstemp(dir=target.parent, prefix='.preview-')
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(video)
            out.flush()
            os.fsync(out.fileno())
        fence()
        os.link(name, target)
    finally:
        os.unlink(name)
