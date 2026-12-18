YES = ["yes", "no", "unknown"]
QUESTIONS = [
    ("q0", YES),
    ("q1", ["electric", "bedding", "none", "unknown"]),
    ("q2", YES),
]
CLOSED = "RESOLUTION_CONFIRMED"
WAIT = "AWAITING_WORKER_CONFIRMATION"


def transition(s, actor, cmd, key, day, now):
    w, p, b = s["roles"]
    r = s.get("request", {})
    c = s.get("check", {})
    jobs = []

    def mark(state):
        s.setdefault("audit", []).append([now, actor, state, key])

    def send(to, text, buttons=(), voice=False, **guard):
        jobs.append(
            {
                "to": to,
                "text": text,
                "buttons": list(buttons),
                "voice": voice,
                **guard,
                "primaryNotice": text.split(" • ")[0] == "Help requested",
            }
        )

    def timer(kind, ref):
        jobs.append({"timer": kind, "ref": str(ref)})

    def change(state):
        r.update(state=state, v=key)
        mark(state)

    def controls():
        return [
            (label, f"{act}:{r['v']}")
            for act, label in [("ack", "accept"), ("give", "provided")]
            if act != "ack" or r["state"] != "ACKNOWLEDGED"
        ]

    def notify(prefix):
        send(
            r["owner"],
            prefix + " • " + s["pk"] + " • " + ", ".join(r["needs"]),
            controls(),
        )

    def request(needs):
        if not needs:
            return
        if not r or r["state"] == CLOSED:
            r.clear()
            s["request"] = r
            r.update(id=key, owner=p, needs=needs)
            change("REQUESTED")
        else:
            extra = [n for n in needs if n not in r["needs"]]
            if not extra:
                return
            r["needs"].extend(extra)
            change("REOPENED")
        notify("Help requested")
        timer("response", key)
        send(w, "registered")

    def ask():
        i = len(c["answers"])
        if i == 3:
            send(w, c["result"])
            return
        q, opts = QUESTIONS[i]
        send(
            w,
            q,
            [(label, f"q:{c['day']}:{i}:{j}") for j, label in enumerate(opts)],
            True,
        )

    if actor == "clock":
        kind, ref, step = cmd.split(":")
        if kind == "check" and c.get("day") == ref and len(c["answers"]) < 3:
            if step == "1":
                ask()
            else:
                send(p, s["pk"] + " • unverified", incompleteDay=ref)
        elif (
            kind in ("response", "follow", "confirm")
            and r
            and r["v"] == ref
            and r["state"] != CLOSED
        ):
            if kind == "confirm":
                if step == "1":
                    send(
                        w,
                        "received",
                        [("yes", "yes:" + ref), ("still", "no:" + ref)],
                    )
                else:
                    send(b, s["pk"] + " • missing", pendingReceipt=ref)
            elif kind == "response" and step == "1":
                mark("RETRY_PENDING")
                notify("Reminder")
            else:
                r["owner"] = b
                change("ESCALATED")
                notify("Follow up")
        return jobs
    if actor not in s["roles"]:
        return []
    if cmd in ("/start", "/language"):
        s.setdefault("menus", {})[actor] = key
        send(
            actor,
            "choose",
            [("english", "lang:en:" + key), ("hindi", "lang:hi:" + key)],
        )
    elif cmd.startswith("lang:") or cmd == "/help":
        if cmd != "/help":
            menu = s.get("menus", {}).get(actor)
            codes = {"lang:en:" + str(menu): "en-IN", "lang:hi:" + str(menu): "hi-IN"}
            if menu is None or cmd not in codes:
                return []
            s.setdefault("languages", {})[actor] = codes[cmd]
            del s["menus"][actor]
        buttons = [("language", "/language")]
        if actor == w:
            send(
                w,
                "welcome",
                [("check", "/check"), ("help", "/request"), *buttons],
                True,
            )
        else:
            send(actor, "supervisor", buttons, True)
    elif cmd == "/emergency":
        mark("EMERGENCY")
        send(p, s["pk"] + " • alert")
    elif cmd in ("/status", "/pending"):
        if r and actor in (w, r["owner"]):
            buttons = (
                controls() if actor != w and r["state"] not in (WAIT, CLOSED) else []
            )
            if actor == w and r["state"] == WAIT:
                buttons = [("yes", "yes:" + r["v"]), ("still", "no:" + r["v"])]
            send(
                actor,
                r["state"] + " • " + ", ".join(r["needs"]),
                buttons,
            )
        else:
            send(actor, "empty")
    elif actor == w and cmd == "/check":
        if c.get("day", "") > day:
            return []
        if c.get("day") != day:
            c = s["check"] = {"day": day, "answers": [], "id": w + "#" + day}
            timer("check", day)
        ask()
    elif actor == w and cmd == "/request":
        if r and r["state"] != CLOSED:
            send(w, "open")
        else:
            request(["warmth"])
    elif actor == w and cmd.startswith("q:") and c:
        i = len(c["answers"])
        if i >= 3 or cmd not in [
            f"q:{c['day']}:{i}:{j}" for j in range(len(QUESTIONS[i][1]))
        ]:
            return []
        j = int(cmd[-1])
        c["answers"].append(j)
        mark(cmd)
        if i == 0 and j == 0:
            send(w, "prevent")
        needs = [
            n
            for n, a, h in zip(
                ["indoor fuel", "warmth", "blankets"], c["answers"], [0, 2, 1]
            )
            if a == h
        ]
        # Only a newly reported need can open another ticket after closure.
        if j == [0, 2, 1][i]:
            request(needs[-1:])
        if i == 2:
            unknown = any(a == x for a, x in zip(c["answers"], [2, 3, 2]))
            c["result"] = (
                "reported" if needs else ("incomplete" if unknown else "normal")
            )
            if unknown:
                send(p, s["pk"] + " • partial")
        ask()
    elif (
        r
        and cmd.count(":") == 1
        and cmd.endswith(":" + r["v"])
        and r["state"] != CLOSED
    ):
        action = cmd.split(":")[0]
        if r["state"] == WAIT:
            if actor != w:
                return []
            if action == "yes":
                change(CLOSED)
                send(w, "confirmed")
            if action == "no":
                change("REOPENED")
                notify("Still needed")
                timer("response", key)
        elif actor == r["owner"]:
            if action == "ack" and r["state"] != "ACKNOWLEDGED":
                change("ACKNOWLEDGED")
                notify("Accepted")
                timer("follow", key)
            if action == "give":
                change("ASSISTANCE_REPORTED_PROVIDED")
                change(WAIT)
                send(
                    w,
                    "received",
                    [("yes", "yes:" + key), ("still", "no:" + key)],
                )
                timer("confirm", key)
    return jobs
