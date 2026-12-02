import os, json, time, sys
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.messages import GetDialogFiltersRequest
from telethon.tl.types import InputMessagesFilterMusic
from telethon.utils import get_peer_id
from telethon.errors import FloodWaitError
FOLDER=int(os.environ.get("FOLDER_ID","28")); DEST=int(os.environ["DEST_ID"])
st=json.load(open("state.json")) if os.path.exists("state.json") else {}
with TelegramClient(StringSession(os.environ["TG_SESSION"]),int(os.environ["TG_API_ID"]),os.environ["TG_API_HASH"]) as c:
    c.get_dialogs()
    f=[x for x in c(GetDialogFiltersRequest()).filters if getattr(x,"id",None)==FOLDER][0]
    chats=[get_peer_id(p) for p in f.include_peers]; chats=[x for x in chats if x!=DEST]
    for ch in chats:
        k=str(ch)
        if k not in st:  # first sight: start from now
            top=c.get_messages(ch,limit=1); st[k]=top[0].id if top else 0; continue
        new=[m.id for m in c.iter_messages(ch,min_id=st[k],filter=InputMessagesFilterMusic,reverse=True) if m.audio and not m.voice]
        for i in range(0,len(new),50):
            while True:
                try: c.forward_messages(DEST,new[i:i+50],from_peer=ch); break
                except FloodWaitError as e: time.sleep(e.seconds+1)
        top=c.get_messages(ch,limit=1)
        if top: st[k]=max(st[k],top[0].id)
        print(ch,"forwarded",len(new))
json.dump(st,open("state.json","w"))
