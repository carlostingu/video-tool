from .base_model import *
from datetime import datetime

class Video(BaseModel):
    url = TextField()
    thumbnail = TextField()
    title = TextField()
    platform = TextField()
    views = IntegerField()
    likes = IntegerField()
    comments = IntegerField()
    reposts = IntegerField()
    captions = TextField(null=True)
    status = IntegerField()
    created_at = DateTimeField(default=datetime.now)
    updated_at = DateTimeField(null=True)