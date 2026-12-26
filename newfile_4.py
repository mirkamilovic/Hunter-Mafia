# ================================================================================
#  🐑 QURBON QO'YI — BAYRAM O'YINI (4-QISM)
#
#  Bu fayl 1-, 2-, 3-qism bilan BIR XIL global nomlar maydonida bajariladi (exec).
#  Sahifa: qoy.html (bot uni /qoy manzilidan beradi). Rasmlar: qoy_assets/ papkasi.
#
#  Qoidalar:
#   • 🐑 qo'ylar 💎 ALMAZ ga sotib olinadi; 🌾 yem 💵 DOLLARga olinadi.
#   • Oddiy qo'y 300 kg, epik 400 kg, afsonaviy 500 kg gacha o'sadi; og'irlashgan sari
#     vazn olish qiyinlashadi (har yemning foydasi kamayib boradi).
#   • To'qlik va chanqoqlik vaqt o'tishi bilan kamayadi; 10 kun yem berilmasa qo'y och qoladi
#     (ozib boradi); egasiga qo'ydan xabar keladi.
#   • Hamma narsa (nomlar, narxlar, yem, qo'y turlari, rasmlar) BOT ICHIDAN /qoy paneli orqali
#     o'zgartiriladi — kod yozish shart emas. Sozlamalar bot_settings["qoy_cfg"] da saqlanadi,
#     rasmlar bazada (qoy_assets) — zaxira kanaliga ham tushadi.
# ================================================================================
import copy as _qy_copy
import secrets as _qy_secrets
import random as _qy_random
import mimetypes as _qy_mt
from urllib.parse import quote as _qy_quote

QY_VERSION = 1
QY_ASSET_DIR_NAME = "qoy_assets"
QY_HTML_NAME = "qoy.html"
QY_FLOOR_KG = 2.0
QY_TZ_OFFSET = 5 * 3600          # Toshkent

QY_REGIONS = ["Toshkent sh.", "Toshkent v.", "Andijon", "Buxoro", "Farg'ona", "Jizzax", "Xorazm", "Namangan",
              "Navoiy", "Qashqadaryo", "Qoraqalpog'iston", "Samarqand", "Sirdaryo", "Surxondaryo"]

QY_RARITY = {"common": {"max_kg": 300, "price": 50, "label": "Oddiy"},
             "epic": {"max_kg": 400, "price": 150, "label": "Epik"},
             "legendary": {"max_kg": 500, "price": 400, "label": "Afsonaviy"}}

_QY_SHEEP_DEFAULT = [
    (1, "Bulutcha", "common"), (2, "Tunbek", "common"), (3, "Gulchehra", "common"), (4, "Zangori", "common"),
    (5, "Asalcha", "common"), (6, "Binafsha", "epic"), (7, "Zumrad", "epic"), (8, "Safir", "epic"),
    (9, "Shoh", "legendary"), (10, "Qirol", "legendary"),
]
# id, rasm (feed_N.webp), nomi, narx($), to'qlik(%), asosiy vazn(kg)
_QY_FEED_DEFAULT = [
    (1, 2, "Somon", 40, 10, 0.15), (2, 7, "Quruq o't", 60, 12, 0.20), (3, 6, "Xashak", 80, 15, 0.30),
    (4, 4, "Qamish", 120, 20, 0.45), (5, 1, "Pichan toyi", 180, 30, 0.70), (6, 5, "Yashil maysa", 250, 35, 1.00),
    (7, 3, "Beda", 350, 45, 1.40), (8, 10, "Kepak", 500, 55, 2.00), (9, 8, "Makkajo'xori", 700, 65, 2.80),
    (10, 9, "Bug'doy", 1000, 75, 4.00), (11, 12, "Aralash don", 1400, 90, 5.50), (12, 11, "Omuxta granula", 2000, 100, 8.00),
]

QY_DEFAULT_CFG = {
    "on": 1,
    "title": "Qurbon qo'yi", "animal": "qo'y", "animals": "qo'ylar", "holiday": "Qurbon hayiti",
    "free_first": 1, "max_sheep": 20,
    "decay_hours": 24.0,        # to'qlik 100% dan 0% gacha tushish vaqti (soat)
    "thirst_hours": 12.0,       # chanqoqlik uchun xuddi shunday
    "starve_days": 10,          # shuncha kun yem berilmasa qo'y och qoladi
    "die_extra_days": 3,        # och qolgandan keyin yana shuncha kun yem berilmasa qo'y o'ladi
    "revive_cost_common": 200, "revive_cost_epic": 600, "revive_cost_legendary": 1500,   # tiriltirish narxi ($)
    "starve_loss_pct": 0.8,     # och qolgach kuniga vaznning shuncha foizi yo'qoladi
    "gain_mult": 1.6,           # vazn olish tezligi ko'paytiruvchisi (umumiy tezlikni shu bilan sozlang)
    "gain_curve": 1.6,          # katta bo'lsa — og'irlashganda vazn olish tezroq qiyinlashadi
    "water_cd_min": 20, "water_amount": 40,
    "price_mult": 1.0,          # barcha yemlar narxiga ko'paytiruvchi
    "rarity": {k: {"max_kg": v["max_kg"], "price": v["price"]} for k, v in QY_RARITY.items()},
    "game_per_sheep": 2, "game_reward": 100,
    "quiz_per_day": 5, "quiz_reward": 30,
    "ref_cost_common": 5, "ref_cost_epic": 12, "ref_cost_legendary": 50, "ref_gift_feed": 7, "ref_gift_qty": 3,
    "pair_birth_kg": 20, "pair_lamb_days": 7, "pair_feed_share": 0.5, "story_reward": 60, "help_daily_max": 3, "channels": [],
    "notify": 1, "notify_cooldown_h": 10, "notify_day_max": 2,
    "sheep": [{"id": i, "name": n, "rarity": r} for i, n, r in _QY_SHEEP_DEFAULT],
    "feed": [{"id": i, "img": im, "name": n, "price": p, "sat": s, "kg": k} for i, im, n, p, s, k in _QY_FEED_DEFAULT],
}

# o'yinlar: min davomiylik (s), eng yuqori ball (server shundan oshirmaydi)
QY_GAMES = {"catch": {"name": "Qochoq qo'y", "min": 12, "max": 45},
            "feed": {"name": "Yem tut", "min": 12, "max": 45},
            "wolf": {"name": "Bo'rini hayda", "min": 15, "max": 40},
            "match": {"name": "Juftini top", "min": 8, "max": 100},
            "count": {"name": "Qo'ylarni sana", "min": 10, "max": 5}}

with db_lock:
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_sheep (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL, "
                "type INTEGER NOT NULL, name TEXT NOT NULL, weight REAL NOT NULL, satiety REAL NOT NULL, thirst REAL NOT NULL, "
                "ts REAL NOT NULL, born REAL NOT NULL, last_fed REAL NOT NULL, last_water REAL NOT NULL DEFAULT 0, "
                "fed_total INTEGER NOT NULL DEFAULT 0, n_hungry REAL NOT NULL DEFAULT 0, n_thirst REAL NOT NULL DEFAULT 0, "
                "n_starve REAL NOT NULL DEFAULT 0, deleted INTEGER NOT NULL DEFAULT 0)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_qoy_sheep_uid ON qoy_sheep(uid, deleted)")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_user (uid INTEGER PRIMARY KEY, created REAL NOT NULL, region TEXT NOT NULL DEFAULT '', "
                "hide INTEGER NOT NULL DEFAULT 0, notify INTEGER NOT NULL DEFAULT 1, free_tokens INTEGER NOT NULL DEFAULT 0, "
                "ref_by INTEGER NOT NULL DEFAULT 0, last_seen REAL NOT NULL DEFAULT 0, notif_day TEXT NOT NULL DEFAULT '', "
                "notif_cnt INTEGER NOT NULL DEFAULT 0, ref_counted INTEGER NOT NULL DEFAULT 0)")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_inv (uid INTEGER NOT NULL, item INTEGER NOT NULL, qty INTEGER NOT NULL DEFAULT 0, "
                "PRIMARY KEY(uid, item))")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_ref (invitee INTEGER PRIMARY KEY, inviter INTEGER NOT NULL, ts REAL NOT NULL, "
                "counted INTEGER NOT NULL DEFAULT 0)")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_game (uid INTEGER NOT NULL, day TEXT NOT NULL, game TEXT NOT NULL, "
                "n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(uid, day, game))")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_quiz (uid INTEGER NOT NULL, day TEXT NOT NULL, qid INTEGER NOT NULL, "
                "ok INTEGER NOT NULL, PRIMARY KEY(uid, day, qid))")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_assets (slot TEXT PRIMARY KEY, mime TEXT NOT NULL, data BLOB NOT NULL, ts REAL NOT NULL)")
    try:
        cur.execute("ALTER TABLE qoy_user ADD COLUMN ref_spent INTEGER NOT NULL DEFAULT 0")
    except Exception:
        pass
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_pair (uid INTEGER PRIMARY KEY, partner INTEGER NOT NULL, ts REAL NOT NULL, lamb_ts REAL NOT NULL DEFAULT 0)")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_help (day TEXT NOT NULL, giver INTEGER NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(day, giver))")
    cur.execute("CREATE TABLE IF NOT EXISTS qoy_story (uid INTEGER NOT NULL, day TEXT NOT NULL, PRIMARY KEY(uid, day))")
    conn.commit()


# ------------------------------------------------------------------ sozlamalar
def qoy_cfg():
    cfg = _qy_copy.deepcopy(QY_DEFAULT_CFG)
    try:
        raw = get_setting("qoy_cfg")
        saved = json.loads(raw) if raw else {}
    except Exception:
        saved = {}
    if isinstance(saved, dict):
        for k, v in saved.items():
            if k == "rarity" and isinstance(v, dict):
                for rk, rv in v.items():
                    if rk in cfg["rarity"] and isinstance(rv, dict):
                        cfg["rarity"][rk].update(rv)
            elif k in cfg:
                cfg[k] = v
    return cfg


def qoy_cfg_save(patch):
    try:
        raw = get_setting("qoy_cfg")
        saved = json.loads(raw) if raw else {}
    except Exception:
        saved = {}
    if not isinstance(saved, dict):
        saved = {}
    saved.update(patch)
    set_setting("qoy_cfg", json.dumps(saved, ensure_ascii=False))


def qoy_on():
    try:
        return int(qoy_cfg().get("on", 1)) == 1
    except Exception:
        return True


def _qy_sheep_def(cfg, type_id):
    for s in cfg["sheep"]:
        if int(s["id"]) == int(type_id):
            r = cfg["rarity"].get(s.get("rarity", "common"), cfg["rarity"]["common"])
            return {"id": int(s["id"]), "name": s["name"], "rarity": s.get("rarity", "common"),
                    "max_kg": float(s.get("max_kg") or r["max_kg"]), "price": int(s.get("price") or r["price"])}
    return None


def _qy_feed_def(cfg, item_id):
    for f in cfg["feed"]:
        if int(f["id"]) == int(item_id):
            return {"id": int(f["id"]), "img": int(f.get("img") or f["id"]), "name": f["name"],
                    "price": max(0, int(round(float(f["price"]) * float(cfg.get("price_mult", 1))))),
                    "sat": float(f["sat"]), "kg": float(f["kg"])}
    return None


def _qy_day(now=None):
    return time.strftime("%Y-%m-%d", time.gmtime((now or time.time()) + QY_TZ_OFFSET))


def _qy_clean_name(name, default):
    name = re.sub(r"[<>&\"'`\\\n\r\t]", "", str(name or "")).strip()[:16]
    return name if len(name) >= 2 else default


# ------------------------------------------------------------------ vazn mantiqi
def qoy_difficulty(weight, max_kg, curve):
    """Vazn oshgan sari yem foydasi kamayadi (1.0 → 0.03)."""
    x = max(0.0, min(1.0, weight / max_kg))
    return max(0.03, 1.0 - x ** max(0.5, float(curve)))


def qoy_stage(weight, max_kg):
    f = weight / max_kg
    return 1 if f < 0.20 else (2 if f < 0.55 else 3)


def _qy_tick_vals(row, cfg, now):
    """row: qoy_sheep qatori (dict). (weight, satiety, thirst) ni hozirgi vaqtga hisoblab qaytaradi."""
    dt = max(0.0, now - row["ts"])
    sat = max(0.0, row["satiety"] - dt / 3600.0 * 100.0 / max(0.5, float(cfg["decay_hours"])))
    thr = max(0.0, row["thirst"] - dt / 3600.0 * 100.0 / max(0.5, float(cfg["thirst_hours"])))
    w = row["weight"]
    starve_after = row["last_fed"] + float(cfg["starve_days"]) * 86400.0
    if now > starve_after:
        start = max(row["ts"], starve_after)
        days = (now - start) / 86400.0
        if days > 0:
            w = max(QY_FLOOR_KG, w * (1.0 - float(cfg["starve_loss_pct"]) / 100.0) ** days)
    return w, sat, thr


_QY_COLS = ["id", "uid", "type", "name", "weight", "satiety", "thirst", "ts", "born", "last_fed", "last_water",
            "fed_total", "n_hungry", "n_thirst", "n_starve", "deleted"]


def _qy_rows(uid):
    with db_lock:
        cur.execute("SELECT " + ",".join(_QY_COLS) + " FROM qoy_sheep WHERE uid=? AND deleted=0 ORDER BY id", (int(uid),))
        return [dict(zip(_QY_COLS, r)) for r in cur.fetchall()]


