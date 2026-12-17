"""Local index and patch review for explicitly selected source files."""
import ast
from contextlib import closing
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
import sqlite3

from .tasks import read_source
from .policy import sensitive


class Workspace:
    def __init__(self,root,db):
        self.root = Path(root).resolve(strict=True)
        self.db = db
        with closing(sqlite3.connect(db)) as conn, conn:
            conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS snippets USING fts5(path, source)")

    def index(self,paths):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("DELETE FROM snippets")
            for path in paths:
                src=read_source(self.root,path)
                if sensitive(src):
                    continue
                conn.execute("INSERT INTO snippets VALUES(?,?)",(path,src))

    def search(self,term):
        if not term.isidentifier() or len(term)>64:
            raise ValueError("Single identifier required")
        with closing(sqlite3.connect(self.db)) as conn:
            return conn.execute("""SELECT path,snippet(snippets,1,'[',']','...',24)
                FROM snippets WHERE snippets MATCH ? ORDER BY rank LIMIT 5""",('"'+term+'"',)).fetchall()

    def preview(self,path,before,after):
        src=read_source(self.root,path)
        if not before or src.count(before)!=1 or before==after:
            raise ValueError("Need one unambiguous change")
        updated=src.replace(before,after,1)
        if len(updated.encode())>24000:
            raise ValueError("Oversize patch")
        if path.endswith(".py"):
            ast.parse(updated)
        diff="".join(unified_diff(src.splitlines(True),updated.splitlines(True),path,path))
        digest=sha256((path+"\0"+src+"\0"+updated).encode()).hexdigest()
        return diff,digest,updated
