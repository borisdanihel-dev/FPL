"""Read-only survey of %TEMP% for test_fpl.DataGate.setUp's leftovers. Deletes nothing."""
import hashlib, os, re, sys, time
temp = sys.argv[1]
head = "made_at,source,event,player_id,web_name,predicted"
rows = ["2026-08-14T21:40:00+00:00,own,1,10,Saka,5.1", "2026-08-14T21:40:00+00:00,own,1,11,Rice,4.2",
        "2026-10-16T22:02:00+00:00,own,8,10,Saka,5.6", "2026-10-16T22:02:00+00:00,own,8,11,Rice,4.0"]
body = ("\n".join([head] + rows) + "\n").encode("utf-8")
sha = hashlib.sha1(b"blob %d\0" % len(body) + body).hexdigest()
pat = re.compile(r"^tmp[a-z0-9_]{8}$")
now = time.time()
total = tmpdirs = old = sig = sig_old = 0
sig_old_list, sig_new = [], 0
for e in os.scandir(temp):
    total += 1
    if not (e.is_dir(follow_symlinks=False) and pat.match(e.name)):
        continue
    tmpdirs += 1
    age_ok = e.stat(follow_symlinks=False).st_mtime < now - 3600
    old += age_ok
    if os.path.exists(os.path.join(e.path, ".git", "objects", sha[:2], sha[2:])):
        sig += 1
        if age_ok:
            sig_old += 1
            sig_old_list.append(e.name)
        else:
            sig_new += 1
print(f"blob {sha}")
print(f"top-level entries {total}; tmp-pattern folders {tmpdirs}; of them older than 1 h {old}")
print(f"with DataGate's setUp blob: {sig} (older than 1 h {sig_old}; newer {sig_new})")
if len(sys.argv) > 2:
    open(sys.argv[2], "w", encoding="utf-8", newline="\n").write("\n".join(sorted(sig_old_list)) + "\n")