def _qy_row(sid, uid=None):
    with db_lock:
        if uid is None:
            cur.execute("SELECT " + ",".join(_QY_COLS) + " FROM qoy_sheep WHERE id=? AND deleted=0", (int(sid),))
        else:
            cur.execute("SELECT " + ",".join(_QY_COLS) + " FROM qoy_sheep WHERE id=? AND uid=? AND deleted=0", (int(sid), int(uid)))
        r = cur.fetchone()
    return dict(zip(_QY_COLS, r)) if r else None


def _qy_settle(row, cfg, now):
    """Qatorni hozirgi vaqtga keltirib, bazaga yozadi."""
    w, sat, thr = _qy_tick_vals(row, cfg, now)
    row.update(weight=w, satiety=sat, thirst=thr, ts=now)
    with db_lock:
        cur.execute("UPDATE qoy_sheep SET weight=?, satiety=?, thirst=?, ts=? WHERE id=?", (w, sat, thr, now, row["id"]))
        conn.commit()
    return row


def _qy_sheep_public(row, cfg, now):
    d = _qy_sheep_def(cfg, row["type"]) or {"id": row["type"], "name": "?", "rarity": "common", "max_kg": 300.0}
    since_fed = now - row["last_fed"]
    starve_s = float(cfg["starve_days"]) * 86400.0
    return {"id": row["id"], "type": row["type"], "name": row["name"], "weight": round(row["weight"], 2),
            "max": d["max_kg"], "rarity": d["rarity"], "kind": d["name"], "sat": round(row["satiety"], 1),
            "thr": round(row["thirst"], 1), "stage": qoy_stage(row["weight"], d["max_kg"]),
            "starving": since_fed > starve_s, "days_unfed": round(since_fed / 86400.0, 1),
            "starve_in_days": round(max(0.0, (starve_s - since_fed) / 86400.0), 1),
            "water_cd": max(0, int(row["last_water"] + float(cfg["water_cd_min"]) * 60 - now)),
            "fed_total": row["fed_total"], "born": int(row["born"])}


def _qy_user(uid, name=None):
    now = time.time()
    with db_lock:
        cur.execute("INSERT OR IGNORE INTO qoy_user (uid, created, last_seen) VALUES (?,?,?)", (int(uid), now, now))
        cur.execute("UPDATE qoy_user SET last_seen=? WHERE uid=?", (now, int(uid)))
        cur.execute("SELECT region, hide, notify, free_tokens, ref_by, ref_counted FROM qoy_user WHERE uid=?", (int(uid),))
        r = cur.fetchone()
        conn.commit()
    return {"region": r[0], "hide": r[1], "notify": r[2], "free_tokens": r[3], "ref_by": r[4], "ref_counted": r[5]}


def _qy_inv(uid):
    with db_lock:
        cur.execute("SELECT item, qty FROM qoy_inv WHERE uid=? AND qty>0", (int(uid),))
        return {int(i): int(q) for i, q in cur.fetchall()}


def _qy_inv_add(uid, item, qty):
    with db_lock:
        cur.execute("INSERT OR IGNORE INTO qoy_inv (uid, item, qty) VALUES (?,?,0)", (int(uid), int(item)))
        cur.execute("UPDATE qoy_inv SET qty=MAX(0, qty+?) WHERE uid=? AND item=?", (int(qty), int(uid), int(item)))
        conn.commit()


def _qy_game_total(uid, cfg):
    """Kunlik limit = har qo'y uchun game_per_sheep marta (barcha o'yinlar jami)."""
    lim = int(cfg["game_per_sheep"]) * len(_qy_rows(uid))
    day = _qy_day()
    with db_lock:
        cur.execute("SELECT COALESCE(SUM(n),0) FROM qoy_game WHERE uid=? AND day=?", (int(uid), day))
        used = cur.fetchone()[0]
    return lim, max(0, lim - used)


def _qy_game_left(uid, cfg):
    lim, left = _qy_game_total(uid, cfg)
    return {g: left for g in QY_GAMES}


def _qy_quiz_state(uid, cfg):
    day = _qy_day()
    with db_lock:
        cur.execute("SELECT qid, ok FROM qoy_quiz WHERE uid=? AND day=?", (int(uid), day))
        rows = cur.fetchall()
    return {"done": len(rows), "correct": sum(1 for _, ok in rows if ok), "total": int(cfg["quiz_per_day"])}


def _qy_ref_cost(cfg):
    return {"common": int(cfg["ref_cost_common"]), "epic": int(cfg["ref_cost_epic"]), "legendary": int(cfg["ref_cost_legendary"])}


def _qy_ref_state(uid, cfg):
    with db_lock:
        cur.execute("SELECT COUNT(*) FROM qoy_ref WHERE inviter=? AND counted=1", (int(uid),))
        n = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM qoy_ref WHERE inviter=?", (int(uid),))
        tot = cur.fetchone()[0]
        cur.execute("SELECT ref_spent FROM qoy_user WHERE uid=?", (int(uid),))
        r = cur.fetchone()
    spent = int(r[0]) if r else 0
    return {"count": n, "pending": tot - n, "spent": spent, "avail": max(0, n - spent), "cost": _qy_ref_cost(cfg)}


def _qy_partner_row(uid):
    with db_lock:
        cur.execute("SELECT partner, ts, lamb_ts FROM qoy_pair WHERE uid=?", (int(uid),))
        r = cur.fetchone()
    return r


