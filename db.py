"""Storage. Uses DATABASE_URL (Postgres) when set, otherwise a local SQLite file."""
import datetime as dt, hashlib, hmac, json, os, secrets
import streamlit as st
from sqlalchemy import (Boolean, Column, DateTime, ForeignKey, Integer, MetaData, String, Table, Text,
                        create_engine, insert, select, update, func)

meta = MetaData()
users = Table("users", meta,
              Column("id", Integer, primary_key=True), Column("email", String(255), unique=True, nullable=False),
              Column("name", String(255)), Column("organisation", String(255)),
              Column("pw_hash", String(255), nullable=False), Column("role", String(20), default="user"),
              Column("approved", Boolean, default=False), Column("active", Boolean, default=True),
              Column("created_at", DateTime), Column("last_login", DateTime))
submissions = Table("submissions", meta, Column("id", Integer, primary_key=True),
                    Column("user_id", Integer, ForeignKey("users.id")), Column("created_at", DateTime),
                    Column("payload", Text))
feedback = Table("feedback", meta, Column("id", Integer, primary_key=True),
                 Column("user_id", Integer, ForeignKey("users.id")), Column("created_at", DateTime),
                 Column("payload", Text))
events = Table("events", meta, Column("id", Integer, primary_key=True), Column("user_id", Integer),
               Column("created_at", DateTime), Column("kind", String(50)))


def _url():
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return "sqlite:///local.db"
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


@st.cache_resource
def engine():
    e = create_engine(_url(), pool_pre_ping=True)
    meta.create_all(e)
    _bootstrap_admin(e)
    return e


def now():
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


# ---------- passwords (PBKDF2-SHA256, standard library) ----------
ITER = 310_000


def hash_pw(pw):
    salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), ITER).hex()
    return f"pbkdf2${ITER}${salt}${h}"


def check_pw(pw, stored):
    try:
        _, it, salt, h = stored.split("$")
        got = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), int(it)).hex()
        return hmac.compare_digest(got, h)
    except Exception:
        return False


def _bootstrap_admin(e):
    email, pw = os.environ.get("ADMIN_EMAIL", "").strip().lower(), os.environ.get("ADMIN_PASSWORD", "")
    if not email or not pw:
        return
    with e.begin() as c:
        row = c.execute(select(users.c.id, users.c.pw_hash).where(users.c.email == email)).first()
        if row is None:
            c.execute(insert(users).values(email=email, name="Admin", pw_hash=hash_pw(pw), role="admin",
                                           approved=True, active=True, created_at=now()))
        elif not check_pw(pw, row.pw_hash):  # password changed on the host: reset it
            c.execute(users.update().where(users.c.id == row.id).values(
                pw_hash=hash_pw(pw), role="admin", approved=True, active=True))


# ---------- users ----------
def get_user(email):
    with engine().connect() as c:
        r = c.execute(select(users).where(users.c.email == email.strip().lower())).mappings().first()
    return dict(r) if r else None


def create_user(email, name, organisation, pw):
    with engine().begin() as c:
        c.execute(insert(users).values(email=email.strip().lower(), name=name.strip(), organisation=organisation.strip(),
                                       pw_hash=hash_pw(pw), role="user", approved=False, active=True,
                                       created_at=now()))


def all_users():
    with engine().connect() as c:
        return [dict(r) for r in c.execute(select(users.c.id, users.c.email, users.c.name, users.c.organisation,
                                                  users.c.role, users.c.approved, users.c.active,
                                                  users.c.created_at, users.c.last_login)
                                           .order_by(users.c.created_at.desc())).mappings()]


def set_user(uid, **values):
    with engine().begin() as c:
        c.execute(update(users).where(users.c.id == uid).values(**values))


def log(uid, kind):
    with engine().begin() as c:
        c.execute(insert(events).values(user_id=uid, kind=kind, created_at=now()))
        if kind == "login":
            c.execute(update(users).where(users.c.id == uid).values(last_login=now()))


# ---------- collected data ----------
def _save(table, uid, payload):
    with engine().begin() as c:
        c.execute(insert(table).values(user_id=uid, created_at=now(), payload=json.dumps(payload, default=str)))


def save_submission(uid, payload): _save(submissions, uid, payload)
def save_feedback(uid, payload): _save(feedback, uid, payload)


def rows(table):
    with engine().connect() as c:
        q = (select(table.c.id, table.c.created_at, users.c.email, users.c.organisation, table.c.payload)
             .join(users, users.c.id == table.c.user_id).order_by(table.c.created_at.desc()))
        out = []
        for r in c.execute(q).mappings():
            d = dict(r); d.update(json.loads(d.pop("payload"))); out.append(d)
    return out


def counts():
    with engine().connect() as c:
        n = lambda t: c.execute(select(func.count()).select_from(t)).scalar()
        logins = c.execute(select(func.count()).select_from(events).where(events.c.kind == "login")).scalar()
        return dict(users=n(users), pending=c.execute(select(func.count()).select_from(users)
                                                      .where(users.c.approved.is_(False))).scalar(),
                    submissions=n(submissions), feedback=n(feedback), logins=logins)


def submissions_table(): return rows(submissions)
def feedback_table(): return rows(feedback)
