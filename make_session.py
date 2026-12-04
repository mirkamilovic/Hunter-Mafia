# -*- coding: utf-8 -*-
"""
Owner akkauntini botga ulash uchun SESSION olish (bir marta, o'z kompyuteringizda ishga tushiring).

1) https://my.telegram.org  → API development tools → api_id va api_hash oling.
2) pip install telethon
3) python make_session.py   → telefon raqam + Telegram kodi (+ 2 bosqichli parol) so'raladi.
4) Chiqqan uzun qatorni hosting (Railway) muhit o'zgaruvchilariga qo'ying:
       OWNER_TG_API_ID   = <api_id>
       OWNER_TG_API_HASH = <api_hash>
       OWNER_TG_SESSION  = <chiqqan qator>
5) Botni qayta ishga tushiring. Logda "✅ Owner akkaunti ulandi" chiqishi kerak.

⚠️ SESSION — akkauntingizga to'liq kirish kaliti. Hech kimga bermang, GitHub'ga yuklamang.
   Gift yuborish uchun shu akkauntda yetarli ⭐ Stars bo'lishi kerak.
"""
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

api_id = int(input("api_id: ").strip())
api_hash = input("api_hash: ").strip()
with TelegramClient(StringSession(), api_id, api_hash) as client:
    print("\nOWNER_TG_SESSION =\n" + client.session.save() + "\n")