def qoy_pair_info(uid, cfg=None):
    cfg = cfg or qoy_cfg()
    r = _qy_partner_row(uid)
    if not r:
        return None
    pid, ts, lamb_ts = r
    try:
        pname = user_dict(pid)["name"]
    except Exception:
        pname = "Juft"
    now = time.time()
    rows = _qy_rows(pid)
    top = None
    if rows:
        for x in rows:
            _qy_settle(x, cfg, now)
        h = max(rows, key=lambda z: z["weight"])
        top = _qy_sheep_public(h, cfg, now)
    wait = max(0.0, lamb_ts + float(cfg["pair_lamb_days"]) * 86400 - now)
    return {"partner": int(pid), "name": pname, "sheep": top, "birth_kg": float(cfg["pair_birth_kg"]),
            "lamb_in_days": int(-(-wait // 86400)), "since": int(ts)}


def qoy_state(uid, name=None):
    cfg = qoy_cfg()
    now = time.time()
    u = user_dict(uid, name)
    qu = _qy_user(uid)
    _qy_reap(uid, cfg, now)
    rows = [_qy_settle(r, cfg, now) for r in _qy_rows(uid)]
    best = max([r["weight"] for r in rows], default=0)
    return {
        "ok": True, "now": now, "v": QY_VERSION, "assetv": _qy_asset_ver(),
        "cfg": {"title": cfg["title"], "animal": cfg["animal"], "animals": cfg["animals"], "holiday": cfg["holiday"],
                "max_sheep": cfg["max_sheep"], "free_first": cfg["free_first"], "water_amount": cfg["water_amount"],
                "water_cd_min": cfg["water_cd_min"], "starve_days": cfg["starve_days"], "die_extra_days": cfg["die_extra_days"], "decay_hours": cfg["decay_hours"], "thirst_hours": cfg["thirst_hours"],
                "pair_birth_kg": cfg["pair_birth_kg"], "game_per_sheep": cfg["game_per_sheep"], "game_reward": cfg["game_reward"], "quiz_reward": cfg["quiz_reward"],
                "ref_cost": _qy_ref_cost(cfg), "story_reward": cfg["story_reward"], "help_daily_max": cfg["help_daily_max"], "regions": QY_REGIONS,
                "sheep": [_qy_sheep_def(cfg, s["id"]) for s in cfg["sheep"]],
                "feed": [_qy_feed_def(cfg, f["id"]) for f in cfg["feed"]],
                "games": {k: v["name"] for k, v in QY_GAMES.items()}},
        "me": {"uid": int(uid), "name": u["name"], "dollar": u["dollar"], "diamond": u["diamond"],
               "region": qu["region"], "hide": qu["hide"], "notify": qu["notify"], "free_tokens": qu["free_tokens"],
               "best": round(best, 2)},
        "sheep": [_qy_sheep_public(r, cfg, now) for r in rows],
        "dead": _qy_dead_public(uid, cfg),
        "inv": _qy_inv(uid),
        "games": _qy_game_left(uid, cfg), "games_limit": _qy_game_total(uid, cfg)[0],
        "pair": qoy_pair_info(uid, cfg),
        "quiz": _qy_quiz_state(uid, cfg),
        "ref": _qy_ref_state(uid, cfg),
        "bot": _wg_bot_username() if "_wg_bot_username" in globals() else "",
    }


# ------------------------------------------------------------------ ochlikdan o'lim / tiriltirish
# O'lgan qo'y deleted=2 bilan belgilanadi — shuning uchun barcha mavjud so'rovlar (deleted=0) uni o'zi chetlab o'tadi.
def _qy_die_s(cfg):
    return (float(cfg["starve_days"]) + float(cfg["die_extra_days"])) * 86400.0


def _qy_revive_cost(cfg, rarity):
    return int(cfg.get("revive_cost_" + rarity, cfg["revive_cost_common"]))


def _qy_kill(row, cfg):
    die_t = row["last_fed"] + _qy_die_s(cfg)
    w, _s, _t = _qy_tick_vals(row, cfg, max(row["ts"], die_t))
    with db_lock:
        cur.execute("UPDATE qoy_sheep SET weight=?, ts=?, deleted=2 WHERE id=? AND deleted=0", (max(QY_FLOOR_KG, w), die_t, row["id"]))
        ok = cur.rowcount > 0
        conn.commit()
    return ok


def _qy_reap(uid, cfg=None, now=None):
    """Egasining ochlikdan o'lgan qo'ylarini belgilaydi. O'lganlar ro'yxatini qaytaradi."""
    cfg = cfg or qoy_cfg()
    now = now or time.time()
    dead = []
    for r in _qy_rows(uid):
        if now - r["last_fed"] > _qy_die_s(cfg) and _qy_kill(r, cfg):
            dead.append(r)
    return dead


def _qy_dead_public(uid, cfg):
    with db_lock:
        cur.execute("SELECT id, type, name, weight FROM qoy_sheep WHERE uid=? AND deleted=2 ORDER BY ts DESC LIMIT 10", (int(uid),))
        rs = cur.fetchall()
    out = []
    for sid, t, nm, w in rs:
        d = _qy_sheep_def(cfg, t) or {"id": t, "name": "?", "rarity": "common", "max_kg": 300.0}
        out.append({"id": sid, "type": t, "name": nm, "weight": round(w, 1), "kind": d["name"], "rarity": d["rarity"],
                    "stage": qoy_stage(w, d["max_kg"]), "cost": _qy_revive_cost(cfg, d["rarity"])})
    return out


def _qy_dead_row(uid, sid):
    with db_lock:
        cur.execute("SELECT id, type, name, weight FROM qoy_sheep WHERE id=? AND uid=? AND deleted=2", (int(sid), int(uid)))
        return cur.fetchone()


def qoy_revive(uid, sid):
    cfg = qoy_cfg()
    r = _qy_dead_row(uid, sid)
    if not r:
        return _qy_err("no_sheep", msg="Bu qo'y topilmadi.")
    if len(_qy_rows(uid)) >= int(cfg["max_sheep"]):
        return _qy_err("barn_full", msg="Qo'ra to'lgan.")
    d = _qy_sheep_def(cfg, r[1]) or {"rarity": "common"}
    cost = _qy_revive_cost(cfg, d["rarity"])
    if not try_charge(uid, "dollar", cost):
        return _qy_err("no_dollar", msg="Dollar yetarli emas.", need=cost)
    now = time.time()
    with db_lock:
        cur.execute("UPDATE qoy_sheep SET deleted=0, satiety=50, thirst=50, ts=?, last_fed=?, last_water=0, "
                    "n_hungry=0, n_thirst=0, n_starve=0 WHERE id=? AND uid=? AND deleted=2", (now, now, int(sid), int(uid)))
        ok = cur.rowcount > 0
        conn.commit()
    if not ok:
        add_balance(uid, dollar=cost)
        return _qy_err("no_sheep", msg="Bu qo'y topilmadi.")
    return {"ok": True, "cost": cost}


def qoy_new_lamb(uid, sid):
    """O'lgan qo'y o'rniga bepul yangi qo'zichoq (oddiy tur, 3 kg). O'lgan qo'y qaytmaydi."""
    cfg = qoy_cfg()
    r = _qy_dead_row(uid, sid)
    if not r:
        return _qy_err("no_sheep", msg="Bu qo'y topilmadi.")
    if len(_qy_rows(uid)) >= int(cfg["max_sheep"]):
        return _qy_err("barn_full", msg="Qo'ra to'lgan.")
    with db_lock:
        cur.execute("UPDATE qoy_sheep SET deleted=1 WHERE id=? AND uid=? AND deleted=2", (int(sid), int(uid)))
        ok = cur.rowcount > 0
        conn.commit()
    if not ok:
        return _qy_err("no_sheep", msg="Bu qo'y topilmadi.")
    commons = [x["id"] for x in cfg["sheep"] if (_qy_sheep_def(cfg, x["id"]) or {}).get("rarity") == "common"]
    tid = r[1] if r[1] in commons else (_qy_random.choice(commons) if commons else cfg["sheep"][0]["id"])
    return {"ok": True, "id": _qy_create_sheep(uid, tid, r[2], cfg)}


def _qy_death_kb(sid, cost):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("💰 Tiriltirish · %d 💵" % cost, callback_data="qr|rev|%d" % sid))
    kb.add(types.InlineKeyboardButton("🍼 Yangi qo'zichoq", callback_data="qr|new|%d" % sid))
    return kb


@bot.callback_query_handler(func=lambda c: (c.data or "").startswith("qr|"))
def cb_qoy_revive(call):
    uid = call.from_user.id
    chat, mid = call.message.chat.id, call.message.message_id
    try:
        _, act, sid = call.data.split("|")
        sid = int(sid)
    except Exception:
        return
    r = qoy_revive(uid, sid) if act == "rev" else qoy_new_lamb(uid, sid)
    try:
        if r.get("ok"):
            bot.answer_callback_query(call.id, "✅")
            txt = ("💚 Qo'y tirildi! Endi uni vaqtida boqing." if act == "rev" else "🍼 Yangi qo'zichoq tug'ildi! Unga yem va suv bering.")
            bot.edit_message_text(txt, chat, mid, reply_markup=_qy_open_kb())
        else:
            bot.answer_callback_query(call.id, r.get("msg") or "Xatolik", show_alert=True)
    except Exception:
        pass


# ------------------------------------------------------------------ amallar
def _qy_err(error, **kw):
    d = {"ok": False, "error": error}
    d.update(kw)
    return d


def _qy_create_sheep(uid, type_id, name, cfg, price_paid=0):
    now = time.time()
    d = _qy_sheep_def(cfg, type_id)
    nm = _qy_clean_name(name, d["name"])
    with db_lock:
        cur.execute("INSERT INTO qoy_sheep (uid, type, name, weight, satiety, thirst, ts, born, last_fed, last_water) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?)", (int(uid), int(type_id), nm, 3.0, 60.0, 80.0, now, now, now, 0))
        sid = cur.lastrowid
        conn.commit()
    return sid


def qoy_create(uid, type_id, name, pay="diamond"):
    cfg = qoy_cfg()
    d = _qy_sheep_def(cfg, type_id)
    if not d:
        return _qy_err("bad_type")
    rows = _qy_rows(uid)
    if len(rows) >= int(cfg["max_sheep"]):
        return _qy_err("barn_full", msg="Qo'ra to'lgan.")
    qu = _qy_user(uid)
    free = False
    if not rows and int(cfg["free_first"]) and d["rarity"] == "common":
        free = True
    elif qu["free_tokens"] > 0 and d["rarity"] == "common":
        with db_lock:
            cur.execute("UPDATE qoy_user SET free_tokens=free_tokens-1 WHERE uid=? AND free_tokens>0", (int(uid),))
            free = cur.rowcount > 0
            conn.commit()
    if not free:
        if pay == "friends":
            cost = _qy_ref_cost(cfg)[d["rarity"]]
            with db_lock:
                cur.execute("UPDATE qoy_user SET ref_spent=ref_spent+? WHERE uid=? AND "
                            "(SELECT COUNT(*) FROM qoy_ref WHERE inviter=? AND counted=1)-ref_spent>=?", (cost, int(uid), int(uid), cost))
                okf = cur.rowcount > 0
                conn.commit()
            if not okf:
                return _qy_err("no_friends", msg="Do'stlar yetarli emas: %d ta kerak." % cost, need=cost)
        elif not try_charge(uid, "diamond", int(d["price"])):
            return _qy_err("no_diamond", msg="Almaz yetarli emas.", need=int(d["price"]))
    sid = _qy_create_sheep(uid, type_id, name, cfg)
    if not rows:
        _qy_ref_count(uid)
    return {"ok": True, "id": sid, "free": free}


def _qy_ref_count(invitee):
    """Taklif qilingan do'st birinchi qo'yini yaratganda — taklif qilganga sovg'a yem va hisob."""
    try:
        with db_lock:
            cur.execute("SELECT inviter FROM qoy_ref WHERE invitee=? AND counted=0", (int(invitee),))
            r = cur.fetchone()
            if not r:
                return
            inviter = int(r[0])
            cur.execute("UPDATE qoy_ref SET counted=1 WHERE invitee=?", (int(invitee),))
            conn.commit()
        cfg = qoy_cfg()
        _qy_inv_add(inviter, int(cfg["ref_gift_feed"]), int(cfg["ref_gift_qty"]))
        st = _qy_ref_state(inviter, cfg)
        f = _qy_feed_def(cfg, cfg["ref_gift_feed"])
        bot.send_message(inviter, "👥 Do'stingiz %s boqishni boshladi!\n🌾 Sovg'a: %s ×%d\n👥 Hisobingizda: %d ta do'st (oddiy %s uchun %d ta kerak)" % (
            esc(cfg["animal"]), esc(f["name"] if f else "yem"), int(cfg["ref_gift_qty"]), st["avail"], esc(cfg["animal"]), st["cost"]["common"]),
            reply_markup=_qy_open_kb())
    except Exception:
        _logger.exception("qoy ref hisoblash")


def qoy_buy_feed(uid, item_id, qty):
    cfg = qoy_cfg()
    f = _qy_feed_def(cfg, item_id)
    qty = max(1, min(50, int(qty)))
    if not f:
        return _qy_err("bad_item")
    cost = f["price"] * qty
    if not try_charge(uid, "dollar", cost):
        return _qy_err("no_dollar", msg="Dollar yetarli emas.", need=cost)
    _qy_inv_add(uid, item_id, qty)
    return {"ok": True, "cost": cost}


def qoy_feed(uid, sid, item_id):
    cfg = qoy_cfg()
    now = time.time()
    f = _qy_feed_def(cfg, item_id)
    if not f:
        return _qy_err("bad_item")
    _qy_reap(uid, cfg, now)
    with db_lock:
        row = _qy_row(sid, uid)
        if not row:
            return _qy_err("no_sheep")
        d = _qy_sheep_def(cfg, row["type"])
        _qy_settle(row, cfg, now)
        cur.execute("SELECT qty FROM qoy_inv WHERE uid=? AND item=?", (int(uid), int(item_id)))
        q = cur.fetchone()
        if not q or q[0] <= 0:
            return _qy_err("no_feed", msg="Bu yem sizda yo'q.")
        if row["weight"] >= d["max_kg"] - 0.005:
            return _qy_err("max_weight", msg="Bu %s eng katta vaznga yetgan!" % cfg["animal"])
        if row["satiety"] >= 98.0:
            return _qy_err("full", msg="To'q. Birozdan keyin yana bering.")
        room = 100.0 - row["satiety"]
        frac = min(1.0, room / max(1.0, f["sat"]))
        diff = qoy_difficulty(row["weight"], d["max_kg"], cfg["gain_curve"])
        thr = row["thirst"]
        thirst_f = 0.35 + 0.65 * min(1.0, thr / 50.0)
        scale = d["max_kg"] / 300.0
        gain = f["kg"] * scale * diff * frac * thirst_f * float(cfg.get("gain_mult", 1.0))
        old_w = row["weight"]
        new_w = min(d["max_kg"], old_w + gain)
        new_sat = min(100.0, row["satiety"] + f["sat"])
        cur.execute("UPDATE qoy_sheep SET weight=?, satiety=?, last_fed=?, fed_total=fed_total+1, n_hungry=0, n_starve=0, ts=? WHERE id=?",
                    (new_w, new_sat, now, now, row["id"]))
        cur.execute("UPDATE qoy_inv SET qty=qty-1 WHERE uid=? AND item=?", (int(uid), int(item_id)))
        conn.commit()
    row.update(weight=new_w, satiety=new_sat, last_fed=now, ts=now)
    old_p, new_p = int(old_w / d["max_kg"] * 10), int(new_w / d["max_kg"] * 10)
    try:
        pe = _qy_pair_effect(uid, f, new_w, cfg, now)
    except Exception:
        _logger.exception("qoy juft ta'siri")
        pe = {"lamb": False}
    return {"ok": True, "lamb": pe.get("lamb", False), "gain": round(new_w - old_w, 3), "weight": round(new_w, 2),
            "milestone": new_p > old_p, "stage_up": qoy_stage(new_w, d["max_kg"]) > qoy_stage(old_w, d["max_kg"]),
            "wasted": frac < 0.999, "sheep": _qy_sheep_public(row, cfg, now), "inv": _qy_inv(uid),
            "maxed": new_w >= d["max_kg"] - 0.005}


def qoy_water(uid, sid):
    cfg = qoy_cfg()
    now = time.time()
    _qy_reap(uid, cfg, now)
    with db_lock:
        row = _qy_row(sid, uid)
        if not row:
            return _qy_err("no_sheep")
        _qy_settle(row, cfg, now)
        wait = row["last_water"] + float(cfg["water_cd_min"]) * 60 - now
        if wait > 0:
            return _qy_err("cooldown", msg="Suv hali kerak emas.", wait=int(wait))
        if row["thirst"] >= 97:
            return _qy_err("full", msg="Chanqamagan.")
        thr = min(100.0, row["thirst"] + float(cfg["water_amount"]))
        cur.execute("UPDATE qoy_sheep SET thirst=?, last_water=?, n_thirst=0 WHERE id=?", (thr, now, row["id"]))
        conn.commit()
    row.update(thirst=thr, last_water=now)
    return {"ok": True, "sheep": _qy_sheep_public(row, cfg, now)}


def qoy_rename(uid, sid, name):
    cfg = qoy_cfg()
    with db_lock:
        row = _qy_row(sid, uid)
        if not row:
            return _qy_err("no_sheep")
        nm = _qy_clean_name(name, row["name"])
        cur.execute("UPDATE qoy_sheep SET name=? WHERE id=?", (nm, row["id"]))
        conn.commit()
    return {"ok": True, "name": nm}


def qoy_set_pref(uid, body):
    _qy_user(uid)
    with db_lock:
        if "region" in body:
            rg = str(body["region"] or "")
            if rg in QY_REGIONS or rg == "":
                cur.execute("UPDATE qoy_user SET region=? WHERE uid=?", (rg, int(uid)))
        if "hide" in body:
            cur.execute("UPDATE qoy_user SET hide=? WHERE uid=?", (1 if body["hide"] else 0, int(uid)))
        if "notify" in body:
            cur.execute("UPDATE qoy_user SET notify=? WHERE uid=?", (1 if body["notify"] else 0, int(uid)))
        conn.commit()
    return {"ok": True}


# ------------------------------------------------------------------ reyting
def qoy_top(uid, kind="weight", region=""):
    cfg = qoy_cfg()
    out = []
    with db_lock:
        if kind == "region":
            cur.execute("SELECT q.region, COUNT(*), SUM(b.w) FROM qoy_user q JOIN "
                        "(SELECT uid, MAX(weight) w FROM qoy_sheep WHERE deleted=0 GROUP BY uid) b ON b.uid=q.uid "
                        "WHERE q.region!='' GROUP BY q.region")
            rows = cur.fetchall()
            res = [{"region": r[0], "players": r[1], "total": round(r[2] or 0, 1), "avg": round((r[2] or 0) / max(1, r[1]), 1)} for r in rows]
            res.sort(key=lambda x: -x["total"])
            return {"ok": True, "rows": res[:30]}
        where, args = "s.deleted=0", []
        if region:
            where += " AND q.region=?"
            args.append(region)
        cur.execute("SELECT s.uid, s.id, s.name, s.type, s.weight, q.hide, q.region FROM qoy_sheep s "
                    "LEFT JOIN qoy_user q ON q.uid=s.uid WHERE " + where + " ORDER BY s.weight DESC LIMIT 400", args)
        rows = cur.fetchall()
    seen, rank = set(), 0
    me = None
    for (u, sid, sname, typ, w, hide, rg) in rows:
        if u in seen:
            continue
        seen.add(u)
        rank += 1
        d = _qy_sheep_def(cfg, typ) or {"max_kg": 300.0, "rarity": "common"}
        try:
            owner_name = user_dict(u)["name"]
        except Exception:
            owner_name = "O'yinchi"
        row = {"rank": rank, "uid": u if u == uid else 0, "owner": ("Yashirin" if hide and u != uid else owner_name)[:22],
               "sheep": sname, "type": typ, "weight": round(w, 2), "stage": qoy_stage(w, d["max_kg"]),
               "rarity": d["rarity"], "me": u == uid, "region": rg or ""}
        if rank <= 50:
            out.append(row)
        if u == uid:
            me = row
    return {"ok": True, "rows": out, "me": me, "total": rank}


# ------------------------------------------------------------------ mini-o'yinlar va savollar
_QY_G = {}


def qoy_game_start(uid, game):
    cfg = qoy_cfg()
    if game not in QY_GAMES:
        return _qy_err("bad_game")
    lim, left = _qy_game_total(uid, cfg)
    if lim <= 0:
        return _qy_err("no_sheep", msg="O'ynash uchun avval qo'y oling.")
    if left <= 0:
        return _qy_err("limit", msg="Bugungi urinishlar tugadi (har %s uchun kuniga %d marta). Ertaga yana!" % (cfg["animal"], int(cfg["game_per_sheep"])))
    now = time.time()
    for k in [k for k, v in _QY_G.items() if now - v[2] > 900]:
        _QY_G.pop(k, None)
    tok = _qy_secrets.token_urlsafe(12)
    _QY_G[tok] = (int(uid), game, now)
    return {"ok": True, "token": tok, "left": left}


def qoy_game_end(uid, token, score):
    cfg = qoy_cfg()
    ent = _QY_G.pop(str(token), None)
    if not ent or ent[0] != int(uid):
        return _qy_err("bad_token")
    _, game, t0 = ent
    g = QY_GAMES[game]
    dur = time.time() - t0
    try:
        score = float(score)
    except Exception:
        score = 0
    score = max(0.0, min(float(g["max"]), score))
    if dur < g["min"]:
        score = min(score, 1.0)            # juda tez tugatilsa — deyarli mukofotsiz
    lim, left = _qy_game_total(uid, cfg)
    if left <= 0:
        return _qy_err("limit", msg="Bugungi urinishlar tugadi.")
    day = _qy_day()
    with db_lock:
        cur.execute("INSERT OR IGNORE INTO qoy_game (uid, day, game, n) VALUES (?,?,?,0)", (int(uid), day, game))
        cur.execute("UPDATE qoy_game SET n=n+1 WHERE uid=? AND day=? AND game=?", (int(uid), day, game))
        conn.commit()
    reward = int(round(int(cfg["game_reward"]) * min(1.0, score / g["max"])))
    if reward > 0:
        add_balance(uid, dollar=reward)
    return {"ok": True, "score": score, "reward": reward, "left": max(0, left - 1)}


QY_QUIZ = [
    ("Qurbon hayiti qaysi hijriy oyda nishonlanadi?", ["Zulhijja", "Ramazon", "Muharram", "Shavvol"], 0),
    ("Qurbon hayiti Zulhijja oyining nechanchi kuni boshlanadi?", ["10-kuni", "1-kuni", "9-kuni", "15-kuni"], 0),
    ("Arafa kuni Zulhijjaning nechanchi kuniga to'g'ri keladi?", ["9-kuni", "10-kuni", "8-kuni", "12-kuni"], 0),
    ("Qurbonlik sunnati qaysi payg'ambar nomi bilan bog'liq?", ["Ibrohim alayhissalom", "Nuh alayhissalom", "Muso alayhissalom", "Iso alayhissalom"], 0),
    ("Ibrohim alayhissalom o'g'li o'rniga nima qurbon qildi?", ["Qo'chqor", "Tuya", "Buqa", "Echki"], 0),
    ("Hayit namozi necha rakatdan iborat?", ["2 rakat", "3 rakat", "4 rakat", "1 rakat"], 0),
    ("Haj amallari qaysi shaharda ado etiladi?", ["Makka", "Madina", "Qohira", "Quddus"], 0),
    ("Ka'ba qaysi shaharda joylashgan?", ["Makka", "Madina", "Toshkent", "Istanbul"], 0),
    ("Hajda Ka'ba atrofida necha marta tavof qilinadi?", ["7 marta", "5 marta", "3 marta", "10 marta"], 0),
    ("Hajda Safo va Marva o'rtasida necha marta sa'y qilinadi?", ["7 marta", "4 marta", "9 marta", "12 marta"], 0),
    ("Hajning asosiy rukni qaysi tog'da turishdir?", ["Arafot", "Uhud", "Sinay", "Hiro"], 0),
    ("Hayitda musulmonlar bir-birini qanday tabriklaydi?", ["Hayitingiz muborak", "Xayrli tun", "Omad tilayman", "Baxtli bo'ling"], 0),
    ("Qurbonlik go'shtini bo'lish tavsiya etilgan qismlar soni?", ["Uch qism", "Ikki qism", "Besh qism", "Bir qism"], 0),
    ("Qurbon hayiti odatda necha kun davom etadi?", ["3 kun", "1 kun", "7 kun", "10 kun"], 0),
    ("Qur'onda nechta sura bor?", ["114", "99", "120", "100"], 0),
    ("Qur'onning birinchi surasi qaysi?", ["Fotiha", "Baqara", "Ixlos", "Yosin"], 0),
    ("Qur'ondagi eng uzun sura qaysi?", ["Baqara", "Fotiha", "Kavsar", "Nos"], 0),
    ("Islomning besh ustuni qatoriga kirmaydigani qaysi?", ["Sayohat", "Namoz", "Zakot", "Ro'za"], 0),
    ("Ramazon hijriy yilning nechanchi oyi?", ["9-oy", "1-oy", "12-oy", "7-oy"], 0),
    ("Zulhijja hijriy yilning nechanchi oyi?", ["12-oy", "9-oy", "1-oy", "10-oy"], 0),
    ("Hayit takbirida qaysi so'z takrorlanadi?", ["Allohu akbar", "Subhanalloh", "Alhamdulillah", "Bismillah"], 0),
    ("Zamzam suvi qaysi shaharda joylashgan?", ["Makka", "Madina", "Qohira", "Samarqand"], 0),
    ("Qo'ylar necha kameradan iborat oshqozonga ega?", ["4 ta", "1 ta", "2 ta", "6 ta"], 0),
    ("Qo'y yungidan nima tayyorlanadi?", ["Jun mato va gilam", "Shisha", "Qog'oz", "Sovun toshi"], 0),
    ("Qo'ylarning ko'rish maydoni qanday?", ["Deyarli 270° gacha keng", "Juda tor, faqat old", "Faqat qora-oq 90°", "Ko'rishmaydi"], 0),
    ("Qo'ylar bir-birini nimasidan taniy oladi?", ["Yuzidan", "Faqat ovozidan", "Faqat hididan", "Tanimaydi"], 0),
    ("Qo'ylar o'rtacha necha yil yashaydi?", ["10–12 yil", "1–2 yil", "40 yil", "3–4 oy"], 0),
    ("Qo'ylarning ko'z qorachig'i qanday shaklda?", ["Yotiq to'rtburchak", "Dumaloq", "Uchburchak", "Yulduzsimon"], 0),
    ("O'zbekistonda mashhur qorako'l zotini qaysi hayvon beradi?", ["Qo'y", "Echki", "Sigir", "Tuya"], 0),
    ("Qo'y qanday ovoz chiqaradi?", ["Ma-a", "Mu-u", "Vov", "Miyov"], 0),
    ("Qo'y bolasi nima deb ataladi?", ["Qo'zichoq", "Buzoq", "Toychoq", "Echkichak"], 0),
    ("Eng ko'p kavshanadigan hayvon turi qaysi?", ["Qo'y", "Mushuk", "Tovuq", "It"], 0),
]


def qoy_quiz_get(uid):
    cfg = qoy_cfg()
    day = _qy_day()
    st = _qy_quiz_state(uid, cfg)
    rnd = _qy_random.Random("%s-%s" % (day, uid))
    ids = list(range(len(QY_QUIZ)))
    rnd.shuffle(ids)
    ids = ids[:int(cfg["quiz_per_day"])]
    with db_lock:
        cur.execute("SELECT qid FROM qoy_quiz WHERE uid=? AND day=?", (int(uid), day))
        done = {r[0] for r in cur.fetchall()}
    qs = []
    for qid in ids:
        if qid in done:
            continue
        q, opts, ans = QY_QUIZ[qid]
        order = list(range(len(opts)))
        _qy_random.Random("%s-%s-%s" % (day, uid, qid)).shuffle(order)
        qs.append({"qid": qid, "q": q, "opts": [opts[i] for i in order]})
        break          # bir vaqtda bitta savol — javobdan keyin keyingisi so'raladi
    return {"ok": True, "question": qs[0] if qs else None, "state": st, "reward": int(cfg["quiz_reward"])}


def qoy_quiz_answer(uid, qid, text):
    cfg = qoy_cfg()
    day = _qy_day()
    try:
        qid = int(qid)
        q, opts, ans = QY_QUIZ[qid]
    except Exception:
        return _qy_err("bad_q")
    right = opts[ans]
    ok = 1 if str(text) == right else 0
    with db_lock:
        cur.execute("SELECT COUNT(*) FROM qoy_quiz WHERE uid=? AND day=?", (int(uid), day))
        if cur.fetchone()[0] >= int(cfg["quiz_per_day"]):
            return _qy_err("limit", msg="Bugungi savollar tugadi.")
        cur.execute("INSERT OR IGNORE INTO qoy_quiz (uid, day, qid, ok) VALUES (?,?,?,?)", (int(uid), day, qid, ok))
        fresh = cur.rowcount > 0
        conn.commit()
    reward = int(cfg["quiz_reward"]) if (ok and fresh) else 0
    if reward:
        add_balance(uid, dollar=reward)
    return {"ok": True, "correct": bool(ok), "answer": right, "reward": reward, "state": _qy_quiz_state(uid, cfg)}


# ------------------------------------------------------------------ rasmlar
_QY_ASSET_RE = re.compile(r"^[a-z0-9_]{1,40}\.(webp|png|jpg|jpeg)$")
_QY_MEM = {"ver": 0}


def _qy_asset_ver():
    return int(_QY_MEM.get("ver", 0)) or 1


def _qy_bump_assets():
    _QY_MEM["ver"] = int(time.time())


def _qy_find_dir():
    base = os.path.dirname(os.path.abspath(__file__))
    for d in (os.path.join(base, QY_ASSET_DIR_NAME), os.path.join(os.getcwd(), QY_ASSET_DIR_NAME)):
        if os.path.isdir(d):
            return d
    return None


def qoy_asset(name):
    """(bytes, mime) yoki None. Avval bazadagi (egasi yuklagan), so'ng fayldagi rasm."""
    if not _QY_ASSET_RE.match(name):
        return None
    slot = name.rsplit(".", 1)[0]
    with db_lock:
        cur.execute("SELECT mime, data FROM qoy_assets WHERE slot=?", (slot,))
        r = cur.fetchone()
    if r:
        return bytes(r[1]), r[0]
    d = _qy_find_dir()
    if d:
        p = os.path.join(d, name)
        if os.path.isfile(p):
            with open(p, "rb") as f:
                return f.read(), (_qy_mt.guess_type(p)[0] or "image/webp")
        # kengaytma boshqacha bo'lsa (override .png, fayl .webp)
        for ext in ("webp", "png", "jpg"):
            p = os.path.join(d, slot + "." + ext)
            if os.path.isfile(p):
                with open(p, "rb") as f:
                    return f.read(), (_qy_mt.guess_type(p)[0] or "image/webp")
    return None


QY_SLOTS_HELP = ("sheep_<bosqich 1-3>_<tur raqami> (masalan sheep_2_3), feed_<raqam 1-12>, bg_night, bg_fg")


# ------------------------------------------------------------------ majburiy kanal (faqat qo'y o'yini uchun)
_QY_SUB_CACHE = {}


def _qy_missing(uid, cfg=None):
    cfg = cfg or qoy_cfg()
    chs = cfg.get("channels") or []
    if not chs:
        return []
    try:
        if is_owner(uid):
            return []
    except Exception:
        pass
    miss, now = [], time.time()
    for ch in chs:
        k = (int(uid), ch.get("id"))
        if _QY_SUB_CACHE.get(k, 0) > now:
            continue
        try:
            m = bot.get_chat_member(ch["id"], int(uid))
            st = m.status
            ok = st in ("member", "administrator", "creator") or (st == "restricted" and getattr(m, "is_member", True))
        except Exception as e:
            _logger.warning("qoy: kanal tekshirib bo'lmadi %s: %s", ch.get("id"), e)
            ok = True          # kanalda bot admin emas va h.k. — o'yinni to'smaymiz
        if ok:
            _QY_SUB_CACHE[k] = now + 120
        else:
            miss.append({"title": ch.get("title", "Kanal"), "url": ch.get("url", "")})
    return miss


# ------------------------------------------------------------------ juft toping
def qoy_pair_join(inviter, joiner):
    cfg = qoy_cfg()
    if inviter == joiner or not inviter:
        return False, "Bu sizning o'z havolangiz."
    if _qy_partner_row(inviter):
        return False, "Bu o'yinchining juftligi allaqachon bor."
    if _qy_partner_row(joiner):
        return False, "Sizda juft bor. Avval ajrashing (ilovada: Yana → Juft)."
    if not _qy_rows(inviter):
        return False, "Taklif qilgan o'yinchida hali %s yo'q." % cfg["animal"]
    if not _qy_rows(joiner):
        return False, "Avval o'z %singizni oling: ilovani oching." % cfg["animal"]
    now = time.time()
    with db_lock:
        cur.execute("INSERT OR REPLACE INTO qoy_pair (uid, partner, ts, lamb_ts) VALUES (?,?,?,0)", (int(inviter), int(joiner), now))
        cur.execute("INSERT OR REPLACE INTO qoy_pair (uid, partner, ts, lamb_ts) VALUES (?,?,?,0)", (int(joiner), int(inviter), now))
        conn.commit()
    return True, ""


def qoy_pair_leave(uid):
    r = _qy_partner_row(uid)
    if not r:
        return _qy_err("no_pair")
    with db_lock:
        cur.execute("DELETE FROM qoy_pair WHERE uid IN (?,?)", (int(uid), int(r[0])))
        conn.commit()
    return {"ok": True}


def _qy_pair_effect(uid, f, my_w, cfg, now):
    """Biri yem bersa, juftining eng och qo'yi ham qisman to'yadi; ikkalasi katta bo'lsa qo'zichoq tug'iladi."""
    out = {"lamb": False}
    r = _qy_partner_row(uid)
    if not r:
        return out
    pid, ts, lamb_ts = r
    prow = _qy_rows(pid)
    if not prow:
        return out
    for x in prow:
        _qy_settle(x, cfg, now)
    tgt = min(prow, key=lambda z: z["satiety"])
    ns = min(100.0, tgt["satiety"] + float(f["sat"]) * float(cfg["pair_feed_share"]))
    with db_lock:
        cur.execute("UPDATE qoy_sheep SET satiety=?, last_fed=?, n_hungry=0, n_starve=0 WHERE id=?", (ns, now, tgt["id"]))
        conn.commit()
    birth = float(cfg["pair_birth_kg"])
    mine = _qy_rows(uid)
    if (my_w >= birth and max(z["weight"] for z in prow) >= birth and len(mine) < int(cfg["max_sheep"])
            and now - lamb_ts >= float(cfg["pair_lamb_days"]) * 86400):
        commons = [x["id"] for x in cfg["sheep"] if x.get("rarity", "common") == "common"] or [cfg["sheep"][0]["id"]]
        sid = _qy_create_sheep(uid, _qy__qy_random.choice(commons), "Qo'zichoq", cfg)
        with db_lock:
            cur.execute("UPDATE qoy_sheep SET weight=1.0 WHERE id=?", (sid,))
            cur.execute("UPDATE qoy_pair SET lamb_ts=? WHERE uid IN (?,?)", (now, int(uid), int(pid)))
            conn.commit()
        out["lamb"] = True
        try:
            bot.send_message(pid, "🍼 Juftingiz bilan qo'zichoq tug'ildi! U juftingizning qo'rasida (1 kg).")
        except Exception:
            pass
    return out


def _qy_pair_invite(message, inviter, cfg):
    uid = message.from_user.id
    if not inviter or inviter == uid:
        bot.send_message(message.chat.id, "💞 Bu sizning o'z havolangiz. Uni sevgilingizga yoki do'stingizga yuboring.", reply_markup=_qy_open_kb())
        return True
    try:
        iname = user_dict(inviter)["name"]
    except Exception:
        iname = "O'yinchi"
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("✅ Qo'shilish", callback_data="qp|ok|%d" % inviter),
           types.InlineKeyboardButton("❌ Yo'q", callback_data="qp|no|0"))
    bot.send_message(message.chat.id, "💞 <b>%s</b> sizni %s birga boqishga taklif qildi.\n\n"
                     "🌾 Biringiz yem bersangiz, ikkalangizning %singiz ham to'yadi\n"
                     "🍼 Ikkalasi %d kg dan oshsa, qo'zichoq tug'iladi" % (esc(iname), esc(cfg["animals"]), esc(cfg["animal"]), int(cfg["pair_birth_kg"])),
                     reply_markup=kb)
    return True


@bot.callback_query_handler(func=lambda c: (c.data or "").startswith("qp|"))
def cb_qoy_pair(call):
    parts = call.data.split("|")
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass
    chat, mid = call.message.chat.id, call.message.message_id
    if parts[1] == "no":
        try:
            bot.edit_message_text("Bekor qilindi.", chat, mid)
        except Exception:
            pass
        return
    inviter, joiner = int(parts[2]), call.from_user.id
    ok, msg = qoy_pair_join(inviter, joiner)
    try:
        if ok:
            bot.edit_message_text("💞 Juft tayyor! Endi %s birga boqasiz." % esc(qoy_cfg()["animals"]), chat, mid, reply_markup=_qy_open_kb())
            bot.send_message(inviter, "💞 <b>%s</b> juftlikka qo'shildi! Endi birga boqasiz." % esc(call.from_user.first_name or "Do'st"), reply_markup=_qy_open_kb())
        else:
            bot.edit_message_text("❌ " + msg, chat, mid, reply_markup=_qy_open_kb())
    except Exception:
        _logger.exception("qoy juft callback")


# ------------------------------------------------------------------ do'stdan yem so'rash
def _qy_share_url(link, text):
    return "https://t.me/share/url?url=%s&text=%s" % (_qy_quote(link, safe=""), _qy_quote(text, safe=""))


def _qy_help_offer(message, req, sid, cfg):
    uid = message.from_user.id
    row = _qy_row(sid, req) if req else None
    if not row:
        bot.send_message(message.chat.id, "🐑 Bu %s topilmadi." % esc(cfg["animal"]), reply_markup=_qy_open_kb())
        return True
    if req == uid:
        bot.send_message(message.chat.id, "🙏 Bu sizning o'z so'rovingiz. Havolani do'stingizga yuboring.", reply_markup=_qy_open_kb())
        return True
    now = time.time()
    _, sat, thr = _qy_tick_vals(row, cfg, now)
    try:
        rname = user_dict(req)["name"]
    except Exception:
        rname = "Do'st"
    inv = _qy_inv(uid)
    kb = types.InlineKeyboardMarkup(row_width=1)
    for f in cfg["feed"]:
        q = inv.get(int(f["id"]), 0)
        if q > 0:
            kb.add(types.InlineKeyboardButton("🌾 %s ×%d" % (f["name"], q), callback_data="qf|%d|%d|%d" % (req, sid, int(f["id"]))))
    note = ""
    if not inv:
        note = "\n\n<i>Sizda yem yo'q. O'z yemingiz bo'lsa, shu yerda berishingiz mumkin.</i>"
    kb.add(types.InlineKeyboardButton("🙅 Rahmat, hozir yo'q", callback_data="qf|no|0|0"))
    kb.add(types.InlineKeyboardButton("🐑 Fermaga kirish", web_app=types.WebAppInfo(url=_qy_url())))
    bot.send_message(message.chat.id, "🙏 <b>%s</b> sizdan yem so'rayapti.\n%s <b>%s</b> %d%% to'q.\n\n"
                     "Xohlasangiz, o'z zaxirangizdagi yemni bering (yem sizdan ketadi, unga o'tadi). Majburiy emas.%s" % (
                         esc(rname), esc(cfg["animal"]), esc(row["name"]), int(sat), note), reply_markup=kb)
    return True


@bot.callback_query_handler(func=lambda c: (c.data or "").startswith("qf|"))
def cb_qoy_help(call):
    parts = call.data.split("|")
    giver = call.from_user.id
    chat, mid = call.message.chat.id, call.message.message_id
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass
    if parts[1] == "no":
        try:
            bot.edit_message_text("Mayli 🙂", chat, mid)
        except Exception:
            pass
        return
    cfg = qoy_cfg()
    try:
        req, sid, item = int(parts[1]), int(parts[2]), int(parts[3])
    except Exception:
        return
    if req == giver:
        return
    day = _qy_day()
    with db_lock:
        cur.execute("INSERT OR IGNORE INTO qoy_help (day, giver, n) VALUES (?,?,0)", (day, giver))
        cur.execute("UPDATE qoy_help SET n=n+1 WHERE day=? AND giver=? AND n<?", (day, giver, int(cfg["help_daily_max"])))
        okq = cur.rowcount > 0
        if okq:
            cur.execute("UPDATE qoy_inv SET qty=qty-1 WHERE uid=? AND item=? AND qty>0", (giver, item))
            okq = cur.rowcount > 0
            if not okq:
                cur.execute("UPDATE qoy_help SET n=n-1 WHERE day=? AND giver=?", (day, giver))
        conn.commit()
    if not okq:
        try:
            bot.edit_message_text("❌ Bugun yetarlicha yem berdingiz yoki bu yem sizda qolmagan.", chat, mid)
        except Exception:
            pass
        return
    # yem do'stga ko'chadi (ikkalasida qolmaydi) va darhol qo'yga beriladi
    _qy_inv_add(req, item, 1)
    r = qoy_feed(req, sid, item)
    if not r.get("ok"):
        _qy_inv_add(req, item, -1)
        _qy_inv_add(giver, item, 1)
        with db_lock:
            cur.execute("UPDATE qoy_help SET n=MAX(0,n-1) WHERE day=? AND giver=?", (day, giver))
            conn.commit()
        try:
            bot.edit_message_text("❌ %s Yem qaytarildi." % esc(r.get("msg") or "Hozir berib bo'lmadi."), chat, mid)
        except Exception:
            pass
        return
    f = _qy_feed_def(cfg, item)
    try:
        bot.edit_message_text("✅ Yem berildi: %s. Rahmat! 🐑" % esc(f["name"] if f else "yem"), chat, mid, reply_markup=_qy_open_kb())
        bot.send_message(req, "🙏 <b>%s</b> qo'yingizga yem berdi: %s (+%.2f kg)" % (esc(call.from_user.first_name or "Do'st"), esc(f["name"] if f else "yem"), r.get("gain", 0)), reply_markup=_qy_open_kb())
    except Exception:
        pass


# ------------------------------------------------------------------ story ulashish
_QY_STORY = {}


def qoy_story_start(uid):
    day = _qy_day()
    with db_lock:
        cur.execute("SELECT 1 FROM qoy_story WHERE uid=? AND day=?", (int(uid), day))
        if cur.fetchone():
            return _qy_err("done", msg="Bugungi mukofot olingan.")
    _QY_STORY[int(uid)] = time.time()
    return {"ok": True, "reward": int(qoy_cfg()["story_reward"])}


def qoy_story_claim(uid):
    cfg = qoy_cfg()
    t0 = _QY_STORY.pop(int(uid), 0)
    if not t0 or time.time() - t0 < 4:
        return _qy_err("early", msg="Avval ulashing.")
    day = _qy_day()
    with db_lock:
        cur.execute("INSERT OR IGNORE INTO qoy_story (uid, day) VALUES (?,?)", (int(uid), day))
        fresh = cur.rowcount > 0
        conn.commit()
    if not fresh:
        return _qy_err("done", msg="Bugungi mukofot olingan.")
    rw = int(cfg["story_reward"])
    if rw > 0:
        add_balance(uid, dollar=rw)
    return {"ok": True, "reward": rw}


# ------------------------------------------------------------------ HTTP
def _qy_auth(h, init_data):
    tg = _verify_telegram_webapp_init_data(init_data or "")
    if tg is None or "id" not in tg:
        h._send_json({"ok": False, "error": "invalid_init_data"}, status=401)
        return None
    uid = int(tg["id"])
    try:
        if is_banned(uid):
            h._send_json({"ok": False, "error": "banned"}, status=403)
            return None
    except Exception:
        pass
    return uid, tg


_QY_RATE = {}


def _qy_rate(uid, limit=40, window=10.0):
    now = time.time()
    dq = _QY_RATE.setdefault(uid, [])
    while dq and now - dq[0] > window:
        dq.pop(0)
    if len(dq) >= limit:
        return False
    dq.append(now)
    return True


def _qy_send_bytes(h, data, mime, cache="public, max-age=86400"):
    h.send_response(200)
    h.send_header("Content-Type", mime)
    h.send_header("Cache-Control", cache)
    h.send_header("Access-Control-Allow-Origin", "*")
    h.send_header("Content-Length", str(len(data)))
    h.end_headers()
    h.wfile.write(data)


def qoy_route_get(h, parsed):
    p = parsed.path
    if p == "/qoy" or p == "/qoy/":
        try:
            _dbq = _appfile_get(QY_HTML_NAME) if "_appfile_get" in globals() else None
        except Exception:
            _dbq = None
        if _dbq:
            http_send_html(h, _dbq)
            return True
        base = os.path.dirname(os.path.abspath(__file__))
        for d in (base, os.getcwd()):
            fp = os.path.join(d, QY_HTML_NAME)
            if os.path.isfile(fp):
                with open(fp, "rb") as f:
                    http_send_html(h, f.read())
                return True
        _logger.error("qoy.html topilmadi: %s", base)
        h._send_json({"error": "app_file_missing"}, status=404)
        return True
    if p.startswith("/qoy/a/"):
        a = qoy_asset(p[len("/qoy/a/"):])
        if not a:
            h.send_response(404)
            h.send_header("Access-Control-Allow-Origin", "*")
            h.end_headers()
            return True
        _qy_send_bytes(h, a[0], a[1], "public, max-age=2592000, immutable")
        return True
    if p.startswith("/api/qoy/"):
        qs = parse_qs(parsed.query)
        au = _qy_auth(h, (qs.get("init_data") or [""])[0])
        if not au:
            return True
        uid, tg = au
        if not _qy_rate(uid):
            h._send_json({"ok": False, "error": "rate"}, status=429)
            return True
        if not qoy_on():
            h._send_json({"ok": False, "error": "off", "msg": "Bayram bo'limi hozir yopiq."})
            return True
        miss = _qy_missing(uid)
        if miss:
            h._send_json({"ok": False, "error": "need_sub", "need_sub": miss})
            return True
        try:
            if p == "/api/qoy/state":
                h._send_json(qoy_state(uid, tg.get("first_name")))
            elif p == "/api/qoy/top":
                h._send_json(qoy_top(uid, (qs.get("kind") or ["weight"])[0], (qs.get("region") or [""])[0]))
            elif p == "/api/qoy/quiz":
                h._send_json(qoy_quiz_get(uid))
            else:
                h._send_json({"ok": False, "error": "not_found"}, status=404)
        except Exception:
            _logger.exception("qoy GET %s", p)
            h._send_json({"ok": False, "error": "server"}, status=500)
        return True
    return False


def qoy_route_post(h, path, body):
    if not path.startswith("/api/qoy/"):
        return False
    au = _qy_auth(h, body.get("init_data"))
    if not au:
        return True
    uid, tg = au
    if not _qy_rate(uid):
        h._send_json({"ok": False, "error": "rate"}, status=429)
        return True
    if not qoy_on():
        h._send_json({"ok": False, "error": "off", "msg": "Bayram bo'limi hozir yopiq."})
        return True
    miss = _qy_missing(uid)
    if miss:
        h._send_json({"ok": False, "error": "need_sub", "need_sub": miss})
        return True
    try:
        user_dict(uid, tg.get("first_name"))
        a = path[len("/api/qoy/"):]
        if a == "create":
            r = qoy_create(uid, body.get("type"), body.get("name"), "friends" if body.get("pay") == "friends" else "diamond")
        elif a == "buy_feed":
            r = qoy_buy_feed(uid, body.get("item"), body.get("qty", 1))
        elif a == "feed":
            r = qoy_feed(uid, body.get("sheep"), body.get("item"))
        elif a == "water":
            r = qoy_water(uid, body.get("sheep"))
        elif a == "rename":
            r = qoy_rename(uid, body.get("sheep"), body.get("name"))
        elif a == "pref":
            r = qoy_set_pref(uid, body)
        elif a == "game_start":
            r = qoy_game_start(uid, body.get("game"))
        elif a == "game_end":
            r = qoy_game_end(uid, body.get("token"), body.get("score"))
        elif a == "revive":
            r = qoy_revive(uid, body.get("sheep"))
        elif a == "new_lamb":
            r = qoy_new_lamb(uid, body.get("sheep"))
        elif a == "pair_leave":
            r = qoy_pair_leave(uid)
        elif a == "story_start":
            r = qoy_story_start(uid)
        elif a == "story_claim":
            r = qoy_story_claim(uid)
        elif a == "quiz_answer":
            r = qoy_quiz_answer(uid, body.get("qid"), body.get("answer"))
        else:
            h._send_json({"ok": False, "error": "not_found"}, status=404)
            return True
        h._send_json(r)
    except Exception:
        _logger.exception("qoy POST %s", path)
        h._send_json({"ok": False, "error": "server"}, status=500)
    return True


# ------------------------------------------------------------------ bot: /qoy, deep-link, xabarnoma
def _qy_url():
    return wg_base_url() + "/qoy" if "wg_base_url" in globals() else "/qoy"


def _qy_open_kb(ask_uid=None, sid=None):
    cfg = qoy_cfg()
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🐑 " + cfg["title"] + " — fermaga kirish", web_app=types.WebAppInfo(url=_qy_url())))
    if ask_uid and sid:
        link = "https://t.me/%s?start=qoyf_%d_%d" % (_wg_bot_username(), ask_uid, sid)
        kb.add(types.InlineKeyboardButton("🙏 Do'stdan yem so'rash", url=_qy_share_url(link, "🐑 Qo'yim och qoldi! Yem bera olasizmi? 🌾")))
    return kb


def qoy_handle_start(message, payload):
    """/start qoy | qoy_<taklif qiluvchi> | qoyp_<juft taklifi> | qoyf_<so'rovchi>_<qo'y>."""
    uid, chat = message.from_user.id, message.chat.id
    if not qoy_on():
        bot.send_message(chat, "🐑 Bayram bo'limi hozir yopiq.")
        return True
    cfg = qoy_cfg()
    try:
        if payload.startswith("qoyp_"):
            return _qy_pair_invite(message, int(payload.split("_", 1)[1]), cfg)
        if payload.startswith("qoyf_"):
            pp = payload.split("_")
            return _qy_help_offer(message, int(pp[1]), int(pp[2]), cfg)
    except Exception:
        _logger.exception("qoy start payload")
    try:
        inviter = int(payload.split("_", 1)[1]) if "_" in payload else 0
    except Exception:
        inviter = 0
    if inviter and inviter != uid and not _qy_rows(uid):
        with db_lock:
            cur.execute("SELECT 1 FROM qoy_ref WHERE invitee=?", (uid,))
            if not cur.fetchone():
                cur.execute("INSERT INTO qoy_ref (invitee, inviter, ts) VALUES (?,?,?)", (uid, inviter, time.time()))
                conn.commit()
    bot.send_message(chat, "🐑 <b>%s</b>\n\nO'z %s(ngiz)ni boqing, yem bering, suv bering, vazn oshiring va reytingda ko'tariling.\n"
                     "💎 %s almazga yoki do'st taklif qilib olinadi, 🌾 yem dollarga. Birinchi %s — bepul!" % (
                         esc(cfg["title"]), esc(cfg["animal"]), esc(cfg["animals"]), esc(cfg["animal"])),
                     reply_markup=_qy_open_kb())
    return True


@bot.message_handler(commands=["qoy", "ferma", "qurbon"])
def cmd_qoy(message):
    maybe_capture_owner(message.from_user)
    if message.chat.type != "private":
        bot.reply_to(message, "🐑 Shaxsiy chatda oching: @%s" % _wg_bot_username())
        return
    if is_owner(message.from_user.id):
        _qy_panel_main(message.chat.id)
        return
    qoy_handle_start(message, "qoy")


def _qy_is_quiet(now):
    h = time.gmtime(now + QY_TZ_OFFSET).tm_hour
    return h >= 22 or h < 7


def _qy_notify_pass():
    cfg = qoy_cfg()
    if not qoy_on() or not int(cfg["notify"]):
        return 0
    now = time.time()
    if _qy_is_quiet(now):
        return 0
    cd = float(cfg["notify_cooldown_h"]) * 3600
    sent = 0
    day = _qy_day(now)
    try:
        with db_lock:
            cur.execute("SELECT s.id, s.uid FROM qoy_sheep s WHERE s.deleted=0 AND s.last_fed < ?", (now - _qy_die_s(cfg),))
            _victims = cur.fetchall()
        for _sid, _uid in _victims:
            _r = _qy_row(_sid)
            if not _r or not _qy_kill(_r, cfg):
                continue
            with db_lock:
                cur.execute("SELECT notify FROM qoy_user WHERE uid=?", (_uid,))
                _n = cur.fetchone()
            if _n and _n[0]:
                _d = _qy_sheep_def(cfg, _r["type"]) or {"rarity": "common"}
                try:
                    bot.send_message(_uid, "💀 <b>%s</b> ochlikdan o'lib qoldi." % esc(_r["name"]),
                                     reply_markup=_qy_death_kb(_sid, _qy_revive_cost(cfg, _d["rarity"])))
                except Exception:
                    pass
                time.sleep(0.06)
    except Exception:
        _logger.exception("qoy o'lim tekshiruvi")
    with db_lock:
        cur.execute("SELECT s.id, s.uid, s.name FROM qoy_sheep s JOIN qoy_user q ON q.uid=s.uid "
                    "WHERE s.deleted=0 AND q.notify=1 AND (q.notif_day!=? OR q.notif_cnt<?) ORDER BY s.uid, s.id", (day, int(cfg["notify_day_max"])))
        cand = cur.fetchall()
    done_users = set()
    for sid, uid, sname in cand:
        if uid in done_users:
            continue
        row = _qy_row(sid)
        if not row:
            continue
        w, sat, thr = _qy_tick_vals(row, cfg, now)
        since = now - row["last_fed"]
        starve_s = float(cfg["starve_days"]) * 86400
        kind, text = None, None
        nm = esc(sname)
        die_s = _qy_die_s(cfg)
        if since > die_s - 6 * 3600 and now - row["n_starve"] > 3 * 3600:
            kind = "n_starve"
            text = "🚨 <b>%s</b> juda och! 6 soat ichida yem bermasangiz, o'lib qoladi." % nm
        elif since > starve_s - 86400 * 2 and now - row["n_starve"] > cd * 2:
            days = int(since // 86400)
            kind = "n_starve"
            text = ("😢 <b>%s:</b> %d kundan beri ovqat yo'q… Qornim juda och, ozib ketyapman. Iltimos, yem bering!" % (nm, days)
                    if since > starve_s else
                    "😟 <b>%s:</b> %d kundan beri yemadim. Yana bir-ikki kundan keyin och qolaman. Yem bering!" % (nm, days))
        elif sat <= 12 and now - row["n_hungry"] > cd:
            kind = "n_hungry"
            text = "🌾 <b>%s:</b> Qornim och, egam! Menga yem bersangiz katta bo'laman 🐑" % nm
        elif thr <= 8 and now - row["n_thirst"] > cd:
            kind = "n_thirst"
            text = "💧 <b>%s:</b> Chanqadim… Bir paqir suv bering, iltimos!" % nm
        if not kind:
            continue
        try:
            bot.send_message(uid, text, reply_markup=_qy_open_kb(uid, sid if kind in ("n_hungry", "n_starve") else None))
            with db_lock:
                cur.execute("UPDATE qoy_sheep SET %s=? WHERE id=?" % kind, (now, sid))
                cur.execute("UPDATE qoy_user SET notif_cnt=CASE WHEN notif_day=? THEN notif_cnt+1 ELSE 1 END, notif_day=? WHERE uid=?", (day, day, uid))
                conn.commit()
            sent += 1
            done_users.add(uid)
        except Exception as e:
            es = str(e)
            if "403" in es or "blocked" in es or "deactivated" in es or "chat not found" in es:
                with db_lock:
                    cur.execute("UPDATE qoy_user SET notify=0 WHERE uid=?", (uid,))
                    conn.commit()
            done_users.add(uid)
        time.sleep(0.06)
    return sent


def _qy_notify_loop():
    time.sleep(120)
    while True:
        try:
            _qy_notify_pass()
        except Exception:
            _logger.exception("qoy xabarnoma sikli")
        time.sleep(600)


def start_qoy_loop():
    threading.Thread(target=_qy_notify_loop, daemon=True, name="qoy_notify").start()


# ------------------------------------------------------------------ egasi paneli (/qoy)
_QY_SCALARS = [
    ("title", "Bayram nomi (sarlavha)", "str"), ("animal", "Hayvon (birlik)", "str"), ("animals", "Hayvonlar (ko'plik)", "str"),
    ("holiday", "Bayram", "str"), ("free_first", "Birinchi hayvon bepul (1/0)", "int"), ("max_sheep", "Qo'rada maks. soni", "int"),
    ("decay_hours", "To'qlik tugash vaqti (soat)", "float"), ("thirst_hours", "Chanqash vaqti (soat)", "float"),
    ("starve_days", "Och qolish (kun)", "int"), ("starve_loss_pct", "Och qolganda kunlik yo'qotish %", "float"),
    ("gain_mult", "Vazn olish tezligi (×)", "float"), ("gain_curve", "Qiyinlashish darajasi (1–3)", "float"), ("price_mult", "Yem narxi ko'paytiruvchisi", "float"),
    ("water_cd_min", "Suv oralig'i (daqiqa)", "int"), ("water_amount", "Suv berilishi (%)", "int"),
    ("game_per_sheep", "O'yin: har qo'yga kuniga necha marta", "int"), ("game_reward", "O'yin maks. mukofot ($)", "int"),
    ("quiz_per_day", "Kunlik savollar soni", "int"), ("quiz_reward", "To'g'ri javob mukofoti ($)", "int"),
    ("ref_cost_common", "Oddiy qo'y: do'stlar soni", "int"), ("ref_cost_epic", "Epik qo'y: do'stlar soni", "int"), ("ref_cost_legendary", "Afsonaviy qo'y: do'stlar soni", "int"),
    ("die_extra_days", "O'lish: och qolgach yana necha kun", "int"), ("revive_cost_common", "Tiriltirish narxi — oddiy ($)", "int"),
    ("revive_cost_epic", "Tiriltirish narxi — epik ($)", "int"), ("revive_cost_legendary", "Tiriltirish narxi — afsonaviy ($)", "int"),
    ("pair_birth_kg", "Juft: qo'zichoq tug'ilish vazni (kg)", "float"), ("pair_lamb_days", "Juft: qo'zichoq oralig'i (kun)", "int"), ("story_reward", "Story ulashish mukofoti ($)", "int"),
    ("help_daily_max", "Do'stga yem berish: kuniga maks.", "int"), ("notify", "Hayvondan xabarlar (1/0)", "int"),
]


def _qy_panel_main(chat_id, edit=None):
    cfg = qoy_cfg()
    with db_lock:
        cur.execute("SELECT COUNT(DISTINCT uid), COUNT(*), COALESCE(SUM(weight),0), COALESCE(MAX(weight),0) FROM qoy_sheep WHERE deleted=0")
        pl, sh, tw, mx = cur.fetchone()
    txt = ("🐑 <b>%s — boshqaruv paneli</b>\n\nHolat: %s\n👥 O'yinchilar: %d · 🐑 %s: %d\n⚖️ Jami vazn: %.0f kg · eng og'iri: %.1f kg\n\n"
           "Hamma narsani shu yerdan o'zgartirasiz — kod yozish shart emas." % (
               esc(cfg["title"]), "🟢 YOQILGAN" if int(cfg["on"]) else "🔴 O'CHIRILGAN", pl, esc(cfg["animals"]), sh, tw, mx))
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(types.InlineKeyboardButton("🔴 O'chirish" if int(cfg["on"]) else "🟢 Yoqish", callback_data="qy|tog"))
    kb.add(types.InlineKeyboardButton("⚙️ Sozlamalar", callback_data="qy|set"),
           types.InlineKeyboardButton("🐑 Hayvonlar", callback_data="qy|sh"))
    kb.add(types.InlineKeyboardButton("🌾 Yemlar", callback_data="qy|fd"),
           types.InlineKeyboardButton("🖼 Rasmlar", callback_data="qy|img"))
    kb.add(types.InlineKeyboardButton("🏆 Mukofot to'lash", callback_data="qy|pay"),
           types.InlineKeyboardButton("🔔 Xabar testi", callback_data="qy|ntest"))
    kb.add(types.InlineKeyboardButton("📢 Majburiy kanal (%d)" % len(cfg.get("channels") or []), callback_data="qy|ch"))
    kb.add(types.InlineKeyboardButton("📊 Fermalar", callback_data="qy|stat|0"),
           types.InlineKeyboardButton("🔗 Kim kimni olib kirgan", callback_data="qy|refs|0"))
    kb.add(types.InlineKeyboardButton("🎮 Ochish", web_app=types.WebAppInfo(url=_qy_url())))
    if edit:
        try:
            bot.edit_message_text(txt, chat_id, edit, reply_markup=kb)
            return
        except Exception:
            pass
    bot.send_message(chat_id, txt, reply_markup=kb)


def _qy_ask(chat_id, prompt, handler):
    m = bot.send_message(chat_id, prompt + "\n\n<i>Bekor qilish: /bekor</i>")
    bot.register_next_step_handler(m, handler)


def _qy_cancelled(message):
    if (message.text or "").strip().lower() in ("/bekor", "/cancel"):
        bot.send_message(message.chat.id, "Bekor qilindi.")
        _qy_panel_main(message.chat.id)
        return True
    return False


def _qy_conv(val, kind):
    if kind == "int":
        return int(float(val))
    if kind == "float":
        return float(val.replace(",", "."))
    return str(val).strip()[:60]


@bot.callback_query_handler(func=lambda c: (c.data or "").startswith("qy|"))
def cb_qoy_panel(call):
    if not is_owner(call.from_user.id):
        bot.answer_callback_query(call.id, "Faqat bot egasi uchun.", show_alert=True)
        return
    parts = call.data.split("|")
    act = parts[1]
    chat, mid = call.message.chat.id, call.message.message_id
    cfg = qoy_cfg()
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass
    if act == "main":
        _qy_panel_main(chat, mid)
    elif act == "tog":
        qoy_cfg_save({"on": 0 if int(cfg["on"]) else 1})
        _qy_panel_main(chat, mid)
    elif act == "set":
        kb = types.InlineKeyboardMarkup(row_width=1)
        lines = ["⚙️ <b>Sozlamalar</b> — o'zgartirish uchun bosing:\n"]
        for i, (k, label, kind) in enumerate(_QY_SCALARS):
            lines.append("• %s: <b>%s</b>" % (label, esc(cfg[k])))
            kb.add(types.InlineKeyboardButton("✏️ " + label, callback_data="qy|sv|%d" % i))
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|main"))
        bot.edit_message_text("\n".join(lines), chat, mid, reply_markup=kb)
    elif act == "sv":
        i = int(parts[2])
        k, label, kind = _QY_SCALARS[i]

        def got(m, k=k, kind=kind, label=label):
            if _qy_cancelled(m):
                return
            try:
                v = _qy_conv(m.text or "", kind)
                if kind != "str" and v < 0:
                    raise ValueError
                qoy_cfg_save({k: v})
                bot.send_message(m.chat.id, "✅ %s: <b>%s</b>" % (label, esc(v)))
            except Exception:
                bot.send_message(m.chat.id, "❌ Noto'g'ri qiymat.")
            _qy_panel_main(m.chat.id)
        _qy_ask(chat, "✏️ <b>%s</b>\nHozir: <b>%s</b>\nYangi qiymatni yozing:" % (label, esc(cfg[k])), got)
    elif act == "sh":
        kb = types.InlineKeyboardMarkup(row_width=1)
        rar = {"common": "🟢", "epic": "🟣", "legendary": "🟡"}
        for s in cfg["sheep"]:
            d = _qy_sheep_def(cfg, s["id"])
            kb.add(types.InlineKeyboardButton("%s #%d %s — %d kg · %d💎" % (rar.get(d["rarity"], "⚪"), d["id"], d["name"], d["max_kg"], d["price"]),
                                              callback_data="qy|she|%d" % d["id"]))
        kb.add(types.InlineKeyboardButton("➕ Yangi hayvon turi", callback_data="qy|shnew"))
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|main"))
        bot.edit_message_text("🐑 <b>Hayvon turlari</b>\nNarx — 💎 almazda. Maks. vazn — o'sish chegarasi.\n"
                              "Standart: oddiy 300 kg, epik 400 kg, afsonaviy 500 kg.", chat, mid, reply_markup=kb)
    elif act == "she":
        sid = int(parts[2])
        d = _qy_sheep_def(cfg, sid)
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(types.InlineKeyboardButton("✏️ Nomi", callback_data="qy|shf|%d|name" % sid),
               types.InlineKeyboardButton("💎 Narxi", callback_data="qy|shf|%d|price" % sid))
        kb.add(types.InlineKeyboardButton("⚖️ Maks. vazn", callback_data="qy|shf|%d|max_kg" % sid),
               types.InlineKeyboardButton("⭐ Darajasi", callback_data="qy|shr|%d" % sid))
        kb.add(types.InlineKeyboardButton("🗑 O'chirish (do'kondan)", callback_data="qy|shd|%d" % sid))
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|sh"))
        bot.edit_message_text("🐑 <b>#%d %s</b>\nDaraja: %s · maks. %d kg · narx %d💎\n\n🖼 Rasmlari: sheep_1_%d, sheep_2_%d, sheep_3_%d (Rasmlar bo'limi)" % (
            sid, esc(d["name"]), d["rarity"], d["max_kg"], d["price"], sid, sid, sid), chat, mid, reply_markup=kb)
    elif act == "shf":
        sid, field = int(parts[2]), parts[3]

        def got(m, sid=sid, field=field):
            if _qy_cancelled(m):
                return
            try:
                c2 = qoy_cfg()
                for s in c2["sheep"]:
                    if int(s["id"]) == sid:
                        s[field] = (m.text or "").strip()[:20] if field == "name" else (float(m.text.replace(",", ".")) if field == "max_kg" else int(float(m.text)))
                        if field != "name" and s[field] <= 0:
                            raise ValueError
                qoy_cfg_save({"sheep": c2["sheep"]})
                bot.send_message(m.chat.id, "✅ Saqlandi.")
            except Exception:
                bot.send_message(m.chat.id, "❌ Noto'g'ri qiymat.")
            _qy_panel_main(m.chat.id)
        _qy_ask(chat, "✏️ Yangi qiymatni yozing (%s):" % {"name": "nom", "price": "almaz narxi", "max_kg": "kg"}[field], got)
    elif act == "shr":
        sid = int(parts[2])
        order = ["common", "epic", "legendary"]
        for s in cfg["sheep"]:
            if int(s["id"]) == sid:
                s["rarity"] = order[(order.index(s.get("rarity", "common")) + 1) % 3]
                s.pop("max_kg", None)
                s.pop("price", None)
        qoy_cfg_save({"sheep": cfg["sheep"]})
        call.data = "qy|she|%d" % sid
        cb_qoy_panel(call)
    elif act == "shd":
        if len(cfg["sheep"]) <= 1:
            return
        qoy_cfg_save({"sheep": [s for s in cfg["sheep"] if int(s["id"]) != int(parts[2])]})
        call.data = "qy|sh"
        cb_qoy_panel(call)
    elif act == "shnew":
        nid = max(int(s["id"]) for s in cfg["sheep"]) + 1
        cfg["sheep"].append({"id": nid, "name": "Yangi %d" % nid, "rarity": "common"})
        qoy_cfg_save({"sheep": cfg["sheep"]})
        bot.send_message(chat, "✅ #%d qo'shildi. Endi uning rasmlarini yuklang: /qoy_rasm sheep_1_%d, sheep_2_%d, sheep_3_%d" % (nid, nid, nid, nid))
        call.data = "qy|she|%d" % nid
        cb_qoy_panel(call)
    elif act == "fd":
        kb = types.InlineKeyboardMarkup(row_width=1)
        for f in cfg["feed"]:
            d = _qy_feed_def(cfg, f["id"])
            kb.add(types.InlineKeyboardButton("#%d %s — %d$ · +%d%% · +%.2f kg" % (d["id"], d["name"], d["price"], d["sat"], d["kg"]),
                                              callback_data="qy|fe|%d" % d["id"]))
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|main"))
        bot.edit_message_text("🌾 <b>Yemlar</b>\nNarx — 💵 dollar. To'qlik % va asosiy vazn (kg).\n"
                              "Umumiy narx ko'paytiruvchisi: Sozlamalar → price_mult.", chat, mid, reply_markup=kb)
    elif act == "fe":
        fid = int(parts[2])
        f = _qy_feed_def(cfg, fid)
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(types.InlineKeyboardButton("✏️ Nomi", callback_data="qy|ff|%d|name" % fid),
               types.InlineKeyboardButton("💵 Narxi", callback_data="qy|ff|%d|price" % fid))
        kb.add(types.InlineKeyboardButton("🍽 To'qlik %", callback_data="qy|ff|%d|sat" % fid),
               types.InlineKeyboardButton("⚖️ Vazn (kg)", callback_data="qy|ff|%d|kg" % fid))
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|fd"))
        bot.edit_message_text("🌾 <b>#%d %s</b>\n%d$ · +%d%% to'qlik · +%.2f kg\n🖼 Rasm: feed_%d" % (fid, esc(f["name"]), f["price"], f["sat"], f["kg"], f["img"]),
                              chat, mid, reply_markup=kb)
    elif act == "ff":
        fid, field = int(parts[2]), parts[3]

        def got(m, fid=fid, field=field):
            if _qy_cancelled(m):
                return
            try:
                c2 = qoy_cfg()
                for f in c2["feed"]:
                    if int(f["id"]) == fid:
                        f[field] = (m.text or "").strip()[:20] if field == "name" else (float(m.text.replace(",", ".")) if field in ("sat", "kg") else int(float(m.text)))
                        if field != "name" and f[field] <= 0:
                            raise ValueError
                qoy_cfg_save({"feed": c2["feed"]})
                bot.send_message(m.chat.id, "✅ Saqlandi.")
            except Exception:
                bot.send_message(m.chat.id, "❌ Noto'g'ri qiymat.")
            _qy_panel_main(m.chat.id)
        _qy_ask(chat, "✏️ Yangi qiymatni yozing:", got)
    elif act == "img":
        bot.send_message(chat, "🖼 <b>Rasmlarni almashtirish</b>\n\nBuyruq: <code>/qoy_rasm slot</code> — so'ng rasmni <b>fayl (hujjat)</b> sifatida yuboring "
                         "(PNG/WEBP, shaffof fon bilan).\n\nSlotlar: <code>%s</code>\nBosqichlar: 1 — qo'zi, 2 — o'rta, 3 — katta.\n"
                         "Tozalash (asl rasmga qaytarish): <code>/qoy_rasm_tozala slot</code>" % QY_SLOTS_HELP)
    elif act == "pay":
        def got(m):
            if _qy_cancelled(m):
                return
            try:
                amts = [int(x) for x in re.split(r"[,\s]+", (m.text or "").strip()) if x]
                if not amts or any(a <= 0 for a in amts) or len(amts) > 10:
                    raise ValueError
            except Exception:
                bot.send_message(m.chat.id, "❌ Masalan: 50 30 20")
                return _qy_panel_main(m.chat.id)
            top = qoy_top(0, "weight")["rows"][:len(amts)]
            lines = ["🏆 <b>Mukofot to'lovi (💎)</b>\n"]
            for r, a in zip(top, amts):
                lines.append("%d. %s — %.1f kg → %d💎" % (r["rank"], esc(r["owner"]), r["weight"], a))
            kb = types.InlineKeyboardMarkup()
            _QY_MEM["pay"] = amts
            kb.add(types.InlineKeyboardButton("✅ To'lash", callback_data="qy|payok"),
                   types.InlineKeyboardButton("❌ Bekor", callback_data="qy|main"))
            bot.send_message(m.chat.id, "\n".join(lines), reply_markup=kb)
        _qy_ask(chat, "🏆 Eng og'ir qo'ylar egalariga 💎 mukofot.\nTop 1, 2, 3… uchun almaz miqdorlarini probel bilan yozing. Masalan: <code>50 30 20</code>", got)
    elif act == "payok":
        amts = _QY_MEM.pop("pay", None)
        if not amts:
            return
        top = qoy_top(0, "weight")["rows"]
        paid = 0
        with db_lock:
            cur.execute("SELECT s.uid FROM qoy_sheep s WHERE s.deleted=0 GROUP BY s.uid ORDER BY MAX(s.weight) DESC LIMIT ?", (len(amts),))
            uids = [r[0] for r in cur.fetchall()]
        for u, a in zip(uids, amts):
            add_balance_as("owner", u, diamond=a)
            paid += a
            try:
                bot.send_message(u, "🏆 Tabriklaymiz! Qurbon qo'yi reytingida yutuq: <b>+%d 💎</b>" % a)
            except Exception:
                pass
        bot.send_message(chat, "✅ To'landi: %d 💎 (%d kishiga)." % (paid, len(uids)))
    elif act == "stat":
        pg = int(parts[2]) if len(parts) > 2 else 0
        per = 10
        with db_lock:
            cur.execute("SELECT COUNT(DISTINCT uid), COUNT(*), COALESCE(SUM(weight),0) FROM qoy_sheep WHERE deleted=0")
            farms, sheep_n, tw = cur.fetchone()
            cur.execute("SELECT type, COUNT(*) FROM qoy_sheep WHERE deleted=0 GROUP BY type")
            bytype = cur.fetchall()
            cur.execute("SELECT s.uid, COUNT(*), COALESCE(SUM(s.weight),0), COALESCE(MAX(s.weight),0) FROM qoy_sheep s WHERE s.deleted=0 "
                        "GROUP BY s.uid ORDER BY COUNT(*) DESC, SUM(s.weight) DESC LIMIT ? OFFSET ?", (per, pg * per))
            rows = cur.fetchall()
            cur.execute("SELECT COUNT(*) FROM qoy_user")
            opened = cur.fetchone()[0]
        rc = {"common": 0, "epic": 0, "legendary": 0}
        for t, n in bytype:
            d = _qy_sheep_def(cfg, t)
            if d:
                rc[d["rarity"]] = rc.get(d["rarity"], 0) + n
        lines = ["📊 <b>Fermalar</b>\n", "🏡 Fermalar: <b>%d</b> (o'yinni ochganlar: %d)" % (farms, opened),
                 "🐑 Jami qo'ylar: <b>%d</b>  (🟢 %d · 🟣 %d · 🟡 %d)" % (sheep_n, rc["common"], rc["epic"], rc["legendary"]),
                 "⚖️ Jami vazn: <b>%.0f kg</b>\n" % tw, "<b>Kimda nechta qo'y:</b>"]
        for i, (u, n, w, mxw) in enumerate(rows, pg * per + 1):
            try:
                nm = user_dict(u)["name"]
            except Exception:
                nm = str(u)
            lines.append("%d. <a href=\"tg://user?id=%d\">%s</a> — 🐑 %d · ⚖️ %.1f kg (eng og'iri %.1f)" % (i, u, esc(nm)[:20], n, w, mxw))
        if not rows:
            lines.append("Hali hech kim yo'q.")
        kb = types.InlineKeyboardMarkup()
        nav = []
        if pg > 0:
            nav.append(types.InlineKeyboardButton("⬅️", callback_data="qy|stat|%d" % (pg - 1)))
        if (pg + 1) * per < farms:
            nav.append(types.InlineKeyboardButton("➡️", callback_data="qy|stat|%d" % (pg + 1)))
        if nav:
            kb.row(*nav)
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|main"))
        bot.edit_message_text("\n".join(lines), chat, mid, reply_markup=kb, disable_web_page_preview=True)
    elif act == "refs":
        pg = int(parts[2]) if len(parts) > 2 else 0
        per = 6
        with db_lock:
            cur.execute("SELECT COUNT(*), COALESCE(SUM(counted),0) FROM qoy_ref")
            tot, cnt = cur.fetchone()
            cur.execute("SELECT inviter, COUNT(*), COALESCE(SUM(counted),0) FROM qoy_ref GROUP BY inviter ORDER BY COUNT(*) DESC LIMIT ? OFFSET ?", (per, pg * per))
            inv = cur.fetchall()
            cur.execute("SELECT COUNT(DISTINCT inviter) FROM qoy_ref")
            ninv = cur.fetchone()[0]
        def nm(u):
            try:
                return "<a href=\"tg://user?id=%d\">%s</a>" % (u, esc(user_dict(u)["name"])[:18])
            except Exception:
                return str(u)
        lines = ["🔗 <b>Kim kimni olib kirgan</b>\n", "Jami taklif: <b>%d</b> (qo'y olganlar: %d) · taklif qilganlar: %d\n" % (tot, cnt, ninv)]
        for u, n, c in inv:
            with db_lock:
                cur.execute("SELECT invitee, counted FROM qoy_ref WHERE inviter=? ORDER BY ts LIMIT 8", (u,))
                kids = cur.fetchall()
                cur.execute("SELECT inviter FROM qoy_ref WHERE invitee=?", (u,))
                up = cur.fetchone()
            head = "👤 %s — %d ta (%d ta qo'y olgan)" % (nm(u), n, c)
            if up:
                head += "\n   ⬆️ uni olib kirgan: " + nm(up[0])
            kid_s = ", ".join(("✅ " if k[1] else "⏳ ") + nm(k[0]) for k in kids)
            lines.append(head + "\n   ⬇️ " + kid_s + ("…" if n > 8 else ""))
        if not inv:
            lines.append("Hali hech kim do'st taklif qilmagan.")
        lines.append("\n✅ — qo'y olgan, ⏳ — hali olmagan")
        kb = types.InlineKeyboardMarkup()
        nav = []
        if pg > 0:
            nav.append(types.InlineKeyboardButton("⬅️", callback_data="qy|refs|%d" % (pg - 1)))
        if (pg + 1) * per < ninv:
            nav.append(types.InlineKeyboardButton("➡️", callback_data="qy|refs|%d" % (pg + 1)))
        if nav:
            kb.row(*nav)
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|main"))
        bot.edit_message_text("\n".join(lines), chat, mid, reply_markup=kb, disable_web_page_preview=True)
    elif act == "ch":
        chs = cfg.get("channels") or []
        kb = types.InlineKeyboardMarkup(row_width=1)
        for i, c in enumerate(chs):
            kb.add(types.InlineKeyboardButton("🗑 %s" % c.get("title", c.get("id")), callback_data="qy|chd|%d" % i))
        kb.add(types.InlineKeyboardButton("➕ Kanal qo'shish", callback_data="qy|cha"))
        kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="qy|main"))
        bot.edit_message_text("📢 <b>Qo'y o'yini uchun majburiy kanallar</b>\n\nBu ro'yxat faqat qo'y o'yiniga tegishli (botning boshqa majburiy obunasidan alohida).\n"
                              "Bot kanalda <b>admin</b> bo'lishi kerak. Ro'yxat bo'sh bo'lsa — obuna talab qilinmaydi.\n\n%s" % (
                                  "\n".join("• %s" % esc(c.get("title", "")) for c in chs) or "Hozircha yo'q."), chat, mid, reply_markup=kb)
    elif act == "chd":
        i = int(parts[2])
        chs = cfg.get("channels") or []
        if 0 <= i < len(chs):
            chs.pop(i)
            qoy_cfg_save({"channels": chs})
        call.data = "qy|ch"
        cb_qoy_panel(call)
    elif act == "cha":
        def got(m):
            if _qy_cancelled(m):
                return
            try:
                ch = None
                fc = getattr(m, "forward_from_chat", None)
                if fc is None:
                    fo = getattr(m, "forward_origin", None)
                    fc = getattr(fo, "chat", None) if fo else None
                if fc is not None:
                    ch = fc
                else:
                    t = (m.text or "").strip()
                    ch = bot.get_chat(int(t) if t.lstrip("-").isdigit() else (t if t.startswith("@") else "@" + t))
                me = bot.get_me()
                mem = bot.get_chat_member(ch.id, me.id)
                if mem.status not in ("administrator", "creator"):
                    bot.send_message(m.chat.id, "❌ Bot bu kanalda admin emas. Avval botni kanalga admin qiling.")
                    return _qy_panel_main(m.chat.id)
                url = ("https://t.me/" + ch.username) if getattr(ch, "username", None) else ""
                if not url:
                    try:
                        url = bot.export_chat_invite_link(ch.id)
                    except Exception:
                        url = ""
                c2 = qoy_cfg().get("channels") or []
                if not any(x.get("id") == ch.id for x in c2):
                    c2.append({"id": ch.id, "title": (ch.title or str(ch.id))[:40], "url": url})
                qoy_cfg_save({"channels": c2})
                bot.send_message(m.chat.id, "✅ Qo'shildi: %s" % esc(ch.title or ch.id))
            except Exception as e:
                bot.send_message(m.chat.id, "❌ Topib bo'lmadi: %s" % esc(str(e)[:120]))
            _qy_panel_main(m.chat.id)
        _qy_ask(chat, "📢 Kanalni yuboring: <code>@username</code>, ID (<code>-100…</code>) yoki kanaldan biror postni forward qiling.", got)
    elif act == "ntest":
        n = _qy_notify_pass()
        bot.send_message(chat, "🔔 Xabarnoma sikli bajarildi: %d ta xabar yuborildi (tungi soatlarda yuborilmaydi)." % n)


@bot.message_handler(commands=["qoy_rasm"])
def cmd_qoy_rasm(message):
    if not is_owner(message.from_user.id):
        return
    parts = (message.text or "").split()
    if len(parts) < 2 or not re.match(r"^[a-z0-9_]{1,40}$", parts[1]):
        bot.send_message(message.chat.id, "Foydalanish: <code>/qoy_rasm slot</code>\nSlotlar: <code>%s</code>" % QY_SLOTS_HELP)
        return
    slot = parts[1]
    m = bot.send_message(message.chat.id, "📎 <b>%s</b> uchun rasmni <b>fayl</b> sifatida yuboring (PNG/WEBP, shaffof fon)." % slot)

    def got(m2):
        try:
            if m2.document:
                fid, mime = m2.document.file_id, (m2.document.mime_type or "image/png")
            elif m2.photo:
                fid, mime = m2.photo[-1].file_id, "image/jpeg"
            else:
                bot.send_message(m2.chat.id, "❌ Rasm yuboring (fayl sifatida).")
                return
            if not mime.startswith("image/"):
                bot.send_message(m2.chat.id, "❌ Bu rasm emas.")
                return
            fi = bot.get_file(fid)
            data = bot.download_file(fi.file_path)
            if len(data) > 3_000_000:
                bot.send_message(m2.chat.id, "❌ Rasm 3 MB dan katta.")
                return
            with db_lock:
                cur.execute("INSERT OR REPLACE INTO qoy_assets (slot, mime, data, ts) VALUES (?,?,?,?)", (slot, mime, data, time.time()))
                conn.commit()
            _qy_bump_assets()
            bot.send_message(m2.chat.id, "✅ <b>%s</b> yangilandi (%d KB). O'yinchilarda keyingi ochilishda ko'rinadi." % (slot, len(data) // 1024))
        except Exception as e:
            bot.send_message(m2.chat.id, "❌ Xato: %s" % esc(str(e)[:120]))
    bot.register_next_step_handler(m, got)


@bot.message_handler(commands=["qoy_rasm_tozala"])
def cmd_qoy_rasm_tozala(message):
    if not is_owner(message.from_user.id):
        return
    parts = (message.text or "").split()
    if len(parts) < 2:
        return
    with db_lock:
        cur.execute("DELETE FROM qoy_assets WHERE slot=?", (parts[1],))
        conn.commit()
    _qy_bump_assets()
    bot.send_message(message.chat.id, "✅ %s asl rasmga qaytarildi." % esc(parts[1]))


@bot.message_handler(commands=["qoy_zip"])
def cmd_qoy_zip(message):
    """Egasi qoy_assets.zip ni yuboradi — barcha rasmlar bazaga yoziladi (GitHub'ga papka yuklash shart emas)."""
    if not is_owner(message.from_user.id):
        return
    m = bot.send_message(message.chat.id, "📦 <b>qoy_assets.zip</b> faylini <b>hujjat</b> sifatida yuboring. Ichidagi barcha rasmlar bazaga yoziladi "
                         "(zaxira kanaliga ham tushadi).")

    def got(m2):
        try:
            if not m2.document or not (m2.document.file_name or "").lower().endswith(".zip"):
                bot.send_message(m2.chat.id, "❌ .zip fayl yuboring. /qoy_zip ni qayta yuboring.")
                return
            if (m2.document.file_size or 0) > 18_000_000:
                bot.send_message(m2.chat.id, "❌ Zip 18 MB dan katta.")
                return
            import zipfile as _zf, io as _io
            data = bot.download_file(bot.get_file(m2.document.file_id).file_path)
            n = 0
            with _zf.ZipFile(_io.BytesIO(data)) as z:
                for info in z.infolist():
                    base = os.path.basename(info.filename)
                    if info.is_dir() or not _QY_ASSET_RE.match(base) or info.file_size > 3_000_000:
                        continue
                    blob = z.read(info)
                    slot = base.rsplit(".", 1)[0]
                    mime = _qy_mt.guess_type(base)[0] or "image/webp"
                    with db_lock:
                        cur.execute("INSERT OR REPLACE INTO qoy_assets (slot, mime, data, ts) VALUES (?,?,?,?)", (slot, mime, blob, time.time()))
                        conn.commit()
                    n += 1
            _qy_bump_assets()
            bot.send_message(m2.chat.id, "✅ %d ta rasm yuklandi." % n if n else "❌ Zip ichida mos rasm topilmadi (sheep_*.webp, feed_*.webp, bg_*.webp).")
        except Exception as e:
            bot.send_message(m2.chat.id, "❌ Xato: %s" % esc(str(e)[:150]))
    bot.register_next_step_handler(m, got)


_QY_MEM["ver"] = int(time.time())
try:
    start_qoy_loop()
except Exception:
    _logger.exception("qoy sikli ishga tushmadi")
_logger.info("🐑 Qurbon qo'yi moduli yuklandi (v%d)", QY_VERSION)
